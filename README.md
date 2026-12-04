# Entra Projects

Hands-on Microsoft Entra ID projects, built and tested in my own lab tenant (a lab, not a production system). Each project solves one real identity and access problem, and has its own README with what was run, the evidence, and what is only proposed.

## Projects

### [P5: Secure App Onboarding](p5-secure-app-onboarding): done, tested in lab
**Problem:** creating many users by hand is slow and error-prone, and automation often relies on stored secrets.
**What it covers:** bulk user onboarding from a CSV (validation, safe re-runs, results record, `-WhatIf`), safe tag-based cleanup with a hard safety cap, and an app identity that signs in with a certificate instead of a client secret.
**Evidence:** 9 live tests, screenshots and the issues found and fixed.

### [P1: Non-Human Identity Audit](p1-nonhuman-identity-audit): planned
**Problem:** app registrations and service principals pile up unnoticed, with old credentials and broad permissions.
**Scope:** inventory apps and their owners, credentials and permissions, and flag the risky ones.

### [P2: Privileged Access Governance](p2-privileged-access-governance): planned
**Problem:** too many standing admin accounts and unclear who holds privileged roles.
**Scope:** review role assignments and emergency accounts, and apply just-in-time access and access reviews.

### [P3: Identity Posture Report](p3-identity-posture-report): planned
**Problem:** security settings drift, and nobody can show whether things are getting better.
**Scope:** report on Conditional Access policies (in report-only mode first) and track the Identity Secure Score before and after changes.

### [P4: Guest Access Lifecycle](p4-guest-access-lifecycle): planned
**Problem:** external guests keep access long after the work ends.
**Scope:** invite and review guest users, and remove access when it is no longer needed.

## How each project is written

Every project README separates **what was tested in the lab** (with evidence) from **what is proposed for production** (not tested), so it is clear what was actually run.

## Tools

PowerShell 7, Microsoft Graph PowerShell SDK, Microsoft Entra ID, Git and GitHub.

## Lab setup

One shared lab tenant. Test users are tagged `IAM-Lab-Test`, secrets and keys stay out of the repo, and every script that changes anything supports `-WhatIf`.