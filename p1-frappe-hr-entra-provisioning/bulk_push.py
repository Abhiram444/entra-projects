import os
import sys, time, json, argparse
import requests
from dotenv import load_dotenv

load_dotenv()

from app import ENTRA_BULK_UPLOAD_URL, SCIM_BULK, fetch_employee, build_scim_user
from entra_auth import get_entra_access_token

BATCH_SIZE = 50


def get_active_employee_ids():
    base_url = os.environ["FRAPPE_URL"].rstrip("/")
    key = os.environ["FRAPPE_API_KEY"]
    secret = os.environ["FRAPPE_API_SECRET"]

    response = requests.get(
        f"{base_url}/api/resource/Employee",
        headers={"Authorization": f"token {key}:{secret}"},
        params={
            "filters": json.dumps([["status", "=", "Active"]]),
            "fields": json.dumps(["name"]),
            "limit_page_length": 0,
        },
        timeout=60,
    )
    response.raise_for_status()

    ids = []
    for row in response.json()["data"]:
        ids.append(row["name"])
    return ids


def upload_batch(scim_users):
    if len(scim_users) > BATCH_SIZE:
        raise ValueError(f"A batch can have at most {BATCH_SIZE} users.")

    if not ENTRA_BULK_UPLOAD_URL:
        raise ValueError("ENTRA_BULK_UPLOAD_URL is not configured.")

    token_data = get_entra_access_token()
    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/scim+json",
        "Accept": "application/scim+json",
    }

    operations = []
    for scim_user in scim_users:
        operations.append({
            "method": "POST",
            "bulkId": scim_user["externalId"],
            "path": "/Users",
            "data": scim_user,
        })

    bulk_payload = {
        "schemas": [SCIM_BULK],
        "Operations": operations,
    }

    response = requests.post(
        ENTRA_BULK_UPLOAD_URL,
        headers=headers,
        json=bulk_payload,
        timeout=60,
    )

    if response.status_code not in [200, 201, 202]:
        response.raise_for_status()

    return response


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    ids = get_active_employee_ids()
    if args.limit > 0:
        ids = ids[:args.limit]

    print(f"Active employees selected: {len(ids)}")
    print(f"First 3 IDs: {ids[:3]}")

    if args.dry_run:
        print("Dry run - nothing sent.")
        return

    failed = []
    built = []
    for employee_id in ids:
        try:
            employee = fetch_employee(employee_id)
            scim_user = build_scim_user(employee)
            built.append((employee_id, scim_user))
        except Exception as error:
            print(f"BUILD FAILED {employee_id}: {error}")
            failed.append(employee_id)

    sent = 0
    for i in range(0, len(built), BATCH_SIZE):
        chunk = built[i:i + BATCH_SIZE]
        batch_number = i // BATCH_SIZE + 1

        chunk_ids = []
        chunk_users = []
        for employee_id, scim_user in chunk:
            chunk_ids.append(employee_id)
            chunk_users.append(scim_user)

        try:
            response = upload_batch(chunk_users)
            sent += len(chunk_users)
            print(
                f"Batch {batch_number}: {len(chunk_users)} users, "
                f"HTTP {response.status_code}, "
                f"Location {response.headers.get('Location')}"
            )
        except Exception as error:
            print(f"Batch {batch_number} FAILED: {error}")
            failed.extend(chunk_ids)

        time.sleep(1)

    print(f"Done. Sent: {sent}. Failed: {len(failed)} {failed}")


if __name__ == "__main__":
    main()
