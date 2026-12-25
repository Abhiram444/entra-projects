# P0: Secure App Onboarding and Bulk User Lifecycle (Entra ID lab)

PowerShell and Microsoft Graph automation for creating and removing Entra ID users safely, plus a secret-less app identity for read-only automation.

![P0 architecture](architecture.png)

> **Status: built and tested (4 Dec 2026).** Scripts and a certificate-based app identity; the screenshots and the limits of the evidence are listed below. Groundwork for P1 to P6.
>
> **Environment:** dedicated test tenant (`iam-lab`), not a production system. All test users are tagged `Department = IAM-Lab-Test` so they can be found and removed safely.

## What this project shows

- Bulk user onboarding from a CSV with validation, idempotency and a results record
- Safe, tag-based cleanup with a hard safety cap
- An app identity that signs in with a **certificate, not a client secret**, with read-only Graph permissions
- Least-privilege habits: fail-fast checks, `-WhatIf`, and no secrets in code or in the repo

## Contents

| Path | Purpose |
|---|---|
| `scripts/New-LabUserBatch.ps1` | Creates users from a CSV |
| `scripts/Remove-LabUserBatch.ps1` | Removes users tagged `IAM-Lab-Test` |
| `scripts/New-RandomPassword.ps1` | Generates a one-time password at runtime |
| `evidence/` | Screenshots from the live lab run |
| `tests/` | Test inputs and notes |

## Secure app identity

- App registration `iam-lab-automation` signs in with a **certificate**. No client secret exists, because a secret is a password that can leak or expire, while the private key of a certificate never leaves the machine.
- The key pair was created with `openssl`. Only the public `.cer` file was uploaded to the app registration.
- Graph **application** permissions are read-only: `User.Read.All`, `Group.Read.All`, `Application.Read.All`, `Directory.Read.All`, `AuditLog.Read.All`, `Policy.Read.All`, `RoleManagement.Read.Directory`. An administrator granted consent.
- The private key lives outside the repo (`~/.iam-lab/`, permissions `600`). `.gitignore` blocks `*.key`, `*.pem`, `*.pfx`, `*.p12`, `.env`, `config.json` and any file with `secret` or `token` in the name.
- **Verified on 22 Dec 2026** (screenshots below): `Connect-MgGraph` with the certificate returns `AuthType: AppOnly` and `TokenCredentialType: ClientCertificate`, with `ClientSecret` empty. A read (`Get-MgUser`) works. A write (`New-MgUser`) is refused with `403 Authorization_RequestDenied`, so the app is read-only. The scopes line in the sign-in context is cut off by the terminal (`...`), so the screenshot shows four of them, not the full list.

## New-LabUserBatch

Input CSV columns: `Number, GivenName, Surname, Department, City`

```powershell
Connect-MgGraph -Scopes "User.ReadWrite.All"
New-LabUserBatch -CsvPath ./newusers.csv -WhatIf    # preview, creates nothing
New-LabUserBatch -CsvPath ./newusers.csv            # real run
```

What it does, in order:

1. Validates parameters (existing file, domain pattern `<name>.onmicrosoft.com`).
2. Stops with a clear message if Graph is not connected or `User.ReadWrite.All` is missing.
3. Rejects the whole CSV up front if a required column is missing.
4. Per row: records `Failed` and warns on an empty value; otherwise builds the UPN `lab.bulk<Number>@<domain>`.
5. Skips users that already exist, so it is safe to re-run.
6. Creates the user inside a `ShouldProcess` check, with a new random one-time password, forced change at first sign-in, and a usage location so licences can be assigned.
7. One failing row never stops the others (`try/catch` per row).
8. Writes a results CSV (`UPN, Status, Error, Time`) and a status summary. **Passwords are never printed or saved.**

## Remove-LabUserBatch

```powershell
Remove-LabUserBatch -WhatIf          # review the list first
Remove-LabUserBatch                  # remove
Remove-LabUserBatch -MaxCount 5      # refuses if more than 5 match
```

- Finds users by the `IAM-Lab-Test` tag only.
- **Safety cap:** throws before deleting anything if more users match than `-MaxCount` (default 25).
- Supports `-WhatIf`. Removed users go to Deleted users and can be restored for 30 days.

## Tests run against the live lab tenant

| Test | Result |
|---|---|
| Run while not connected | Refused with a clear message |
| Missing file, folder, or wrong domain | Rejected by parameter validation |
| CSV with one blank Surname | 1 `Failed` (row 5), 19 others processed |
| CSV with a column removed | Rejected before any user was touched |
| `-WhatIf` on 20 rows | 0 users created |
| Real run | 20 users created |
| Re-run | 20 `Skipped` (idempotent) |
| Remove with `-MaxCount 5` | Refused, 0 deleted |
| `-WhatIf`, then real removal | 20 removed, 0 remain, all visible in Deleted users |

## Evidence

![Users created](evidence/users-created.png)
![Users deleted](evidence/users-deleted.png)

Certificate sign-in, read allowed, write denied:

![App-only session](evidence/app-only-session.png)
![App-only context](evidence/app-only-context.png)

The test table above was run in the terminal. Only the create run and the removal run have screenshots.

## Issues found and fixed

| Issue | Why it matters | Fix |
|---|---|---|
| Reused `$row` as the loop variable in a nested loop | It silently overwrote the current row, so the empty-value check read the wrong data | Distinct names: `$row` for the row, `$column` for the column |
| Placeholder text left where the password call belonged | The function refused to load at all | Called the real password function |
| MailNickname built from first and last name | Two people with the same name would collide in Graph | Used `lab.bulk<Number>`, unique per row |
| `New-MgUser` output printed for every user | Full user objects flooded the screen between status lines | `$null = New-MgUser ...` |
| Scope check passed after connecting with `User.Read.All` only | Graph returns earlier consents for the same app, so the check cannot prove least privilege | Documented the limit; production use should be the app-only identity |
| Pasted code differed from the code loaded in the session | Tests ran on a different version than the one reviewed | One source of truth: the `.ps1` file, loaded by dot-sourcing |
| A test checked the wrong rule (bad domain with a missing file) | The domain check was never exercised | One rule per test, with all other inputs valid |
| Deleted users keep their UPN for 30 days | Re-creating the same UPN right after cleanup fails | Use new numbers, or restore from Deleted users |

## Known limits

- The scope check reads the permissions on the current delegated sign-in, so it proves "can write", not "has only the least privilege".
- The write scripts run with a delegated admin sign-in. Moving them to the app-only identity with write permissions is planned, not done.

## Requirements

PowerShell 7, the `Microsoft.Graph.Users` module, and a tenant where you hold User Administrator rights.