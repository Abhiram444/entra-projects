# Entra Projects

Hands-on Microsoft Entra ID projects, built and tested in my own lab tenant (a lab, not a production system). Each project has its own README with what was run, the evidence, and what is only proposed.

| Project | Topic | Status |
|---|---|---|
| [p1-frappe-hr-entra-provisioning](p1-frappe-hr-entra-provisioning) | HR-driven user lifecycle: Frappe HR to Entra provisioning and Lifecycle Workflows | **Built and tested in lab** (Joiner, Mover and Leaver all confirmed on schedule) |
| [p2-privileged-access-governance](p2-privileged-access-governance) | Privileged roles and access governance | Planned |
| [p3-identity-posture-report](p3-identity-posture-report) | Non-human identity governance: apps, workload identity, AI agents | Built |
| [p4-guest-access-lifecycle](p4-guest-access-lifecycle) | External and guest user lifecycle | Planned |
| [p5-secure-app-onboarding](p5-secure-app-onboarding) | Bulk user onboarding, safe cleanup, certificate-based app identity | **Done, tested in lab** |
| [p6-nonhuman-identity-audit](p6-nonhuman-identity-audit) | Auditing app registrations and service identities | Parked (placeholder) |

## What each project covers

- **P5, Secure App Onboarding (done):** creates users in bulk from a CSV with validation, safe re-runs, a results record and `-WhatIf`; removes them safely by tag with a hard safety cap; and uses an app identity that signs in with a certificate instead of a client secret. Evidence: 9 live tests, screenshots, and the issues found and fixed.
- **P1, Frappe HR to Entra Provisioning (built, tested in lab):** Frappe HR is the source of truth. A webhook calls a small Flask service, which sends the employee to Entra through API-driven inbound provisioning (SCIM). Lifecycle Workflows then run Joiner, Mover and Leaver tasks. Covers a 500-employee bulk load, duplicate skip, retry, logging, secret rotation and 12 evidence screenshots. Known limits are listed in its README.
- **P2, Privileged Access Governance (planned):** review privileged role assignments and emergency accounts, then apply just-in-time access and access reviews.
- **P3, Non-human identity governance:** review of application identities with fixes, a federated credential for workload identity, and an AI agent blueprint with sponsor and owner governance. Portal only.
- **P4, Guest Access Lifecycle (planned):** invite and review guest users, and remove their access when it is no longer needed.

## How each project is written

Every project README separates **what was tested in the lab** (with evidence) from **what is proposed for production** (not tested), so it is clear what was actually run.

## Tools

PowerShell 7, Microsoft Graph PowerShell SDK, Microsoft Entra ID, Git and GitHub.

## Lab setup

One shared lab tenant. Test users are tagged `IAM-Lab-Test`, secrets and keys stay out of the repo, and every script that changes anything supports `-WhatIf`.