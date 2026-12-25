# P2: Privileged Access Governance

### Admins hold powerful roles only when they need them, emergency accounts stay reachable, and stale admins are removed

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-PIM%20and%20Access%20Reviews-0078D4) ![Status](https://img.shields.io/badge/status-complete%20(one%20exception)-107C10) ![Date](https://img.shields.io/badge/built-11--14%20Dec%202026-5C6B7A)

---

## The project in 60 seconds

**What is this?** A typical tenant has admins who hold Global Administrator all day, old accounts nobody removed, and no safe way in if Conditional Access locks everyone out. This project fixes those three things with Microsoft Entra.

**An easy way to see it:**

| Standing admin access | This project |
|---|---|
| A master key in the admin's pocket all year | A key from reception for a few hours, after MFA and a reason |
| Nobody checks who still holds it | A reviewer decides, and denied holders are removed |
| If the front door locks, nobody gets in | Two emergency accounts always have a way in |

### At a glance

| | |
|---|---|
| **Problem** | Standing admin access, stale role holders, and a lockout risk |
| **Solution** | PIM eligible roles with MFA, justification and approval, two break-glass accounts outside Conditional Access, and access reviews of privileged roles |
| **Built with** | Microsoft Entra PIM, Conditional Access (Report-only), access reviews, a read-only PowerShell audit script |
| **Evidence** | 30 screenshots and an audit CSV in `evidence/` |

### What was proven

| | Result |
|---|---|
| ✅ | Roles are activated for a limited time. User Administrator needs no approval, Global Administrator needs the approver, and both ended after 2 hours |
| ✅ | Two break-glass accounts are excluded from all 10 Conditional Access policies, and a break-glass sign-in worked |
| ✅ | An access review removed a stale admin (`pim test`) from Global Administrator on 14 Dec |
| ✅ | A read-only script lists permanent assignments and flags them |
| ⚠️ | Abhi Admin stays a permanent Global Administrator by choice, so there is still one standing admin besides the break-glass accounts |
| ⚠️ | All policies are Report-only, so the break-glass exclusion was not tested against a policy that blocks |
| ⚠️ | CA150 (phishing-resistant MFA on activation) is not linked to Global Administrator activation |

### The big picture

![P2 architecture](architecture.png)

---

Replace standing admin access with **time-bound, approved role activation**, keep two **break-glass accounts** outside Conditional Access, and **review privileged role holders** so stale access gets removed.

> **Status: complete, with one deliberate exception.** All eight stages are done and evidenced. Abhi Admin (the tenant owner) is kept as a permanent Global Administrator by choice, so the tenant does not yet have zero standing admin access. See section 7. Everything in this README is marked as either **tested** or **proposed for production**.

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and ID Governance trial). Built and tested 11 to 14 Dec 2026.

---

## 1. The problem

A typical tenant has admins who hold Global Administrator all day, old test accounts nobody removed, and no safe way in if Conditional Access locks everyone out.

| Risk | What this project does about it |
|---|---|
| Standing admin access | Roles are **eligible**; admins activate them for a limited time (PIM) |
| Weak activation | MFA and a written justification on every activation; Global Administrator also needs approval |
| Lockout | Two cloud-only **break-glass** Global Administrators excluded from Conditional Access |
| Stale role holders | **Access reviews** for each privileged role, reviewer decides, results apply automatically |
| No proof | Audit log, a read-only audit script and screenshots for each step (`evidence/`) |

## 2. What was built, with names

### 2.1 Identities

| Account | Type | Role in the project |
|---|---|---|
| Abhi Admin | Owner (permanent Global Administrator, kept by choice, see section 7) | Builds and manages everything; creates the assignments, role settings and reviews |
| PA Admin 1 | Test admin | Eligible **User Administrator** (11 Dec 2026 to 11 Feb 2027) |
| PA Admin 2 | Test admin | Eligible **Global Administrator** (11 Dec 2026 to 11 Feb 2027) |
| PA Approver | Approver | Approves Global Administrator activation requests |
| PA Reviewer | Reviewer | Decides in the access reviews |
| BreakGlass 01, BreakGlass 02 | Emergency accounts | Permanent Global Administrator, cloud-only |
| pim test | Stale test account | Was a permanent eligible Global Administrator; **removed by the access review on 14 Dec 2026** |

### 2.2 Group

| Group | Members | Purpose |
|---|---|---|
| `CA-BreakGlass` | BreakGlass 01, BreakGlass 02 | One place to exclude emergency accounts from every Conditional Access policy |

### 2.3 Conditional Access policies (all 10 in Report-only mode)

Every policy excludes the group `CA-BreakGlass`. CA001, CA002, CA004, CA102 and CA201 also exclude Abhi Admin by name, which stays in place while Abhi Admin remains a permanent Global Administrator (section 7). Screenshots: [`evidence/ca-exclusions/`](evidence/ca-exclusions/).

| Policy | What it does |
|---|---|
| CA001 Block legacy authentication | Blocks old protocols that cannot do MFA |
| CA002 Require MFA, all users, all apps | MFA for every sign-in |
| CA004 Block sign-in from high-risk countries | Location block |
| CA101 Admins require phishing-resistant MFA | Stronger sign-in for admin roles |
| CA102 Admins blocked from unmanaged platforms | Admins only from managed devices and platforms |
| CA150 Privileged role activation requires phishing-resistant MFA | Authentication context for PIM activation |
| CA201 Require compliant device for sensitive apps | Device compliance |
| CA301 Guests require MFA | Guest protection |
| CA501 Admin session limits | Sign-in frequency, no persistent browser |
| CA502 App-enforced restrictions (Office 365) | Limits in browser sessions |

### 2.4 PIM role settings

Global Administrator and User Administrator, as in section 3.

### 2.5 Access reviews

| Review | Role | Reviewer | Settings |
|---|---|---|---|
| P2 review - User Administrator | User Administrator | PA Reviewer | Auto apply on, reason required, no response = no change |
| P2 review - Global Administrator | Global Administrator | PA Reviewer | Same |

The reviewer is set in the review form (PIM, Microsoft Entra roles, Access reviews, New, Reviewers: selected user PA Reviewer). One review per role, because PIM allowed one role per review.

## 2A. How everything is connected

[Open the architecture diagram](architecture.png)

Left to right: sign-in protection, just-in-time admin access with the audit log, then the access review and the audit script. Numbers 1 to 7 match the results strip under the diagram. Red is the one known gap, section 7.

**Reading it in order**
1. **Conditional Access** checks every sign-in. `CA-BreakGlass` (BreakGlass 01 and 02) is excluded from all 10 policies, so the emergency accounts can always get in.
2. **Abhi Admin** gives PA Admin 1 and PA Admin 2 eligible roles in PIM. The test admins have no standing admin power.
3. When PA Admin 1 needs User Administrator, they activate it with MFA and a reason. It switches off after the time limit.
4. When PA Admin 2 needs Global Administrator, the same happens, but **PA Approver** must approve first.
5. Every request, approval and completion is written to the **PIM audit log**. This is the proof in `evidence/stage5-audit.png`.
6. **PA Reviewer** reviews who holds each role (PIM, Review access). A denied holder (`pim test`) is removed automatically when the review is stopped, because auto apply is on.

**Where the pieces touch each other**
- `CA-BreakGlass` links the break-glass accounts to every Conditional Access policy.
- PIM role settings link roles to MFA, approval and time limits.
- The access reviews read the same PIM assignments that Abhi Admin created.
- The audit log links to all of them, because each action leaves an entry.
- `Get-PrivilegedRoleAudit.ps1` reads the same assignments and flags anything permanent.

**Known gaps in the connection (honest)**
- CA150 is meant to be linked to Global Administrator activation through an authentication context. The tenant uses Azure MFA instead, so CA150 is not linked yet.
- Conditional Access is Report-only, so the break-glass exclusion is in place but has not been tested against a policy that actually blocks.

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
| 6 | Access reviews of privileged roles | Done | [UA review](evidence/stage6-review-ua.png), [GA review](evidence/stage6-review-ga.png), [results](evidence/stage6-review-ga-results.png), [eligible after](evidence/stage6-eligible-after.png), [audit log](evidence/stage6-audit-removal.png) |
| 7 | Monitoring: PIM alerts | Done (no alerts) | [`stage7-alerts.png`](evidence/stage7-alerts.png) |
| 8 | Read-only audit script | Done | [`Get-PrivilegedRoleAudit.ps1`](scripts/Get-PrivilegedRoleAudit.ps1), [`role-audit-after-review.csv`](evidence/role-audit-after-review.csv) |
| 8 | Abhi Admin to eligible only | **Not done, by choice** | section 7 |

## 5. What was tested and what happened

**Starting position.** Abhi Admin held Global Administrator permanently. A stale account, `pim test`, was a permanent eligible Global Administrator. Details in [`stage1-audit.md`](evidence/stage1-audit.md).

**Break-glass.** Two cloud-only Global Administrators, kept in the group `CA-BreakGlass`, which is excluded from all 10 Conditional Access policies. A break-glass sign-in succeeded and the Report only tab shows all 10 policies as not applied.

**Activation flow.**

| Test | Result |
|---|---|
| PA Admin 1 activates User Administrator | Active in 12 seconds, no approval, ended 2 hours after activation (the role allows up to 4) |
| PA Admin 2 requests Global Administrator | Sent to approval, PA Approver approved, active 11 seconds later, ended 2 hours after activation (the role allows up to 2) |
| Deactivation | Both roles deactivated, Active tab empty afterwards |
| Audit trail | Every request, approval and completion is in the PIM resource audit log |

**Access reviews (14 Dec 2026).** Both reviews started after Microsoft's processing delay (they stayed "Not started" for many hours after the chosen start date). PA Reviewer did the review under PIM, Review access.

| Review | What happened | Result |
|---|---|---|
| Global Administrator | PA Reviewer **denied `pim test`**; the review was then stopped by the owner | Apply result: "Successfully removed from membership". `pim test` is gone from Global Administrator eligible assignments ([screenshot](evidence/stage6-eligible-after.png)) |
| Global Administrator | PA Admin 2, Abhi Admin, BreakGlass 01 and 02 had no decision | No change, as configured. The recommendation for the two break-glass accounts was Deny (no recent sign-in), so "no response = no change" is what protected them |
| User Administrator | Stopped with no decisions | No change; PA Admin 1 stays eligible |

**Read-only audit script.** `Get-PrivilegedRoleAudit.ps1` lists every active and eligible assignment, flags permanent eligible and permanent active assignments that are not break-glass accounts, and changes nothing. Run on 14 Dec 2026 after the review, it showed:

| Item | Result |
|---|---|
| `pim test` | Gone |
| PA Admin 1, PA Admin 2 | Eligible with end dates, no flag |
| BreakGlass 01, 02 | Permanent active Global Administrator, not flagged (by design) |
| Abhi Admin | Flagged: permanent active Global Administrator |
| Directory Readers | Flagged: permanent active, held by a Microsoft service principal and not a person; expected |

## 6. Findings worth knowing

1. **Microsoft's mandatory MFA applies to break-glass accounts too.** A Conditional Access exclusion does not bypass it. The first break-glass sign-in was interrupted to register an authentication method, and the second attempt succeeded. In production the break-glass accounts should use FIDO2 keys, not an authenticator app.
2. **Authentication context needs the right method.** Requiring phishing-resistant MFA on activation (policy CA150) needs methods the test admins do not have (they only use Microsoft Authenticator; the block was not tested), so the role settings use Azure MFA.
3. **Permanent active must be allowed on Global Administrator** or the break-glass assignments cannot be created.
4. **Report-only hides the effect.** With every policy in Report-only mode, the Conditional Access tab shows "Not applicable". The Report only tab is where the per-policy result is visible.
5. **Failed removal rows in the audit log are expected PIM behaviour.** Microsoft documents that a role cannot be deactivated within five minutes of activation. The two failed "Process role removal request" attempts on 13 Dec were made about 3.5 and 4.5 minutes after activation. The later deactivations, about 9 and 6 minutes after activation, succeeded. A similar failed "Process role removal request" row sits next to the successful removal of `pim test` on 14 Dec; the removal itself completed.
6. **With auto apply on, the Apply button stays disabled.** The result applies by itself after the review is stopped or ends.
7. **Privileged role reviews are done in PIM, not in My Access.** The reviewer finds them under Privileged Identity Management, Review access.
8. **The recommendation can be wrong for break-glass accounts.** They are recommended for denial because they never sign in. Setting "If reviewers don't respond" to "No change" and approving them explicitly are both needed in production.
9. **A stopped review cannot be restarted.** Decide every item before stopping, or let the review run to its end date.

## 7. Not done, and why

- **Abhi Admin is still a permanent active Global Administrator.** This was a deliberate choice for the test tenant, because Abhi Admin is the account used to manage the tenant. It means the tenant still has one standing Global Administrator besides the two break-glass accounts, and the audit script flags it. Abhi Admin's named exclusions on CA001, CA002, CA004, CA102 and CA201 stay for the same reason.
- Only `pim test` was decided in the Global Administrator review; the other items were left undecided and the User Administrator review was stopped with no decisions.
- No break-glass sign-in alert was built (see section 8).

## 8. Proposed for production (not tested)

- **Abhi Admin and every human admin eligible only**, with the break-glass accounts as the only permanent Global Administrators.
- Break-glass accounts with **FIDO2 keys stored offline**, and an alert on every break-glass sign-in (for example a Log Analytics alert).
- Global Administrator activation through an **authentication context** requiring phishing-resistant MFA.
- Quarterly access reviews of all privileged roles, with every item decided and break-glass accounts approved explicitly.
- Move Conditional Access policies from Report-only to On after checking their impact.

## 9. Licensing

| Feature | Needs |
|---|---|
| PIM (eligible roles, approval, activation) | Entra ID P2 or Entra ID Governance |
| Access reviews of Entra roles in PIM | Entra ID P2 or Entra ID Governance |
| Reviews of PIM for Groups, inactive-user scope, multi-resource and catalog reviews | Entra ID Governance (or Entra Suite) |
| Conditional Access | Entra ID P1 or higher |

Users who are assigned to a review, perform reviews, or approve PIM requests also need one of these licences. In this tenant the four PA test users were licensed from the Entra Suite trial.

## 10. Evidence and repo layout

```
p2-privileged-access-governance/
  README.md
  evidence/
    stage1-audit.md, stage1-*.png
    stage2-*.png, stage3-*.png, stage4-*.png, stage5-*.png
    stage6-*.png          (reviews, results, removal, audit log)
    stage7-alerts.png
    role-audit-after-review.csv
    ca-exclusions/        (CA001 to CA502: exclusion of CA-BreakGlass)
  scripts/
    Get-PrivilegedRoleAudit.ps1   (read-only)
```

Screenshots are cropped to the portal page. Tenant account names can still appear in them.
