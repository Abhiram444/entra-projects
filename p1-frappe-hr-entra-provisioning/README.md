# P1: Frappe HR to Microsoft Entra ID Provisioning

### HR changes create, update and disable Entra accounts on their own, and decide who can sign in to apps

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-Provisioning%20and%20SSO-0078D4) ![Status](https://img.shields.io/badge/status-built%20and%20tested-107C10) ![Date](https://img.shields.io/badge/built-Dec%202026-5C6B7A)

---

## The project in 60 seconds

**What is this?** HR saves an employee in Frappe HR. A small service sends the record to Entra, which creates or updates the user. Entra Lifecycle Workflows then run the joiner, mover and leaver tasks. Two test apps show who may sign in and how each failure looks in the logs.

**An easy way to see it:**

| By hand | This project |
|---|---|
| IT creates accounts from emails | The HR record is the source. The account follows it |
| A leaver's account stays on until someone remembers | The Leaver workflow disables it on the leave date |
| Access is given when someone asks | A group or assignment decides who can sign in |

### At a glance

| | |
|---|---|
| **Problem** | Accounts are created, changed and removed by hand, late and inconsistently |
| **Solution** | API-driven inbound provisioning (SCIM) from Frappe HR, Lifecycle Workflows for joiner, mover and leaver, and SAML and OIDC test apps |
| **Built with** | Frappe HR, Python Flask, Cloudflare quick tunnel, Microsoft Entra provisioning API and Lifecycle Workflows |
| **Evidence** | 38 screenshots in `evidence/` |

### What was proven

| | Result |
|---|---|
| ✅ | An HR change reaches Entra: create, job title, department and status Left each updated the user |
| ✅ | A bulk load of 500 active employees: 10 batches of 50, 499 users created |
| ✅ | Workflows ran on schedule: Joiner on 7 Dec, Mover on 497 users with 0 failed, Leaver on 8 Dec with 3 of 3 tasks |
| ✅ | An unassigned or removed user is blocked (AADSTS50105). Failures show in the logs by code (50011, 7000215) |
| ⚠️ | The `mail` attribute shows empty in Graph although the provisioning log says it was set. Cause not found |
| ⚠️ | Retry logic is written but was never exercised by a real failure |
| ⚠️ | The Flask development server and the Cloudflare quick tunnel are for the lab only |

### The big picture

![P1 architecture](architecture.png)

---

> **Status: built and tested.** Joiner, Mover and Leaver were confirmed on schedule. Known limits are listed below.
>
> Environment: dedicated test tenant `iam-lab`.

HR-driven joiner, mover and leaver (JML) automation, plus application sign-in tests on the same Entra users.

- **Account lifecycle:** Frappe HR is the source of truth. Changes made by HR in Frappe are sent to Microsoft Entra ID through API-driven inbound provisioning (SCIM). Entra Lifecycle Workflows then run the joiner, mover and leaver tasks on the right dates.
- **Application access (SSO):** two test apps, one SAML and one OpenID Connect (OIDC), show what Entra sends to an app, who is allowed in (assignment and group), and how each failure shows up in the sign-in logs.

## Architecture

The diagram has two bands. The top band, **Account lifecycle**, runs from Frappe HR to the joiner, mover and leaver workflows. The bottom band, **Application sign-in**, shows who may sign in to the two test apps. The numbers 1 to 6 match the results strip under the diagram. Both start from the same box, **Microsoft Entra ID users**.

**Account lifecycle (top of the diagram)**

1. HR saves an Employee in **Frappe HR**. The `on_update` webhook sends only the employee ID, with a secret header, through the **Cloudflare quick tunnel** (lab only).
2. The **Flask service** (`app.py`) checks the secret, re-reads the full record from Frappe, and turns it into a SCIM user. It writes to the **local state files** (log, duplicate check, failed events).
3. Flask gets an Entra token (client credentials) and sends the user to the **Entra provisioning API** (`/bulkUpload`, HTTP 202). `bulk_push.py` uses the same API to load many employees at once.
4. Entra creates or updates the user in **Microsoft Entra ID users**, matched on `externalId`.
5. **Lifecycle Workflows** run the **Joiner** (hire date), **Mover** (department change) and **Leaver** (leave date) tasks.

**Application sign-in (bottom of the diagram)**

6. A user from Entra ID users signs in to a test app. Entra checks whether the user is allowed in (**Assignment required = Yes**).
7. **P1-OIDC-Test (OIDC):** access comes through the security group **P1-App-Access**. A member gets a code at the redirect URI. A non-member, or a member who was removed, is blocked.
8. **P1-SAML-test (SAML):** users are assigned directly. An assigned user gets a signed assertion at the Reply URL. An unassigned user is blocked.
9. Every block or error is recorded in the **Sign-in logs** with an `AADSTS` code (dashed lines in the diagram).

- The webhook only carries the employee ID. Flask always re-reads the full record from Frappe, so a late or repeated event can never overwrite newer data.
- Flask authenticates to Entra as an app (client credentials flow, no signed-in user) using the `SynchronizationData-User.Upload` application permission.
- Entra matches users by `externalId` (the Frappe employee ID), so re-sending a user updates it and does not create a duplicate.

## Components

| File | Purpose |
|---|---|
| `app.py` | Flask service: `/health`, `/webhook/employee`, Frappe fetch, SCIM transform, Entra upload, reliability layer |
| `entra_auth.py` | Gets the Entra access token (client credentials) |
| `bulk_push.py` | One-time or recovery bulk load of all Active employees, 50 per BulkRequest |

## Frappe to Entra attribute mapping

| Frappe field | SCIM attribute | Entra attribute |
|---|---|---|
| name (HR-EMP-xxxxx) | externalId | employeeId |
| company_email | userName, emails | userPrincipalName, mailNickname, mail |
| first_name, last_name | name.givenName, name.familyName | givenName, surname |
| employee_name | displayName | displayName |
| designation | title | jobTitle |
| department | enterprise extension `department` | department |
| date_of_joining | custom extension `HireDate` | employeeHireDate |
| relieving_date | Entra extension `employeeLeaveDateTime` | employeeLeaveDateTime |
| reports_to | enterprise extension `manager` | manager |
| status = Active | active | accountEnabled |

Dates: the Frappe joining date is sent as 00:00 UTC. The relieving date is treated as the end of the last working day in India Standard Time (23:59:59 IST, sent as UTC, for example `2026-12-08T18:29:59Z`).

Required fields (the record is rejected before it reaches Entra if any is missing): employee ID, name, company email, first name, last name, department, designation, joining date, status.

## Lifecycle Workflows

All three workflows are scoped to users of type Member whose `employeeId` starts with `HR-EMP`.

| Workflow | Trigger | Tasks |
|---|---|---|
| Joiner | time based on `employeeHireDate` | Enable user account, add user to groups |
| Mover | attribute change on `department` | remove user from selected groups, add user to groups |
| Leaver | time based on `employeeLeaveDateTime`, 0 days | disable account, remove from all groups, remove from all Teams |

Workflows run on a schedule (about every 3 hours), and can also be run on demand for a chosen user.

## Reliability and security

- **Webhook authentication:** a custom `X-Frappe-Webhook-Secret` header, compared in constant time. Wrong or missing secret returns 401.
- **Duplicate protection:** the record's Frappe `modified` timestamp is stored per employee (SQLite). The same version delivered again returns 200 `skipped`. The timestamp is stored only after Entra accepts the upload, so a failed attempt can be retried.
- **Retry:** up to 3 attempts with 2 s and 4 s waits for network errors, HTTP 429 and HTTP 5xx. Other 4xx errors are not retried.
- **Validation:** missing or unsupported data returns 422 and nothing is sent to Entra.
- **Structured logging:** one JSON line per event in `provisioning.log` (outcome, employee ID, HTTP status, audit-log location, duration).
- **Failure record:** every failed event is appended to `failed_events.jsonl` with the employee ID and reason.
- **Secrets:** all configuration comes from `.env`, which is not committed. The webhook secret was rotated after the lab setup.

## Setup

1. Create a virtual environment and install the packages:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install flask requests python-dotenv
   ```
2. Create `.env` in the project folder:
   ```
   FRAPPE_URL=
   FRAPPE_API_KEY=
   FRAPPE_API_SECRET=
   FRAPPE_WEBHOOK_SECRET=
   ENTRA_TENANT_ID=
   ENTRA_CLIENT_ID=
   ENTRA_CLIENT_SECRET=
   ENTRA_BULK_UPLOAD_URL=
   ```
3. In Entra: set up an API-driven inbound provisioning app, register an application for Flask, and grant it the `SynchronizationData-User.Upload` application permission with admin consent.
4. In Frappe: create a Webhook on the Employee DocType, doc event `on_update`, method POST, with the `X-Frappe-Webhook-Secret` header and a JSON body containing the employee ID (`{"employee_id": "{{ doc.name }}"}`).
5. Run the service and expose it:
   ```
   python3 app.py
   ```
   For the lab, a Cloudflare quick tunnel to `http://127.0.0.1:5000` makes it reachable. Its address changes every restart, so the Frappe webhook URL must be updated each time.

Bulk load of all Active employees:
```
python3 bulk_push.py --dry-run
python3 bulk_push.py --limit 5
python3 bulk_push.py
```

## Tested

| Test | Result |
|---|---|
| Create employee in Frappe | user created in Entra |
| Update designation | `jobTitle` updated |
| Department change | `department` updated |
| Set status Left with relieving date | account disabled, leave date set |
| Missing required field | 422, nothing sent to Entra, failure recorded |
| Same version delivered twice | second call skipped |
| Missing or wrong secret | 401, event logged |
| Bulk load of 500 Active employees | 10 batches of 50, all accepted; 499 users created |
| Joiner workflow on demand | account enabled, user added to group |
| Leaver workflow on demand | account disabled, removed from groups |
| Mover workflow (scheduled) | ran for 497 users, 2 tasks each, 0 failed |
| Joiner workflow (scheduled) | ran on 7 Dec for a test user, 0 failed |
| Leaver workflow (scheduled) | ran on 8 Dec at 4:53 PM for HR-EMP-00496 (relieving date 7 Dec), 3 of 3 tasks completed, 0 failed; Graph shows `AccountEnabled` False |

## Known limitations

- **`mail` attribute:** the provisioning log reports `mail` as set, but Graph shows it empty, and Entra lists it as modified on every update. Cause not yet found. The user principal name carries the identity and no workflow depends on `mail`.
- **Duplicate user principal name:** the UPN comes from the Frappe company email. If it matches an existing Entra account, Entra rejects that user and reports `AzureActiveDirectoryDuplicateUserPrincipalName` in the Provisioning logs after the 202 response. Flask cannot detect this, because it only has the upload permission. Company emails must be unique in Frappe.
- **Retry logic:** implemented but not yet exercised by a real temporary failure.
- **Automatic workflow runs:** the Mover ran on the schedule (497 users processed in one run after the bulk load set `department` for the first time, 0 failed). The scheduled Joiner ran on 7 Dec (a Joiner Test user, run type Scheduled, 0 failed). The scheduled Leaver ran on 8 Dec at 4:53 PM for HR-EMP-00496 (run type Scheduled, 3 of 3 tasks completed, 0 failed) and Graph confirmed the account disabled. Entra processed a leave date that was already in the past. In that run the remove-from-groups and remove-from-Teams tasks completed with nothing to remove (the user was in no groups or teams), so the run proves the disable; the group removal was proved earlier on demand.
- **Lab hosting:** the Flask development server and the Cloudflare quick tunnel are for the lab only. Production needs a WSGI server and fixed hosting, for example Azure App Service with a stable URL.
- **State reset:** if the duplicate-protection database is deleted, the next delivery of each employee is processed again, which is harmless because Entra matches by `externalId`.


## SSO extension: summary

| App | Protocol | What Entra returns | Who may sign in | Tested (details in the sections below) |
|---|---|---|---|---|
| `P1-SAML-test` | SAML | signed assertion posted to the Reply URL | users assigned directly, Assignment required = Yes | assigned user signs in, unassigned user blocked (AADSTS50105), claim change, signing certificate rotation |
| `P1-OIDC-Test` | OpenID Connect (OAuth 2.0) | one-time code at the redirect URI | members of the group `P1-App-Access`, Assignment required = Yes | member signs in, non-member and removed member blocked (AADSTS50105), wrong redirect URI (AADSTS50011), valid and invalid client secret (AADSTS7000215) |

What this shows:
- HR data reaches the application: a `Department` claim set from Frappe appeared in the SAML token.
- Access follows the group: adding or removing a user in `P1-App-Access` changes who can start a new sign-in.
- Each failure can be found in the sign-in logs by its error code. The SSO troubleshooting drill at the end of the SAML section lists the cause and fix for each.

## Application sign-in test (SAML)

A non-gallery enterprise application, `P1-SAML-test`, was set up for SAML single sign-on to check what Entra sends to an application and how an access failure shows up in the sign-in logs. There was no real service provider, so Entra posted the signed assertion to a request-catcher address set as the Reply URL, and the token was decoded from the posted form value.

| Check | Result |
|---|---|
| Identifier and Reply URL in the token | Audience equals the Identifier; Recipient and Destination equal the Reply URL |
| Issuer and NameID | Entra tenant issuer; NameID is the user principal name in email format |
| Token lifetime | valid from 5 minutes before issue to 1 hour after |
| Assignment required = Yes, user assigned | sign-in succeeded and the token was delivered |
| Assignment required = Yes, user removed | AADSTS50105 shown to the user; sign-in log error code 50105, reason "not a direct member of a group with access"; the log's additional details name the fix (assign the user) |
| Global Administrator, not assigned | still signed in with Assignment required = Yes, so access tests need a normal user |

Claim change: adding a `Department` claim (source `user.department`) in Attributes & Claims showed up in the next token with the user's department from Frappe, so HR data reaches the application. A claim whose source attribute is empty is dropped from the token; the `emailaddress` claim was missing for the test user, which fits the empty `mail` noted under Known limitations (likely cause, not confirmed).

### SSO troubleshooting drill

| Failure | What the user sees | Where it shows in Entra | Fix |
|---|---|---|---|
| Reply URL mismatch | AADSTS50011 error page | Sign-in log row with error 50011 (tested, evidence 26, 27) | Make the app's Reply URL match the one in Entra |
| User not assigned | AADSTS50105 error page | Sign-in log row with error 50105 (tested, evidence 23, 24, 31, 32) | Assign the user or a group, or turn off Assignment required |
| Changed or missing claim | Login works but the app gets the wrong or no value | Not an error; the token content differs (tested: `Department` added, `emailaddress` dropped when `mail` was empty) | Fix the claim mapping or the source attribute |
| New signing certificate | Every login fails at the app (signature validation failed) | Entra's sign-in log still shows Success, because the failure is at the app | Upload the new certificate or metadata to the app |

Certificate rotation was done on `P1-SAML-test`: a new certificate was added (Inactive), then made Active (evidence 36 to 38). There was no real application checking signatures, so the app-side failure in the last row is the known behaviour and was not reproduced here. In real life: add the new certificate as Inactive, update the app, then make it Active.

## Application sign-in test (OIDC)

An app registration, `P1-OIDC-Test` (single tenant, one Web redirect URI, one client secret), was used to check the OpenID Connect authorization code flow and two common failures.

| Check | Result |
|---|---|
| Sign-in with the registered redirect URI | Entra signed the user in and returned a one-time `code` and the same `state` to the redirect URI |
| Redirect URI changed to one that is not registered | AADSTS50011 shown to the user; the sign-in log has error code 50011 with the failure reason. The fix is to send the registered URI, or add the new one to the app registration |
| App signs in as itself with the correct client secret | access token issued, valid for about an hour (client credentials flow) |
| App signs in with a wrong client secret | AADSTS7000215 "Invalid client secret provided"; the message warns that the secret value must be sent, not the secret ID. It appears under Service principal sign-ins as a Failure, next to the earlier Success |

Notes: the 50011 row in the sign-in logs appeared a few minutes after the error page, so a missing row may only be a delay. An expired secret gives AADSTS7000222 instead (not tested). The test user was outside the Conditional Access scope, so the sign-in was single-factor.

## Group-based access test

The OIDC app `P1-OIDC-Test` has Assignment required set to Yes and access is given through the security group `P1-App-Access` (assigned membership). Tested with the same sign-in URL each time.

| Check | Result |
|---|---|
| User in the group | sign-in succeeded and the code was returned to the redirect URI |
| User not in the group | AADSTS50105 (blocked, not a member of a group with access) |
| Same user removed from the group (about 3 minutes later, new sign-in) | AADSTS50105 |

Notes:
- Removing a user from the group stops new sign-ins. A token the user already holds stays valid until it expires, so a leaver also needs the account disabled and sessions revoked.
- The group and both test apps each have one owner (the lab admin). In a real tenant, a second owner is needed, because the Leaver workflow disables a leaver but does not name a replacement owner for the groups and apps they owned.

## Evidence

Screenshots from the live lab tenant are in `evidence/`.

| File | Shows |
|---|---|
| 01, 02 | Provisioning logs: users created through API-driven inbound provisioning (bulk load and single user) |
| 03 | Update synced from Frappe (job title change) |
| 04, 05, 06 | Leaver workflow: trigger on `employeeLeaveDateTime`, scope, and tasks |
| 07 | Leaver run completed (on demand) |
| 08, 09 | Joiner tasks completed; runs list with a Scheduled run |
| 10, 11 | Mover run on 497 users (scheduled) and its tasks |
| 12 | Webhook accepted (202) after rotating the shared secret |
| 13, 14 | Bulk push dry run (500 active employees selected) and 499 users in Entra |
| 15 | Frappe webhook on Employee `on_update`, POST JSON to the Flask service |
| 16, 17, 18 | Scheduled Leaver run (8 Dec, 4:53 PM): Workflow execution type Scheduled, the run for Imran Patel (3 of 3 tasks), and his completed tasks |
| 19, 20 | SAML test app: user assigned; Properties with Assignment required set to Yes (IDs blurred) |
| 21, 22 | SAML token delivered to the Reply URL for an assigned user (IP address, IDs and token body blurred) |
| 23, 24 | Unassigned user blocked with AADSTS50105, and the matching sign-in log entry (error code 50105) |
| 25 | OIDC: sign-in returns the authorization code and state to the redirect URI (code blurred) |
| 26, 27 | OIDC: redirect URI mismatch, AADSTS50011 page and the sign-in log entry |
| 28, 29 | OIDC: client credentials with a valid and an invalid secret (AADSTS7000215) and the Service principal sign-ins log |
| 30, 31, 32 | Group access: member signs in (code blurred), non-member blocked, removed member blocked (AADSTS50105) |
| 33, 34, 35 | Owners of the group `P1-App-Access` and of the two test apps |
| 36, 37, 38 | SAML signing certificate: original Active, new certificate added as Inactive, new certificate made Active (thumbprints blurred) |

