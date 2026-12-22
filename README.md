# Entra Projects

Hands-on Microsoft Entra ID projects, built and tested in a dedicated Microsoft Entra test tenant (not a production system). Each project has its own README with what was run, the evidence, and what is only proposed.

| Project | Topic | Status |
|---|---|---|
| [p1-frappe-hr-entra-provisioning](p1-frappe-hr-entra-provisioning) | HR-driven user lifecycle: Frappe HR to Entra provisioning and Lifecycle Workflows | **Built and tested** (Joiner, Mover and Leaver all confirmed on schedule) |
| [p2-privileged-access-governance](p2-privileged-access-governance) | Privileged roles, break-glass accounts, time-bound activation and access reviews | **Built and tested** |
| [p3-identity-posture-report](p3-identity-posture-report) | Non-human identity governance: apps, workload identity, AI agents | **Built and tested** (portal only) |
| [p4-guest-access-lifecycle](p4-guest-access-lifecycle) | External and guest user lifecycle: sponsors, guest MFA, access review, disable and delete | **Built and tested** (the request, approval and expiry flow is documented as not tested) |
| [p5-secure-app-onboarding](p5-secure-app-onboarding) | Bulk user onboarding, safe cleanup, certificate-based app identity (PowerShell). Earlier work, before the projects above were numbered | **Built and tested** |
| [p6-nonhuman-identity-audit](p6-nonhuman-identity-audit) | Auditing app registrations and service identities | Parked (placeholder) |
| p7-private-access | Entra Private Access, Application Proxy and Kerberos single sign-on | Planned |
| p8-hybrid-directory | LDAPS, Entra Connect and ADFS to Entra SSO | Planned |

## What each project covers

- **P1, Frappe HR to Entra Provisioning:** Frappe HR is the source of truth. A webhook calls a small Flask service, which sends the employee to Entra through API-driven inbound provisioning (SCIM). Lifecycle Workflows then run Joiner, Mover and Leaver tasks. Covers a 500-employee bulk load, duplicate skip, retry, logging, secret rotation and 12 evidence screenshots. Known limits are listed in its README.
- **P2, Privileged Access Governance:** time-bound, approved role activation, two break-glass accounts outside Conditional Access, and reviews of privileged role holders.
- **P3, Non-human identity governance:** review of application identities with fixes, a federated credential for workload identity, and an AI agent blueprint with sponsor and owner governance. Portal only.
- **P4, Guest Access Lifecycle:** guests with sponsors, a catalog and access package, guest MFA in Report-only, an access review, and disable and delete with 30-day recovery. Request, approval and expiry were not tested, and its README says why.
- **P5, Secure App Onboarding:** creates users in bulk from a CSV with validation, safe re-runs, a results record and `-WhatIf`; removes them safely by tag with a hard safety cap; and uses an app identity that signs in with a certificate instead of a client secret. Evidence: 9 live tests, screenshots, and the issues found and fixed.

## How each project is written

Every project README separates **what was tested in the lab** (with evidence) from **what is proposed for production** (not tested), so it is clear what was actually run.

## Tools

PowerShell 7, Microsoft Graph PowerShell SDK, Microsoft Entra ID, Git and GitHub.

## Lab setup

One shared lab tenant. Test users are tagged `IAM-Lab-Test`, secrets and keys stay out of the repo, and every script that changes anything supports `-WhatIf`.