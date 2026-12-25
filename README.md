# Entra Projects

### Seven Microsoft Entra projects that follow every kind of identity in a company: employees, admins, apps, partners, remote users and the on-premises directory

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-7%20projects-0078D4) ![Status](https://img.shields.io/badge/status-all%20built%20and%20tested-107C10) ![Evidence](https://img.shields.io/badge/evidence-about%20200%20redacted%20files-5C6B7A)

---

## The repo in 60 seconds

**What is this?** A company does not have one kind of identity. It has employees who join and leave, admins with powerful roles, apps and pipelines that sign in without a person, partners from outside, remote staff who need a private app, and an old on-premises directory that still has to work. Each of these breaks in its own way.

I built one project for each of them in a dedicated Microsoft Entra test tenant. Each project has the problem, the setup, the solution, the evidence, and a list of what was **not** proven.

**An easy way to see it:**

| A company with gaps | This repo |
|---|---|
| Accounts made by hand from emails | The HR record creates, changes and disables the account (P1) |
| Admins who hold powerful roles all year | Roles are activated for a few hours, with MFA and approval (P2) |
| Apps and pipelines nobody owns | Every app has an owner, and a pipeline signs in without a secret (P3) |
| Partners who are never removed | Each guest has a sponsor, MFA and a review (P4) |
| A VPN that opens the whole network | One private app, reached through Entra with MFA (P5) |
| Old directory and sign-in servers nobody dares touch | LDAPS, sync and AD FS built, broken on purpose, and one app moved to Entra (P6) |

### The big picture

![Entra Projects architecture](architecture.png)

Source file: [`architecture.svg`](architecture.svg). Each row is one project. It reads left to right: who or what starts it, what I built, what it protects, and what the test showed.

---

## How the projects connect

The seven projects are not separate exercises. They share one tenant and build on each other.

| Link | What it means |
|---|---|
| **P0 is the base** | Its scripts and certificate app identity are the groundwork for the other projects, as its README says |
| **One tenant, one tag** | Test users are tagged `Department = IAM-Lab-Test` (set in P0), so they can be found and removed safely |
| **P1 is the account lifecycle** | HR-driven joiner, mover and leaver, plus two SSO test apps |
| **P2, P4 and P5 use Conditional Access** | Break-glass accounts stay outside the policies (P2), a guest MFA policy runs in Report-only (P4), and the private app requires MFA (P5) |
| **P1 and P6 share SSO** | P1 builds SAML and OIDC test apps in Entra. P6 moves a SAML app from AD FS to Entra |
| **P5 hands over to P6** | P5 used an Active Directory user made by hand, because there was no directory sync. P6 adds Entra Connect |

The same four questions run through every project: **who is this identity, who is accountable for it, what can it reach, and what happens when it should stop.**

---

## What each project solved

### P0: Secure App Onboarding
**Problem:** Bulk user changes are risky, and app secrets leak.
**Setup:** Two PowerShell scripts with validation, `-WhatIf` and a safety cap. An app registration that signs in with a certificate.
**Solution and proof:** 20 users created from a CSV. A re-run skipped all 20. A removal limited to 5 was refused when 20 matched. The app identity reads but its write is refused with 403.
**Not proven:** The scope check shows "can write", not least privilege.
[Open P0](p0-secure-app-onboarding)

### P1: HR to Entra Provisioning
**Problem:** Accounts are created, changed and removed by hand, late and inconsistently.
**Setup:** Frappe HR, a small Flask service, Entra API-driven inbound provisioning, Lifecycle Workflows, and SAML and OIDC test apps.
**Solution and proof:** An HR change reaches Entra. 500 employees were loaded in batches and 499 users were created. Joiner, Mover and Leaver ran on schedule. Unassigned users were blocked with AADSTS50105.
**Not proven:** Retry logic was never exercised by a real failure. The lab tunnel and server are not for production.
[Open P1](p1-frappe-hr-entra-provisioning)

### P2: Privileged Access Governance
**Problem:** Standing admin access, stale role holders and a lockout risk.
**Setup:** PIM eligible roles with MFA and approval, two break-glass accounts outside Conditional Access, access reviews, and a read-only audit script.
**Solution and proof:** Roles ended after 2 hours. A break-glass sign-in worked. A review removed a stale Global Administrator.
**Not proven:** The policies were in Report-only, so the break-glass exclusion was not tested against a blocking policy. One permanent admin remains by choice.
[Open P2](p2-privileged-access-governance)

### P3: Non-human Identity Governance
**Problem:** Apps, pipelines and AI agents have no owner, old secrets and wide permissions.
**Setup:** Entra admin portal only. An app review, a federated credential, a sign-in review, and an agent blueprint with an owner and a sponsor.
**Solution and proof:** 8 of 11 apps had no owner and all have one now. A secret was rotated. A federated credential was saved for one repository and branch.
**Not proven:** A real GitHub Actions run, and a real agent identity.
[Open P3](p3-identity-posture-report)

### P4: Partner and Guest Access Lifecycle
**Problem:** Guests stay on after the work ends, with nobody accountable.
**Setup:** Sponsors, a catalog and access package, a guest MFA policy, an access review, and disable then delete.
**Solution and proof:** Guests signed in with a one-time passcode. The MFA policy recorded in Report-only. A disabled guest was blocked, and a deleted guest stayed recoverable for 30 days.
**Not proven:** A guest requesting the package, sponsor approval and expiry.
[Open P4](p4-guest-access-lifecycle)

### P5: Private Access and Hybrid App Access
**Problem:** A VPN exposes the whole network, and legacy Kerberos apps do not work from outside.
**Setup:** A Windows Server in Azure with a domain, an IIS app and an Entra connector. A Mac with the Global Secure Access client.
**Solution and proof:** The Mac reached one private app with MFA, no VPN and no inbound port. Kerberos single sign-on worked. A stopped connector was found and fixed.
**Not proven:** The MFA policy covers the Private Access app only. The Application Proxy path is single-factor.
[Open P5](p5-private-access)

### P6: Hybrid Directory
**Problem:** Certificates, sync and federation fail quietly and stop sign-ins.
**Setup:** The same Windows Server with a certificate authority and LDAPS, Entra Connect with password hash sync of one OU, and an AD FS trust for a test app.
**Solution and proof:** LDAPS connected with the lab certificate. 84 sync runs, all success. The same test app signed a synced user in through Entra. Three runbooks came out of the drills.
**Not proven:** An AD FS sign-in to the test app, the real cutover, the duplicate-attribute drill, and why the certificate rollover showed no failure.
[Open P6](p6-hybrid-directory)

---

## How to read each project

Every project README has the same shape: the problem, the plan, the steps, the troubleshooting, the solution, and the limits. Each has an `architecture.png` that reads left to right, with numbered points that match the results under it.

One rule runs through all of them: every result is marked **tested** (I did it and have a screenshot) or **proposed for production** (not tested). Nothing is claimed that was not run.

## Evidence

About 200 screenshots and reports in the `evidence/` folder of each project. Tenant, subscription and object IDs, emails, IP addresses, device names and thumbprints are blurred. No secret, key or token is stored in the repo, and `.gitignore` blocks the usual file types.

## Tools

Microsoft Entra ID, Conditional Access, PIM, access reviews, Lifecycle Workflows, Entra Connect, Private Access and Application Proxy, AD FS and AD CS, Windows Server 2025, PowerShell 7 and the Microsoft Graph PowerShell SDK, Python Flask, Frappe HR, Intune, Git and GitHub.

## Test environment

One dedicated Microsoft Entra test tenant, `iam-lab`, with trial licences. One Windows Server VM in Azure for P5 and P6, deleted after P6 so it no longer costs anything. One Mac enrolled in Intune. This is not a production system.

## Repo layout

| Folder | Project |
|---|---|
| [`p0-secure-app-onboarding`](p0-secure-app-onboarding) | Bulk user scripts and certificate app identity |
| [`p1-frappe-hr-entra-provisioning`](p1-frappe-hr-entra-provisioning) | HR-driven joiner, mover, leaver and SSO |
| [`p2-privileged-access-governance`](p2-privileged-access-governance) | PIM, break-glass, access reviews |
| [`p3-identity-posture-report`](p3-identity-posture-report) | Apps, workload identity, AI agents |
| [`p4-guest-access-lifecycle`](p4-guest-access-lifecycle) | Guests, sponsors, review, removal |
| [`p5-private-access`](p5-private-access) | Private Access, Application Proxy, Kerberos |
| [`p6-hybrid-directory`](p6-hybrid-directory) | LDAPS, Entra Connect, AD FS to Entra SSO, three runbooks |
