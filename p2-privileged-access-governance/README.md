# P2: Privileged Access Governance (Microsoft Entra)

Replace standing admin access with **time-bound, approved role activation**, keep two **break-glass accounts** outside Conditional Access, and **review privileged role holders** so stale access gets removed.

> **Status: in progress.** Stages 1 to 5 are tested and evidenced. Access reviews are created but had not started yet. Everything in this README is marked as either **tested in the lab** or **proposed for production**.

Environment: personal lab tenant `iam-lab` (Entra ID P2 and ID Governance trial). Work done on 11 to 13 Dec 2026.

---

## 1. The problem

A typical tenant has admins who hold Global Administrator all day, old test accounts nobody removed, and no safe way in if Conditional Access locks everyone out.

| Risk | What this project does about it |
|---|---|
| Standing admin access | Roles are **eligible**; admins activate them for a limited time (PIM) |
| Weak activation | MFA and a written justification on every activation; Global Administrator also needs approval |
| Lockout | Two cloud-only **break-glass** Global Administrators excluded from Conditional Access |
| Stale role holders | **Access reviews** for each privileged role, reviewer decides, results apply automatically |
| No proof | Audit log and screenshots for each step (`evidence/`) |

## 2. Design

```
Abhi Admin (owner)                    PA Approver
      |                                    |
      | assigns eligible                   | approves Global Administrator
      v                                    v
PA Admin 1 --activate--> User Administrator (4 h max, MFA, justification)
PA Admin 2 --activate--> Global Administrator (2 h max, MFA, justification, approval)

BreakGlass 01 / 02 (permanent Global Administrator, in group CA-BreakGlass)
      \-- excluded from all 10 Conditional Access policies

PA Reviewer --reviews--> User Administrator and Global Administrator holders
```

Test identities: PA Admin 1, PA Admin 2, PA Approver, PA Reviewer (cloud-only lab users).

## 3. Role settings (tested)

| Setting | Global Administrator | User Administrator |
|---|---|---|
| Maximum activation | 2 hours | 4 hours |
| On activation | Azure MFA + justification | Azure MFA + justification |
| Approval | Required (PA Approver) | Not required |
| Permanent eligible assignment | Not allowed (expires after 1 year) | Not allowed (expires after 1 year) |
| Permanent active assignment | Allowed (needed for break-glass) | Not allowed (expires after 3 months) |

Evidence: [`stage4-ga-settings.png`](evidence/stage4-ga-settings.png), [`stage4-ua-settings.png`](evidence/stage4-ua-settings.png)

## 4. Progress

| Stage | What | Status | Evidence |
|---|---|---|---|
| 1 | Audit privileged assignments before changes | Done | [`stage1-audit.md`](evidence/stage1-audit.md) |
| 2 | Break-glass accounts and Conditional Access exclusion | Done | [group](evidence/stage2-bg-group.png), [users](evidence/stage2-bg-users.png), [sign-in](evidence/stage2-bg-signin-ca-report-only.png), [10 policies](evidence/ca-exclusions/) |
| 3 | Eligible assignments for test admins | Done | [`stage3-eligible.png`](evidence/stage3-eligible.png) |
| 4 | PIM role settings | Done | see section 3 |
| 5 | Activation, approval and expiry test | Done | [audit log](evidence/stage5-audit.png) |
| 6 | Access reviews of privileged roles | Created, not started yet | [`status`](evidence/stage6-review-status-not-started.png) |
| 7 | Monitoring (PIM alerts, break-glass sign-ins) | To do | |
| 8 | Read-only audit script, final cleanup | To do | |

## 5. What was tested and what happened

**Starting position.** Abhi Admin held Global Administrator permanently. A stale account, `pim test`, was a permanent eligible Global Administrator. Details in [`stage1-audit.md`](evidence/stage1-audit.md).

**Break-glass.** Two cloud-only Global Administrators, kept in the group `CA-BreakGlass`, which is excluded from all 10 Conditional Access policies. A break-glass sign-in succeeded and the Report only tab shows all 10 policies as not applied.

**Activation flow.**

| Test | Result |
|---|---|
| PA Admin 1 activates User Administrator | Active in 12 seconds, no approval, ended 2 hours later |
| PA Admin 2 requests Global Administrator | Sent to approval, PA Approver approved, active a few seconds later, ended 2 hours later |
| Deactivation | Both roles deactivated, Active tab empty afterwards |
| Audit trail | Every request, approval and completion is in the PIM resource audit log |

## 6. Findings worth knowing

1. **Microsoft's mandatory MFA applies to break-glass accounts too.** A Conditional Access exclusion does not bypass it. The first break-glass sign-in was interrupted to register an authentication method, and the second attempt succeeded. In production the break-glass accounts should use FIDO2 keys, not an authenticator app.
2. **Authentication context needs the right method.** Requiring phishing-resistant MFA on activation (policy CA150) needs methods the test admins do not have (they only use Microsoft Authenticator; the block was not tested), so the lab role settings use Azure MFA.
3. **Permanent active must be allowed on Global Administrator** or the break-glass assignments cannot be created.
4. **Report-only hides the effect.** With every policy in Report-only mode, the Conditional Access tab shows "Not applicable". The Report only tab is where the per-policy result is visible.
5. **Failed removal rows in the audit log.** Two "Process role removal request" attempts failed within a few minutes of activation, and later deactivations worked. The likely cause is PIM's minimum time before a role can be deactivated. Not verified.

## 7. Not done yet

- Review decisions and Apply for both access reviews. Expected result: `pim test` removed from Global Administrator eligibility.
- PIM Alerts and break-glass sign-in log evidence.
- Read-only audit script (`Get-PrivilegedRoleAudit.ps1`).
- Make Abhi Admin eligible only, and remove his named exclusions from CA001, CA002, CA004, CA102 and CA201.

## 8. Proposed for production (not tested)

- Break-glass accounts with **FIDO2 keys stored offline**, and an alert on every break-glass sign-in.
- Global Administrator activation through an **authentication context** requiring phishing-resistant MFA.
- A Log Analytics alert for break-glass sign-ins.
- Quarterly access reviews of all privileged roles.
- Move Conditional Access policies from Report-only to On after checking their impact.

## 9. Licensing

| Feature | Needs |
|---|---|
| Privileged Identity Management | Entra ID P2 |
| Access reviews | Entra ID Governance (Entra Suite trial in this lab) |
| Conditional Access | Entra ID P1 or higher |

## 10. Evidence and repo layout

```
p2-privileged-access-governance/
  README.md
  evidence/
    stage1-audit.md, stage1-*.png
    stage2-*.png, stage3-*.png, stage4-*.png, stage5-*.png
    stage6-review-status-not-started.png
    ca-exclusions/        (CA001 to CA502: exclusion of CA-BreakGlass)
  scripts/                (audit script to be added)
```

Screenshots are cropped to the portal page. Lab tenant account names can still appear in them.
