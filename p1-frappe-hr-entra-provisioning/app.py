import os
import json
import hmac
import logging
import sqlite3
import threading
import time as clock
import requests

from datetime import date, datetime, time
from zoneinfo import ZoneInfo
from urllib.parse import quote

from flask import Flask, request, jsonify
from entra_auth import get_entra_access_token
from dotenv import load_dotenv
load_dotenv(override=True)


app = Flask(__name__)
app.logger.setLevel(logging.INFO)


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

FRAPPE_URL = os.getenv("FRAPPE_URL", "").rstrip("/")
FRAPPE_API_KEY = os.getenv("FRAPPE_API_KEY", "")
FRAPPE_API_SECRET = os.getenv("FRAPPE_API_SECRET", "")
FRAPPE_WEBHOOK_SECRET = os.getenv("FRAPPE_WEBHOOK_SECRET", "")

ENTRA_BULK_UPLOAD_URL = os.getenv("ENTRA_BULK_UPLOAD_URL", "")

IST = ZoneInfo("Asia/Kolkata")
UTC = ZoneInfo("UTC")


# --------------------------------------------------
# SCIM SCHEMAS
# --------------------------------------------------

SCIM_CORE = (
    "urn:ietf:params:scim:schemas:core:2.0:User"
)

SCIM_ENTERPRISE = (
    "urn:ietf:params:scim:schemas:extension:"
    "enterprise:2.0:User"
)

SCIM_CONTOSO = (
    "urn:ietf:params:scim:schemas:extension:"
    "contoso:1.0:User"
)

SCIM_ENTRA = (
    "urn:ietf:params:scim:schemas:extension:"
    "Microsoft:Entra:2.0:User"
)

SCIM_BULK = (
    "urn:ietf:params:scim:api:messages:2.0:BulkRequest"
)


# --------------------------------------------------
# FRAPPE EMPLOYEE FIELDS
# --------------------------------------------------

EMPLOYEE_FIELDS = [
    "name",
    "employee_name",
    "company_email",
    "personal_email",
    "user_id",
    "first_name",
    "middle_name",
    "last_name",
    "department",
    "designation",
    "status",
    "date_of_joining",
    "relieving_date",
    "reports_to",
    "employment_type",
    "branch",
    "employee_number",
    "modified",
]


# --------------------------------------------------
# DATE CONVERSION
# --------------------------------------------------

def convert_date_to_scim(value):
    """
    Converts a Frappe date into SCIM UTC date-time.

    Example:
    2018-01-02 -> 2018-01-02T00:00:00Z
    """

    if not value:
        return None

    if isinstance(value, datetime):
        parsed = value.date()
    elif isinstance(value, date):
        parsed = value
    else:
        parsed = date.fromisoformat(str(value)[:10])

    return f"{parsed.isoformat()}T00:00:00Z"


def convert_leave_date_to_scim(value):
    """
    Treats Frappe relieving_date as the final day
    of employment in India Standard Time.

    Converts 23:59:59 IST to UTC.

    Example:
    2026-12-01 -> 2026-12-01T18:29:59Z
    """

    if not value:
        return None

    if isinstance(value, datetime):
        parsed_date = value.date()
    elif isinstance(value, date):
        parsed_date = value
    else:
        parsed_date = date.fromisoformat(str(value)[:10])

    local_datetime = datetime.combine(
        parsed_date,
        time(23, 59, 59),
        tzinfo=IST
    )

    utc_datetime = local_datetime.astimezone(UTC)

    return utc_datetime.isoformat().replace("+00:00", "Z")


# --------------------------------------------------
# FETCH EMPLOYEE FROM FRAPPE
# --------------------------------------------------

def fetch_employee(employee_id):

    if not all([
        FRAPPE_URL,
        FRAPPE_API_KEY,
        FRAPPE_API_SECRET
    ]):
        raise ValueError(
            "Frappe environment configuration is incomplete."
        )

    encoded_id = quote(str(employee_id), safe="")

    url = (
        f"{FRAPPE_URL}/api/resource/Employee/"
        f"{encoded_id}"
    )

    headers = {
        "Authorization": (
            f"token {FRAPPE_API_KEY}:{FRAPPE_API_SECRET}"
        ),
        "Accept": "application/json"
    }

    params = {
        "fields": json.dumps(EMPLOYEE_FIELDS)
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if "data" not in result:
        raise ValueError(
            "Frappe response does not contain employee data."
        )

    return result["data"]


# --------------------------------------------------
# BUILD SCIM USER
# --------------------------------------------------

def build_scim_user(employee):

    employee_id = employee.get("name")
    employee_name = employee.get("employee_name")
    company_email = employee.get("company_email")

    first_name = employee.get("first_name")
    last_name = employee.get("last_name")

    department = employee.get("department")
    designation = employee.get("designation")
    status = employee.get("status")

    joining_date = employee.get("date_of_joining")
    relieving_date = employee.get("relieving_date")

    required_fields = {
        "Employee ID": employee_id,
        "Employee name": employee_name,
        "Company email": company_email,
        "First name": first_name,
        "Last name": last_name,
        "Department": department,
        "Designation": designation,
        "Joining date": joining_date,
        "Status": status,
    }

    missing_fields = [
        field
        for field, value in required_fields.items()
        if not value
    ]

    if missing_fields:
        raise ValueError(
            "Missing required employee fields: "
            + ", ".join(missing_fields)
        )

    allowed_statuses = ["Active", "Inactive", "Left"]

    if status not in allowed_statuses:
        raise ValueError(
            f"Unsupported employee status: {status}"
        )

    # Active only when Frappe status is Active.
    is_active = status == "Active"

    hire_date_scim = convert_date_to_scim(
        joining_date
    )

    leave_date_scim = convert_leave_date_to_scim(
        relieving_date
    )

    # --------------------------------------------------
    # CORE USER ATTRIBUTES
    # --------------------------------------------------

    scim_user = {
        "schemas": [
            SCIM_CORE,
            SCIM_ENTERPRISE,
            SCIM_CONTOSO,
            SCIM_ENTRA
        ],

        "externalId": employee_id,

        "userName": company_email,

        "name": {
            "givenName": first_name,
            "familyName": last_name,
            "formatted": employee_name
        },

        "displayName": employee_name,

        "emails": [
            {
                "value": company_email,
                "type": "work",
                "primary": True
            }
        ],

        "active": is_active,

        "title": designation,

        # Standard SCIM Enterprise extension.
        SCIM_ENTERPRISE: {
            "department": department
        },

        # Existing custom Contoso extension.
        SCIM_CONTOSO: {
            "HireDate": hire_date_scim
        },

        # Microsoft Entra-specific extension.
        SCIM_ENTRA: {}
    }

    # --------------------------------------------------
    # LEAVE DATE MAPPING
    # --------------------------------------------------

    if leave_date_scim:
        scim_user[SCIM_ENTRA][
            "employeeLeaveDateTime"
        ] = leave_date_scim

    # --------------------------------------------------
    # OPTIONAL EMPLOYEE NUMBER
    # --------------------------------------------------

    if employee.get("employee_number"):
        scim_user[SCIM_ENTERPRISE][
            "employeeNumber"
        ] = str(employee["employee_number"])

    # --------------------------------------------------
    # OPTIONAL MANAGER
    # --------------------------------------------------

    if employee.get("reports_to"):
        scim_user[SCIM_ENTERPRISE]["manager"] = {
            "value": employee["reports_to"]
        }

    return scim_user


# --------------------------------------------------
# UPLOAD SCIM USER TO ENTRA
# --------------------------------------------------

def upload_to_entra(scim_user):

    if not ENTRA_BULK_UPLOAD_URL:
        raise ValueError(
            "ENTRA_BULK_UPLOAD_URL is not configured."
        )

    token_data = get_entra_access_token()

    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/scim+json",
        "Accept": "application/scim+json"
    }

    bulk_payload = {
        "schemas": [SCIM_BULK],

        "Operations": [
            {
                "method": "POST",
                "bulkId": scim_user["externalId"],
                "path": "/Users",
                "data": scim_user
            }
        ]
    }

    response = requests.post(
        ENTRA_BULK_UPLOAD_URL,
        headers=headers,
        json=bulk_payload,
        timeout=60
    )

    if response.status_code not in [200, 201, 202]:
        response.raise_for_status()

    return response


# --------------------------------------------------
# RELIABILITY: LOGGING, DUPLICATE CHECK, RETRY, FAILURES
# --------------------------------------------------

event_logger = logging.getLogger("provisioning_events")
event_logger.setLevel(logging.INFO)
event_logger.propagate = False
_event_handler = logging.FileHandler("provisioning.log")
_event_handler.setFormatter(logging.Formatter("%(message)s"))
event_logger.addHandler(_event_handler)


def log_event(**fields):
    fields["ts"] = datetime.now(UTC).isoformat()
    event_logger.info(json.dumps(fields, default=str))


DB_PATH = "processed_events.db"
db_lock = threading.Lock()


def init_db():
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS processed "
            "(employee_id TEXT PRIMARY KEY, modified TEXT)"
        )
        conn.commit()
        conn.close()


def already_processed(employee_id, modified):
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        row = conn.execute(
            "SELECT modified FROM processed WHERE employee_id = ?",
            (employee_id,)
        ).fetchone()
        conn.close()
    return row is not None and row[0] == modified


def mark_processed(employee_id, modified):
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT OR REPLACE INTO processed (employee_id, modified) "
            "VALUES (?, ?)",
            (employee_id, modified)
        )
        conn.commit()
        conn.close()


def record_failure(employee_id, reason):
    with open("failed_events.jsonl", "a") as failure_file:
        failure_file.write(json.dumps({
            "ts": datetime.now(UTC).isoformat(),
            "employee_id": employee_id,
            "reason": reason
        }) + "\n")


def upload_with_retry(scim_user, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return upload_to_entra(scim_user)
        except requests.exceptions.HTTPError as error:
            status = None
            if error.response is not None:
                status = error.response.status_code
            retryable = status == 429 or (
                status is not None and status >= 500
            )
            if not retryable or attempt == attempts:
                raise
        except requests.exceptions.RequestException:
            if attempt == attempts:
                raise
        clock.sleep(2 ** attempt)


init_db()


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy",
        "service": "Frappe HR to Entra Provisioning"
    }), 200


# --------------------------------------------------
# FRAPPE WEBHOOK
# --------------------------------------------------

@app.route("/webhook/employee", methods=["POST"])
def employee_webhook():

    supplied_secret = request.headers.get(
        "X-Frappe-Webhook-Secret",
        ""
    )

    if not FRAPPE_WEBHOOK_SECRET or not hmac.compare_digest(
        supplied_secret,
        FRAPPE_WEBHOOK_SECRET
    ):
        log_event(event="webhook", outcome="unauthorized")
        return jsonify({
            "status": "error",
            "message": "Unauthorized webhook request."
        }), 401

    payload = request.get_json(silent=True) or {}

    employee_id = (
        payload.get("employee")
        or payload.get("name")
        or payload.get("employee_id")
    )

    if not employee_id:
        log_event(event="webhook", outcome="bad_request")
        return jsonify({
            "status": "error",
            "message": (
                "Employee ID is missing from webhook payload."
            )
        }), 400

    started = clock.time()

    try:
        # Always fetch the authoritative record from Frappe.
        employee = fetch_employee(employee_id)
        modified = employee.get("modified")

        # Skip a repeated delivery of the same version.
        if modified and already_processed(employee_id, modified):
            log_event(
                event="webhook",
                employee_id=employee_id,
                outcome="duplicate_skipped",
                modified=modified
            )
            return jsonify({
                "status": "skipped",
                "message": (
                    "This version of the employee was "
                    "already processed."
                ),
                "employee_id": employee_id
            }), 200

        # Transform Frappe employee into SCIM.
        scim_user = build_scim_user(employee)

        # Submit to Entra, retrying temporary failures.
        entra_response = upload_with_retry(scim_user)

        if modified:
            mark_processed(employee_id, modified)

        log_event(
            event="webhook",
            employee_id=employee_id,
            outcome="accepted",
            active=scim_user["active"],
            entra_http_status=entra_response.status_code,
            change_location=entra_response.headers.get("Location"),
            duration_ms=int((clock.time() - started) * 1000)
        )

        return jsonify({
            "status": "accepted",
            "message": (
                "Entra accepted the SCIM Bulk Upload request. "
                "Check provisioning logs for completion."
            ),
            "employee_id": employee_id,
            "employee_active": scim_user["active"],
            "employee_hire_date": scim_user[
                SCIM_CONTOSO
            ].get("HireDate"),
            "employee_leave_date": scim_user[
                SCIM_ENTRA
            ].get("employeeLeaveDateTime"),
            "entra_http_status": entra_response.status_code,
            "entra_location": entra_response.headers.get("Location")
        }), 202

    except requests.exceptions.HTTPError as error:

        response_text = ""
        status = None

        if error.response is not None:
            response_text = error.response.text
            status = error.response.status_code

        app.logger.exception(
            "HTTP error during provisioning."
        )

        log_event(
            event="webhook",
            employee_id=employee_id,
            outcome="failed",
            error="http_error",
            http_status=status,
            details=response_text[:500]
        )
        record_failure(employee_id, f"http_error {status}")

        return jsonify({
            "status": "error",
            "message": "An HTTP error occurred during provisioning.",
            "details": response_text
        }), 502

    except requests.exceptions.RequestException:

        app.logger.exception(
            "Request error during provisioning."
        )

        log_event(
            event="webhook",
            employee_id=employee_id,
            outcome="failed",
            error="request_error"
        )
        record_failure(employee_id, "request_error")

        return jsonify({
            "status": "error",
            "message": "A network or API request error occurred."
        }), 502

    except ValueError as error:

        log_event(
            event="webhook",
            employee_id=employee_id,
            outcome="failed",
            error="invalid_data",
            details=str(error)
        )
        record_failure(employee_id, f"invalid_data: {error}")

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 422

    except Exception as error:

        app.logger.exception(
            "Unexpected provisioning error."
        )

        log_event(
            event="webhook",
            employee_id=employee_id,
            outcome="failed",
            error="unexpected",
            details=str(error)
        )
        record_failure(employee_id, f"unexpected: {error}")

        return jsonify({
            "status": "error",
            "message": "An unexpected provisioning error occurred."
        }), 500


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
