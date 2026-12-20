# 03 Risk assessment

As of 20 Dec 2026. Status "Open" means the fix is planned and not yet done.

| Risk | App | Finding | Fix | Status |
|---|---|---|---|---|
| High | ConnectSyncProvisioning_DC01 | Certificate expired, no sign-in in 1 month | Renew or remove | Open (report only) |
| High | P3-WideAccess-Test | Directory.Read.All with admin consent, no owner | Remove the permission and revoke the consent, assign owners | Done (permission removed, admin consent revoked) |
| Medium | iam-lab-automation | 7 broad read permissions | Keep only what the automation needs | Open (report only) |
| Medium | P3-Expiring-Test | Secret ends 31 Dec 2026 | Rotate before it expires | Done (rotated 20 Dec 2026) |
| Medium | 8 of 11 apps | No owner | Assign 2 owners each | Done for the 6 real apps; the 2 P3 test apps left ownerless on purpose |
| Low | sailpoint-lab-connector | No enterprise app, requested permissions can never be granted, secret valid to Jun 2027, no sign-in in 1 month | Remove the 2 ungranted permissions; delete the registration if not needed | Partly done (2 permissions removed; registration kept) |
| Low | Provision-Employees-From-FrappeHR, LAB-App-Inventory | No credentials or permissions, no sign-in in 1 month | Confirm, then delete | Open |

Not checked: app management policies and directory role assignments (Graph only).

## Finding from the fixes
Removing a permission from the app registration does not revoke admin consent that was already granted. After removing Directory.Read.All from P3-WideAccess-Test, the portal still listed it as "Granted" under "Other permissions granted". The consent was revoked separately on the enterprise app (Permissions, Admin consent tab), and then the permission no longer appeared.

## Changes made on 20 Dec 2026
- Owners: iam-lab-automation, ConnectSync, LAB-App-Inventory, P1-OIDC-Test, Provision-Employees, sailpoint-lab-connector now have 2 owners. FrappeHR-Uploader, P3-Expiring-Test and P1-SAML-test got a second owner. The second owner is a placeholder test user.
- P3-Expiring-Test: new secret added, old secret deleted.
- P3-WideAccess-Test: Directory.Read.All removed and its admin consent revoked.
- sailpoint-lab-connector: Group.Read.All and User.Read.All removed (they were never granted).
- Not changed: expired ConnectSync certificate, the 7 permissions on iam-lab-automation (report only).

## Cleanup

On 20 Dec 2026 the test objects were deleted: P3-Expiring-Test, P3-Ownerless-Test, P3-WideAccess-Test, P3-Workload-Test and P3-Agent-Blueprint. Evidence: app-registrations-all-after-cleanup.png and agent-blueprints-empty-after-cleanup.png. Real apps were not touched.
