# 01 Application inventory

As of 20 Dec 2026. Source: Microsoft Entra admin center, manual review (App registrations, Enterprise applications, Service principal sign-ins for the last 1 month).

| App | Owner | Credential | Permissions | Last sign-in (1 month) | Enterprise app |
|---|---|---|---|---|---|
| ConnectSyncProvisioning_DC01 | none | Certificate, expired 3 Aug 2026 | ADSynchronization.ReadWrite.All, 3 PasswordWriteback (application) | none | yes |
| FrappeHR-Uploader | Abhi Admin | Secret, ends 6 Mar 2027 | ProvisioningLog.Read.All, SynchronizationData-User.Upload (application); User.Read (delegated) | 8 Dec 2026 | yes |
| iam-lab-automation | none | Certificate, ends 4 Mar 2027 | 7 read permissions (application); User.Read (delegated) | 4 Dec 2026 | yes |
| LAB-App-Inventory | none | none | User.Read (delegated) | none | yes |
| P1-OIDC-Test | none | none | User.Read (delegated) | 17 Dec 2026 | yes |
| P1-SAML-test | Abhi Admin | none | none | none | yes |
| P3-Expiring-Test | Abhi Admin | Secret, ends 31 Dec 2026 | User.Read (delegated) | none | yes |
| P3-Ownerless-Test | none | none | User.Read (delegated) | none | yes |
| P3-WideAccess-Test | none | none | Directory.Read.All (application, consented); User.Read (delegated) | none | yes |
| Provision-Employees-From-FrappeHR | none | none | none | none | yes |
| sailpoint-lab-connector | none | Secret, ends 13 Jun 2027 | Group.Read.All and User.Read.All requested, not granted; User.Read (delegated) | none | **no (orphan)** |

The 7 read permissions on iam-lab-automation: Application.Read.All, AuditLog.Read.All, Directory.Read.All, Group.Read.All, Policy.Read.All, RoleManagement.Read.All, User.Read.All.

Notes
- The "no owner" entries for 8 apps were noted from the Owners page review on 18 Dec 2026.
- Not checked: app management policies (Graph only), directory roles assigned to the service principals.

## Changes after the review (20 Dec 2026)
This table above is the state before the fixes. After the fixes:
- Owners: 9 apps have 2 owners. P3-Ownerless-Test and P3-WideAccess-Test are still ownerless (test apps, deleted at the end).
- P3-Expiring-Test: secret P3-Expiring-v2, ends 18 Jun 2027.
- P3-WideAccess-Test: only User.Read (delegated) remains.
- sailpoint-lab-connector: only User.Read (delegated) remains.

## Cleanup

On 20 Dec 2026 the test objects were deleted: P3-Expiring-Test, P3-Ownerless-Test, P3-WideAccess-Test, P3-Workload-Test and P3-Agent-Blueprint. Evidence: app-registrations-all-after-cleanup.png and agent-blueprints-empty-after-cleanup.png. Real apps were not touched.
