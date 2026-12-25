# Entra Projects

Hands-on Microsoft Entra ID projects, built and tested in a dedicated Microsoft Entra test tenant (not a production system). Each project has its own README with what was run, the evidence, and what is only proposed.

| Project | Topic | Status |
|---|---|---|
| [p0-secure-app-onboarding](p0-secure-app-onboarding) | Groundwork: bulk user onboarding, safe cleanup, certificate-based app identity (PowerShell) | **Built and tested** |
| [p1-frappe-hr-entra-provisioning](p1-frappe-hr-entra-provisioning) | HR-driven user lifecycle: Frappe HR to Entra provisioning and Lifecycle Workflows | **Built and tested** (Joiner, Mover and Leaver all confirmed on schedule) |
| [p2-privileged-access-governance](p2-privileged-access-governance) | Privileged roles, break-glass accounts, time-bound activation and access reviews | **Built and tested** |
| [p3-identity-posture-report](p3-identity-posture-report) | Non-human identity governance: apps, workload identity, AI agents | **Built and tested** (portal only) |
| [p4-guest-access-lifecycle](p4-guest-access-lifecycle) | External and guest user lifecycle: sponsors, guest MFA, access review, disable and delete | **Built and tested** (the request, approval and expiry flow is documented as not tested) |
| [p5-private-access](p5-private-access) | Entra Private Access, Application Proxy and Kerberos single sign-on, with MFA | **Built and tested** (tested scope; the MFA policy covers the Private Access app only) |
| [p6-hybrid-directory](p6-hybrid-directory) | LDAPS, Entra Connect and ADFS to Entra SSO | **In progress** (Parts 1 to 3 built, Part 4 pending) |

## What each project covers

- **P0, Secure App Onboarding:** creates users in bulk from a CSV with validation, safe re-runs, a results record and `-WhatIf`; removes them safely by tag with a hard safety cap; and uses an app identity that signs in with a certificate instead of a client secret. Evidence: 9 tests run in the terminal (screenshots for the create and removal runs), screenshots of the certificate sign-in with read allowed and write denied, and the issues found and fixed.
- **P1, Frappe HR to Entra Provisioning:** Frappe HR is the source of truth. A webhook calls a small Flask service, which sends the employee to Entra through API-driven inbound provisioning (SCIM). Lifecycle Workflows then run Joiner, Mover and Leaver tasks. Covers a 500-employee bulk load, duplicate skip, retry, logging, secret rotation and 12 evidence screenshots. Known limits are listed in its README.
- **P2, Privileged Access Governance:** time-bound, approved role activation, two break-glass accounts outside Conditional Access, and reviews of privileged role holders.
- **P3, Non-human identity governance:** review of application identities with fixes, a federated credential for workload identity, and an AI agent blueprint with sponsor and owner governance. Portal only.
- **P4, Guest Access Lifecycle:** guests with sponsors, a catalog and access package, guest MFA in Report-only, an access review, and disable and delete with 30-day recovery. Request, approval and expiry were not tested, and its README says why.
- **P5, Private Access:** a remote Mac reaches one private app through Entra with no VPN and no inbound port. The same app is also published with Application Proxy and Kerberos single sign-on. Tests cover MFA, an unassigned user, a user with no AD account, and a stopped connector. One design gap found: the MFA policy does not cover the Application Proxy path.
- **P6, Hybrid Directory:** LDAPS on a domain controller, Entra Connect sync of a test OU and an AD FS trust, each with a break-it drill. Moving the AD FS app to Entra SSO is still to do.

## How each project is written

Each project folder has an `architecture.png` (with its `.svg` source) that shows the build left to right, with numbered points that match the results listed under the diagram.

Every project README separates **what was tested in the lab** (with evidence) from **what is proposed for production** (not tested), so it is clear what was actually run.

## Tools

PowerShell 7, Microsoft Graph PowerShell SDK, Microsoft Entra ID, Git and GitHub.

## Lab setup

One shared lab tenant. Test users are tagged `IAM-Lab-Test`, secrets and keys stay out of the repo, and every script that changes anything supports `-WhatIf`.