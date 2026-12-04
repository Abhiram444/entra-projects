# Entra Projects

Hands-on Microsoft Entra ID projects built and tested in my own lab tenant (a lab, not a production system). Each project has its own README with what was run, the evidence, and what is still only proposed.

| Project | Topic | Status |
|---|---|---|
| [p1-nonhuman-identity-audit](p1-nonhuman-identity-audit) | Auditing app registrations and service identities | Planned |
| [p2-privileged-access-governance](p2-privileged-access-governance) | Privileged roles and access governance | Planned |
| [p3-identity-posture-report](p3-identity-posture-report) | Identity security posture reporting | Planned |
| [p4-guest-access-lifecycle](p4-guest-access-lifecycle) | External and guest user lifecycle | Planned |
| [p5-secure-app-onboarding](p5-secure-app-onboarding) | Bulk user onboarding, safe cleanup, certificate-based app identity | **Done, tested in lab** |

## Tools

PowerShell 7, Microsoft Graph PowerShell SDK, Microsoft Entra ID, Git and GitHub.

## Lab setup

One shared lab tenant. All test users are tagged `IAM-Lab-Test`, secrets stay out of the repo, and every script supports `-WhatIf` where it changes anything.