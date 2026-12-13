# p2-privileged-access-governance

## Purpose
Control who holds privileged Entra roles and how they use them. Standing admin access is replaced with time-bound, approved activation (PIM), with two break-glass accounts kept outside Conditional Access, and a review process to remove stale role holders.

## Status
In progress (lab, 13 Dec 2026). Stages 1 to 5 are done and evidenced. The two access reviews are created but had not started yet at the time of this commit. Monitoring evidence, the review outcome, the audit script and the removal of Abhi Admin's standing Global Administrator are still to do.

## Tested in the lab
Run in the `iam-lab` tenant on 13 Dec 2026, unless stated:

- **Starting audit (PIM > Assignments):** Abhi Admin held Global Administrator as permanent active. A stale test account (`pim test`) held Global Administrator as permanent eligible. See `evidence/stage1-audit.md`.
- **Break-glass accounts:** two cloud-only Global Administrators (BreakGlass 01 and 02), permanent, held in the group `CA-BreakGlass`. That group is excluded from all 10 Conditional Access policies, which are in Report-only mode. A break-glass sign-in succeeded, and the Report only tab lists all 10 policies as not applied. Microsoft's mandatory MFA still asked the break-glass account to register Microsoft Authenticator; a Conditional Access exclusion does not bypass it.
- **Eligible assignments:** PA Admin 1 as eligible User Administrator and PA Admin 2 as eligible Global Administrator, both from 11 Dec 2026 to 11 Feb 2027.
- **Role settings:**
  - Global Administrator: 2 hours maximum, Azure MFA and justification on activation, approval required (PA Approver), no permanent eligible assignments, permanent active allowed (for break-glass).
  - User Administrator: 4 hours maximum, Azure MFA and justification on activation, no approval, no permanent eligible assignments.
- **Activation, approval and expiry:** PA Admin 1 activated User Administrator without approval. PA Admin 2 requested Global Administrator, PA Approver approved it, and it became active. Both activations showed an end time 2 hours after activation. Both were then deactivated and the Active tab was empty. The resource audit log shows each step.
- **Observed behaviour:** two "Process role removal request" attempts show as failed in the audit log. They were made within a few minutes of activation, and the later deactivations succeeded. The likely cause is PIM's minimum time before an activation can be removed; this was not verified.
- **Access reviews:** one review per role was created (`P2 review - User Administrator`, `P2 review - Global Administrator`), reviewer PA Reviewer, auto apply on, no response = no change. Both showed Not started at the time of this commit, so no review decisions have been made yet.

## Not done yet
- Review decisions and Apply, then confirm `pim test` is removed.
- PIM Alerts and break-glass sign-in log evidence.
- `Get-PrivilegedRoleAudit.ps1` (read-only audit script): not run yet, so not included.
- Make Abhi Admin eligible only, and remove his remaining named exclusions from five Conditional Access policies (CA001, CA002, CA004, CA102, CA201).

## Proposed for production (not tested)
- Break-glass accounts protected with FIDO2 keys stored offline, with sign-in alerts. The lab uses Microsoft Authenticator.
- PIM activation for Global Administrator through an authentication context that requires phishing-resistant MFA (policy CA150 exists in Report-only, but the lab role setting uses Azure MFA because the test admins only have Authenticator).
- Log Analytics alert on any break-glass sign-in.
- Recurring (quarterly) access reviews of privileged roles.
- Turn Conditional Access policies from Report-only to On after checking their impact.

## Needs licensing
Entra ID P2 for PIM. Entra ID Governance (from the Entra Suite trial in this lab) for access reviews. Conditional Access needs Entra ID P1 or higher.

## Evidence
See the `evidence/` folder. Screenshots are cropped to the portal page. Lab tenant account names can still appear in them. `stage5-audit.png` is the PIM resource audit log for the activation tests.

## How to run
Nothing to run yet. All steps so far were done in the Entra admin center.

## Script standards
Scripts for this project will support `-WhatIf` where they change anything, check the Graph scopes before running, and never print or store secrets.
