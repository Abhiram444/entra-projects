# P4: Partner and Guest Access Lifecycle (Microsoft Entra)

Bring **external partners** into a tenant as guests, give each guest an **internal sponsor**, require **MFA**, **review** who still needs access, and **remove** guests when they leave.

> **Status: complete for the tested scope (21 Dec 2026).** Done in the Entra admin portal. **No scripts are part of the tested work.** Everything below is marked **tested** (I did it and have a screenshot) or **proposed for production** (not tested). The request, approval and expiry flow could **not** be tested here; section 6 explains why.

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and ID Governance trial).

---

## 1. The problem

Partners and contractors get invited, and nobody removes them. Years later the tenant has guests whose project ended, whose sponsor left, and who still sit in groups.

| Risk | What this project does about it |
|---|---|
| Guest with nobody accountable | Every guest gets an internal **sponsor** |
| Guest gets in with a weak sign-in | **Conditional Access** policy for guests that requires MFA (Report-only) |
| Access that is never taken away | **Access review** of guests in the partner group; no answer means removal |
| Guest who has left but still has an account | Test of **disable**, then **delete** (30-day recovery), with audit log entries |
| Access handed out by hand, with no record | **Access package** with approval by the guest's sponsor, justification and a 30-day expiry (built, not fully tested) |

## 2. Key terms

| Term | Meaning |
|---|---|
| **Guest user** | An external person invited into your tenant (B2B). They sign in with their own email, not a tenant password |
| **Sponsor** | The internal person accountable for a guest. Set on the guest's Properties |
| **Access package** | A bundle of access (here, one group) that a person can request, with rules for approval and expiry |
| **Catalog** | A container for resources and access packages. It must be enabled for external users to offer anything to guests |
| **Access review** | A scheduled check where a reviewer approves or denies each person's access |
| **Report-only** | A Conditional Access mode that records what the policy would have done, without enforcing it |
| **One-time passcode** | A code emailed to the guest so they can sign in without a Microsoft account |

## 3. Architecture

### 3.1 Guest lifecycle

```mermaid
flowchart LR
  I["Invite guests<br/>Guest tester, P4 Partner one<br/>sponsor set on each"] --> G["Guest tester signs in<br/>one-time passcode"]
  G --> M["Conditional Access<br/>P4-Guests-Require-MFA<br/>Report-only"]
  I --> P["Catalog P4-Partners<br/>Access package P4 Partner Access"]
  P -.-> R["Request, sponsor approval,<br/>30-day expiry"]
  R -.-> GR["Group P4-Partner-Access"]
  GR --> AR["Access review<br/>P4-Guest-Review"]
  AR --> D["Guest tester disabled<br/>P4 Partner one deleted<br/>30-day recovery"]

  classDef tested fill:#e6f4ea,stroke:#107c10,color:#1b1b1b;
  classDef untested fill:#f3f6fb,stroke:#8a8886,stroke-dasharray:4 3,color:#3b4a5c;
  class I,G,M,P,GR,AR,D tested;
  class R untested;
```

Solid green boxes were tested. The dashed box (request, approval, expiry) was built but **not tested**.

### 3.2 Architecture: who comes in, what they get, who is accountable, what watches it

Every guest answers four questions: **who is coming in, what do they get, who is accountable for them, and what checks it over time.**

```mermaid
flowchart LR
  subgraph IN["1 - Who comes in"]
    direction TB
    GU["Guest tester<br/>P4 Partner one<br/>B2B guests, one-time passcode"]
    CO["Connected organization<br/>per partner"]
  end

  subgraph GET["2 - What they get"]
    direction TB
    CAT["Catalog P4-Partners<br/>enabled for external users"]
    PKG["Access package<br/>P4 Partner Access<br/>30-day expiry"]
    GRP["Group P4-Partner-Access<br/>role Member"]
    CAT --> PKG --> GRP
  end

  subgraph WHO["3 - Who is accountable"]
    direction TB
    SP["Sponsor set on<br/>each guest"]
    AP["Approver: external sponsor<br/>fallback: Abhi Admin"]
    RV["Reviewer of<br/>P4-Guest-Review"]
  end

  subgraph CTL["4 - What watches it"]
    direction TB
    MFA["P4-Guests-Require-MFA<br/>Report-only"]
    REV["P4-Guest-Review<br/>no answer means remove"]
    OFF["Guest tester: disabled<br/>P4 Partner one: deleted<br/>30-day recovery"]
  end

  IN --> GET
  WHO -.-> GET
  GET --> CTL
  WHO --> CTL

  classDef tested fill:#e6f4ea,stroke:#107c10,color:#1b1b1b;
  classDef untested fill:#f3f6fb,stroke:#8a8886,stroke-dasharray:4 3,color:#3b4a5c;
  class GU,CAT,PKG,GRP,SP,RV,MFA,REV,OFF tested;
  class CO,AP untested;
```
Green boxes were tested. Dashed boxes (connected organization, approval) were **not tested**: the approval step needs the guest to request the package, which was blocked (section 6), and connected organizations are proposed in section 7.

## 4. What I tested

### 4.1 Guests and sponsors

| Step | Result |
|---|---|
| Invited two guests (one new, one that already existed in the tenant) | Both are guests with a sponsor set on each |
| Guest redeemed the invite with a one-time passcode | Worked; the guest reached My Apps ("no apps to show", expected before access is granted) |
| Tried to invite a second new guest with an email that already existed | **Refused.** Entra will not create a second guest for an existing address. The audit log shows the failed Update user |
| Invitation email to the first guest | **Did not arrive** in the inbox. Redemption worked through the passcode. **Root cause not found** |

### 4.2 Catalog, access package and policy

- Catalog `P4-Partners`, enabled for external users, with security group `P4-Partner-Access` as the resource (role Member).
- Access package `P4 Partner Access`. Policy: users not yet in the directory can request; **justification required**; **approval by the guest's sponsor** with a fallback approver; **30-day expiry**; no choice of timeline; no extension; access review turned on.

| Catalog | Package settings | Package overview |
|---|---|---|
| ![Catalog overview](evidence/p4-02-catalog-overview-external-enabled.png) | ![Review and create](evidence/p4-06-access-package-review-create.png) | ![Package overview](evidence/p4-07-access-package-overview.png) |

### 4.3 Guest MFA (Report-only)

Policy `P4-Guests-Require-MFA`: targets **B2B collaboration guest users**, all resources, grant control **Require multifactor authentication**, state **Report-only**.

After a fresh guest sign-in, the **Report-only** tab showed the policy with a result that starts "User action required" (the column is cut off in the screenshot): the guest would have been asked for MFA. In the same sign-in, the existing policy **CA301 (Guests require MFA)** showed the same cut-off result, and **CA201 (require compliant device)** showed **Failure**, most likely because a guest's own device is not managed by this tenant.

| Policy | Result |
|---|---|
| ![Policy](evidence/p4-14-guest-mfa-policy.png) | ![Report-only](evidence/p4-15-guest-mfa-report-only-result.png) |

I also **viewed** (did not change) the inbound cross-tenant defaults: B2B collaboration allowed, B2B direct connect blocked, trust settings disabled. ![Cross-tenant defaults](evidence/p4-16-cross-tenant-inbound-defaults.png)

### 4.4 Access review

Review `P4-Guest-Review` on the group `P4-Partner-Access`: scope **guest users only**, one reviewer, one-time over 3 days, **auto-apply off**, no response means **remove access**, denied guests lose membership.

- The first review I created ran while the group was **empty**, so it had nothing to review. A one-time review takes a **snapshot of the members when it starts**. I added the guests, deleted the review and created it again.
- The reviewer **approved** the guest. The review then showed **Complete** (1 approved, 0 denied, 0 not reviewed) because its only reviewer had decided.
- Entra's decision helper **recommended Deny**. The helper in this review was set to flag 30 days with no sign-in. I approved against that recommendation.

| Overview | Results | Audit log |
|---|---|---|
| ![Overview](evidence/p4-18-access-review-overview.png) | ![Results](evidence/p4-19-access-review-results.png) | ![Audit log](evidence/p4-20-access-review-audit-log.png) |

### 4.5 Disable and delete

1. Set **Account enabled: No** on a guest. The next sign-in stopped at the passcode step with "Your account has been locked". The failed sign-ins appear in the sign-in log.
2. Deleted a different guest. It went to **Deleted users** with a permanent deletion date **30 days later**, so it can still be restored until then.
3. The audit log shows **Disable account**, **Update user** and **Delete user**.

| Blocked sign-in | Sign-in log | Deleted users |
|---|---|---|
| ![Blocked](evidence/p4-23-guest-disabled-signin-blocked.png) | ![Sign-in log](evidence/p4-22-guest-signin-failures.png) | ![Deleted](evidence/p4-24-deleted-guest-retention.png) |

Full audit trail of the day: ![Audit log](evidence/p4-25-audit-log-guest-lifecycle.png)

## 5. Findings and lessons

| Finding | Lesson |
|---|---|
| Entra refuses to create a guest for an email that already exists | Search the directory before inviting; reuse the existing guest |
| A one-time access review uses the member list **at the moment it starts** | Put members in the group first, or use a recurring review |
| The Conditional Access result list column says "Not applied" for Report-only | Open the sign-in, then **Conditional Access > Report-only** to see the real result |
| A tenant can already have an overlapping guest MFA policy (CA301 here) | Check existing policies before adding a new one; keep one guest MFA policy |
| A guest who signs in at the generic Microsoft page gets "can't find an account" | Guests must sign in through a **tenant-specific link** |
| Decision helper recommended Deny and the reviewer approved | Reviewers should read the recommendation and give a reason when they disagree |

## 6. What could not be tested, and why

| Not tested | Why |
|---|---|
| A guest **requesting** the package, **approval** by the sponsor, **assignment**, and **expiry** | The guest saw "No access packages available". The package's initial policy stayed **disabled**, and creating a second policy for existing guests **failed with an internal error**. The portal states that Entra ID Governance features for guests need a **linked Azure subscription**. This tenant has **no Azure subscription**, so I could not link one. **I did not prove that this caused the failure.** |
| **Deny** in an access review and **automatic removal** of the denied guest | The review had one guest and I approved it |
| Auto-apply of review results | Auto-apply was off in the review that ran |
| The invitation email | It did not arrive; cause not found |

| Policy list | Failure message | No subscription |
|---|---|---|
| ![Policies](evidence/p4-08-policy-initial-disabled.png) | ![Failure](evidence/p4-09-policy-creation-failed-notification.png) | ![Subscriptions](evidence/p4-12-subscriptions-list-empty.png) |

## 7. Proposed for production (not tested)

- **Link an Azure subscription** to use governance features for guests, then test the full flow: request, sponsor approval, assignment, 30-day expiry.
- Add a **connected organization** for each known partner and **trust that partner's MFA** in an organization-specific inbound setting, so their users are not prompted twice.
- Move the guest MFA policy from **Report-only** to **On**, after checking the Report-only results for a few weeks. Keep a single guest policy.
- **Recurring** access reviews (quarterly) with **auto-apply on**, and a test of **Deny** and the automatic removal.
- Make the sponsor part of every invitation, and decide what happens when a sponsor leaves.
- Run a guest-bulk invite from a script with a dry-run mode (not part of this tested work).

## 8. Needs licensing

| Needs | Used for |
|---|---|
| Entra ID P1 or P2 | Conditional Access, access reviews |
| Entra ID Governance | Entitlement management (catalog, access package, approval, expiry) |
| Linked Azure subscription | Governance features for **guests**, billed per guest. The portal states this requirement; **not available in this tenant** |

Works without a subscription (tested here): guest invitation, sponsors, Conditional Access in Report-only, an access review of guests, disable and delete.

## 9. Evidence

All screenshots are in `evidence/` with emails, IDs and the admin account blurred.

## 10. How to run

This project was done in the portal. The folder `scripts/` holds `New-LabGuestBatch.ps1`, a bulk guest invite script that is **still being written and is not part of the tested work**.
