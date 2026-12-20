# 04 Compromise report: iam-lab-automation certificate

As of 20 Dec 2026. Draft. Part 1 is from the portal review. Parts 2 to 4 are analysis and proposals, not tested.

## 1. What the app holds
- Credential: one certificate, valid 4 Dec 2026 to 4 Mar 2027.
- 7 application permissions, all read-only: Application.Read.All, AuditLog.Read.All, Directory.Read.All, Group.Read.All, Policy.Read.All, RoleManagement.Read.All, User.Read.All.
- Owner: none.

## 2. What an attacker could do (proposed)
- Read the whole directory: users, groups, apps, policies, role assignments and audit logs.
- Use that to map admins, find weak apps and plan a targeted attack.
- No write permission is granted, so changing or deleting objects is not possible with this app alone.
- Not checked: whether the service principal holds any directory role. A role would widen this.

## 3. How we would notice (proposed)
- Service principal sign-ins for this app: a sign-in from an unusual place or time.
- Sign-ins when the normal automation is not running.

## 4. How we would contain it (proposed)
1. Remove the leaked certificate and add a new one.
2. Review the app's sign-ins for the exposure period.
3. Check the audit log for anything it read that matters.
4. Add owners so someone is accountable for the app.
5. Reduce the 7 permissions to only what the automation needs.
