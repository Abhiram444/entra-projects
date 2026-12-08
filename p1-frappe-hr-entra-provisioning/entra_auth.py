import os
import requests


def get_entra_access_token():
    tenant_id = os.environ["ENTRA_TENANT_ID"]
    client_id = os.environ["ENTRA_CLIENT_ID"]
    client_secret = os.environ["ENTRA_CLIENT_SECRET"]

    token_url = (
        f"https://login.microsoftonline.com/"
        f"{tenant_id}/oauth2/v2.0/token"
    )

    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": "https://graph.microsoft.com/.default",
        "grant_type": "client_credentials",
    }

    response = requests.post(
        token_url,
        data=payload,
        timeout=30,
    )

    if not response.ok:
        error = response.json()
        print("HTTP status:", response.status_code)
        print("Entra error:", error.get("error"))
        print("Error code:", error.get("error_codes"))
        print("Description:", error.get("error_description"))
        raise SystemExit("Entra authentication failed.")

    token_data = response.json()

    return {
        "access_token": token_data["access_token"],
        "expires_in": token_data["expires_in"],
        "token_type": token_data["token_type"],
    }


if __name__ == "__main__":
    token = get_entra_access_token()

    print("Entra authentication successful.")
    print("Token type:", token["token_type"])
    print("Expires in:", token["expires_in"], "seconds")
    print("Access token: received (hidden)")
