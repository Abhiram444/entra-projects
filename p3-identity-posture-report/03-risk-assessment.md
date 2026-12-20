# 03 Risk assessment

As of 20 Dec 2026. Status "Open" means the fix is planned and not yet done.

| Risk | App | Finding | Fix | Status |
|---|---|---|---|---|
| High | ConnectSyncProvisioning_DC01 | Certificate expired, no sign-in in 1 month | Renew or remove | Open (report only) |
| High | P3-WideAccess-Test | Directory.Read.All with admin consent, no owner | Remove the permission, assign owners | Open |
| Medium | iam-lab-automation | 7 broad read permissions | Keep only what the automation needs | Open (report only) |
| Medium | P3-Expiring-Test | Secret ends 31 Dec 2026 | Rotate before it expires | Open |
| Medium | 8 of 11 apps | No owner | Assign 2 owners each | Open |
| Low | sailpoint-lab-connector | No enterprise app, requested permissions can never be granted, secret valid to Jun 2027, no sign-in in 1 month | Remove the 2 ungranted permissions; delete the registration if not needed | Open |
| Low | Provision-Employees-From-FrappeHR, LAB-App-Inventory | No credentials or permissions, no sign-in in 1 month | Confirm, then delete | Open |

Not checked: app management policies and directory role assignments (Graph only).
