# Stage 1 audit: privileged role assignments before changes

Source: PIM > Microsoft Entra roles > Assignments, 13 Dec 2026. Screenshots: `stage1-active.png`, `stage1-eligible.png`.

| Role | Holder | Type | End | Finding |
|---|---|---|---|---|
| Global Administrator | Abhi Admin | Active, direct | Permanent | Standing admin access; the only active human admin |
| Directory Readers | Microsoft service principal | Active | Permanent | Microsoft-managed, expected |
| Global Administrator | pim test | Eligible, direct | Permanent (started 29 Jul 2026) | Stale test account with permanent eligibility |

## Findings
1. Standing Global Administrator access for one admin, with no activation, MFA prompt or approval step.
2. A permanent eligible Global Administrator assignment that has no end date and looks unused.
3. Only one active human administrator and no break-glass account at the start of the project.

## Actions taken
- Added two break-glass accounts (see README).
- Added time-bound eligible assignments for the PA test admins.
- Created access reviews to remove the stale assignment (decision pending).
