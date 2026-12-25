# P3: Non-human Identity Governance

### Every app, pipeline and AI agent gets an owner, a safe way to sign in and a review

![Microsoft Entra](https://img.shields.io/badge/Microsoft%20Entra-Workload%20and%20Agent%20Identity-0078D4) ![Status](https://img.shields.io/badge/status-complete%20(portal%20only)-107C10) ![Date](https://img.shields.io/badge/built-20%20Dec%202026-5C6B7A)

---

## The project in 60 seconds

**What is this?** People have joiner, mover and leaver processes. Apps, pipelines and AI agents usually do not. They get created, a secret ends up in a config file, and years later nobody knows who owns them. This project finds them, gives each an owner, and sets the same controls for workload and agent identities.

**An easy way to see it:**

| An app nobody owns | This project |
|---|---|
| No named owner | Two owners per app |
| A secret in a pipeline | A federated credential that trusts one repository and branch |
| An AI agent with nobody accountable | A blueprint with an owner and a different sponsor |

### At a glance

| | |
|---|---|
| **Problem** | Non-human identities have no owner, old secrets and permissions wider than needed |
| **Solution** | An app review with fixes, a federated credential, a service principal sign-in review, and an agent blueprint with owner and sponsor |
| **Built with** | Microsoft Entra admin portal only. No scripts |
| **Evidence** | 37 screenshots and reports in `evidence/` |

### What was proven

| | Result |
|---|---|
| ✅ | 8 of 11 apps had no owner. All now have one, and 9 have two |
| ✅ | A secret was rotated safely. A permission was removed and its consent revoked separately |
| ✅ | A federated credential was saved for one repository and branch `main`. A wrong branch also saved with no error |
| ✅ | One month of sign-ins reviewed: two failures, both 7000215 (wrong client secret value) |
| ✅ | An agent blueprint with a different owner and sponsor, and a sponsor transfer on both tabs |
| ⚠️ | A real GitHub Actions run was not tested |
| ⚠️ | No agent identity was created, so Conditional Access and workflows for agents were seen but not built |
| ⚠️ | `ConnectSync` and `iam-lab-automation` are real apps. Their findings are recommendations, not edits |

### The big picture

![P3 architecture](architecture.png)

---

Find the **apps, pipelines and AI agents** in a tenant, give each one an **owner**, remove the access it should not have, and set up the same controls for **workload identity** and **AI agent identity**.

> **Status: complete.** All three parts (3A, 3B, 3C) were done in the Entra admin portal on 20 Dec 2026. **No scripts.** Everything in this README is marked as either **tested** (I did it and have a screenshot) or **proposed for production** (not tested).

Environment: dedicated test tenant `iam-lab` (Entra ID P2 and ID Governance trial).

---

## 1. The problem

People have joiner, mover and leaver processes. Apps and agents usually don't. They get created, someone puts a secret in a config file, and years later nobody knows who owns them or what they can reach.

| Risk | What this project does about it |
|---|---|
| App with no owner | Every app gets **two owners**, so someone is always accountable |
| Secret or certificate that expires or sits forgotten | **Credential expiry register**; one secret rotated safely |
| Permission wider than the app needs | Reviewed all permissions; removed the broad ones from a test app |
| Secrets stored in pipelines | **Federated credential** for GitHub Actions: no secret to leak |
| Sign-in failures nobody looks at | Reviewed one month of service principal sign-ins and explained each failure |
| AI agent with no human accountable | Agent blueprint with a separate **owner** and **sponsor**, and a tested sponsor transfer |

## 2. Key terms

| Term | Meaning |
|---|---|
| **App registration** | The blueprint of an app. It holds the credentials and the permissions the app asks for |
| **Enterprise application** | The copy of that app inside the tenant (the service principal). It holds consent and sign-in logs |
| **Owner** | A person who can change the app |
| **Federated credential** | A trust rule: "accept a token from this GitHub repository and branch". No secret is stored |
| **Agent blueprint** | The parent object for AI agents. Credentials and permissions are set here, agent identities are created from it |
| **Sponsor (agents)** | The person accountable for the agent in business terms. Different from the owner, who makes the technical changes |

## 3. Architecture

[Open the architecture diagram](architecture.png)

Left to right: what the identity is, how it proves itself, who is accountable, and what watches it. The three rows are 3A applications, 3B workloads and 3C AI agents. Numbers 1 to 8 match the results strip under the diagram. The dashed boxes are not tested or only proposed. The table below lists the same layers with status.

| Layer | Apps | Workloads | AI agents | Status |
|---|---|---|---|---|
| What it is | App registration (blueprint) and enterprise app (copy in the tenant) | A pipeline that signs in as an app | Blueprint (parent), agent identities (created from it) | Tested; agent identity not created |
| How it proves itself | Secret or certificate, with an expiry | Federated credential, no secret | None on a new blueprint, one built-in permission | Tested |
| Who is accountable | 2 owners | 2 owners on the app | 1 owner and 1 sponsor, different people | Tested |
| What watches it | Permission review, expiry register | Sign-in log review | Audit log of changes | Reviewed; alerts proposed |

The rules I would hand to a team creating agents are in [12 Architecture and governance standard](evidence/12-agent-architecture-and-governance-standard.md).

---

## 4. 3A: Application identity

**What I did (tested).** Opened every app registration and recorded owner, credential, permissions, last sign-in and whether an enterprise app exists. Full table in [01 Application inventory](evidence/01-application-inventory.md).

### Findings and fixes

| Finding | Fix | Result |
|---|---|---|
| 8 of 11 apps had **no owner** | Added an owner to each, and a second owner on 9 apps | Done |
| `P3-Expiring-Test` secret ends 31 Dec 2026 | **Rotated:** new secret added, app switched, old secret deleted | Done |
| `P3-WideAccess-Test` held `Directory.Read.All` with admin consent | Removed the permission, then **revoked the consent** | Done |
| `sailpoint-lab-connector` is an **orphan** (no enterprise app) and asks for 2 permissions that can never be granted | Removed the 2 permissions | Done; registration kept |
| `ConnectSync` certificate **expired** in August, no sign-in since | Not changed | In the risk report |
| `iam-lab-automation` has **7 broad read permissions** | Not changed | In the risk report |

I left the last two alone on purpose. Both are real apps from earlier projects, so they are recommendations, not edits.

### Evidence

**Owners.** One app before and after:

| Before | After |
|---|---|
| ![iam-lab-automation before](evidence/owners-iam-lab-automation-before.png) | ![iam-lab-automation after](evidence/owners-iam-lab-automation-after.png) |

**Secret rotation.** The old and new secret exist together, then the old one is deleted:

| Before | Both exist | After |
|---|---|---|
| ![before rotation](evidence/credentials-p3-expiring-before-rotation.png) | ![both credentials](evidence/credentials-p3-expiring-both-credentials.png) | ![after rotation](evidence/credentials-p3-expiring-after-rotation.png) |

**Permission and consent.** Removing a permission from the registration did not remove the consent. It still showed as granted until I revoked it on the enterprise app:

| Before | Removed, still granted | After revoke |
|---|---|---|
| ![before](evidence/permissions-p3-wideaccess-before.png) | ![still granted](evidence/permissions-p3-wideaccess-removed-but-still-granted.png) | ![after revoke](evidence/permissions-p3-wideaccess-after-revoke.png) |

**After all fixes.** The Owned applications list shows 9 apps:

![Owned applications after fixes](evidence/app-registrations-owned-after-fixes.png)

Reports: [02 Credential expiry register](evidence/02-credential-expiry-register.md), [03 Risk assessment](evidence/03-risk-assessment.md), [04 Compromise report (draft)](evidence/04-compromise-report.md).

---

## 5. 3B: Workload identity

**Why.** A GitHub Actions pipeline that deploys to Azure normally needs a secret stored in GitHub. If the secret leaks, so does the access. A federated credential removes the secret: Entra trusts a token from one repository and one branch.

**What I did (tested).**
1. Created an app with no permissions.
2. Added a federated credential for GitHub Actions, tied to one repository and the `main` branch. The portal asks for the organization and repository by their **numeric IDs**, not only their names.
3. Added a second credential with a **wrong branch** to see what happens. The portal **saved it with no error**, so a wrong setting only fails later at token exchange. I deleted it.

| Saved credential (`main`) | Wrong branch saved with no error |
|---|---|
| ![saved federated credential](evidence/federated-credential-p3-github-main-saved.png) | ![wrong branch saved](evidence/federated-credential-two-saved-wrong-branch-no-error.png) |

### Sign-in review (tested, one month of service principal sign-ins)

![Service principal sign-ins, 1 month](evidence/signins-service-principal-1-month.png)

- Only **3 apps** signed in: `P1-OIDC-Test` (secret), `FrappeHR-Uploader` (secret) and `iam-lab-automation` (certificate).
- **Two failures, both error 7000215 (invalid client secret):** 6 Dec on `FrappeHR-Uploader` and 17 Dec on `P1-OIDC-Test`. A wrong secret value is the cause (a common mistake is pasting the secret ID instead of the value). On 6 Dec there were three retries and then a success about five minutes later; on 17 Dec a success was followed by one failure. Both look like developer mistakes, not attacks.
- **What I would alert on:** repeated failures from one app, an app that was silent for weeks and suddenly signs in, and a new location for a service principal.

**Not tested:** a real GitHub Actions run. The credential is configured, but I did not prove it accepts `main` and refuses other branches.

Reports: [05 Workload identity review](evidence/05-workload-identity-review.md), [06 Managed identity decision note](evidence/06-managed-identity-decision-note.md) (decision only, nothing built).

---

## 6. 3C: AI agent identity

**Why.** An AI agent acts on its own, so it needs an identity like any other. Without a named human behind it, nobody is accountable when it misbehaves, and nobody inherits it when its owner leaves.

**What I did (tested).**
1. Created an **agent blueprint** with owner Abhi Admin and sponsor Anil Verma, deliberately different people.
2. Checked credentials: **none**. Checked permissions: one **built-in** permission, `AgentIdentity.CreateAsManager`, which I had not expected.
3. **Transferred the sponsor** from Anil Verma to Divya Shetty: add the new one first, then remove the old one. Creating a blueprint makes **two objects** (the blueprint and the blueprint principal), each with its own sponsor tab, so the transfer has **two tabs** to change.

| Owner and sponsor | Credentials: none | Built-in permission |
|---|---|---|
| ![owner and sponsor](evidence/agent-blueprint-owner-and-sponsor.png) | ![no credentials](evidence/agent-blueprint-credentials-none.png) | ![granted permissions](evidence/agent-blueprint-granted-permissions.png) |

| Sponsor after transfer (blueprint) | Sponsor after transfer (principal) | Audit log of the transfer |
|---|---|---|
| ![blueprint sponsor](evidence/agent-blueprint-sponsor-after-transfer.png) | ![principal sponsor](evidence/agent-blueprint-principal-sponsor-after-transfer.png) | ![transfer audit log](evidence/agent-blueprint-sponsor-transfer-audit-log.png) |

### Seen but not built

- **Conditional Access:** the policy form offers an **All agent resources** target. I did not build a policy, because with no agent identity there is nothing to evaluate. ![CA option](evidence/conditional-access-agent-resources-option.png)
- **Lifecycle Workflows:** 16 templates, **none for agents**. The only sponsor-related one is for guests. ![templates](evidence/lifecycle-workflow-templates-agents-zero.png)

Reports: [07 Agent governance record](evidence/07-agent-governance-record.md), [08 Agent risk assessment](evidence/08-agent-risk-assessment.md), [09 Agent scenarios](evidence/09-agent-scenarios.md), [10 Sponsor transfer runbook](evidence/10-sponsor-transfer-runbook.md), [11 Agent retirement runbook](evidence/11-agent-retirement-runbook.md) (written, never run), [12 Architecture and governance standard](evidence/12-agent-architecture-and-governance-standard.md).

---

## 7. What I learned

1. **Removing a permission does not remove its consent.** The registration and the enterprise app are separate. Revoke consent on the enterprise app.
2. **A wrong federated credential saves without error.** It only fails when the pipeline tries to sign in, so test it with a real run.
3. **A new agent blueprint already holds a permission.** Check granted permissions right after creating one.
4. **Sponsor transfer is two tabs, not one.** Missing the principal tab leaves the old sponsor in place.
5. **An error like 7000215 is usually a developer mistake.** The pattern (retries, then success) tells you whether it is an attack.
6. **Deleting the registration is the clean delete.** It removes the enterprise app too. Deleting only the enterprise app leaves the registration behind.

## 8. Not done, and why

| Item | Why |
|---|---|
| Real GitHub Actions run | Configured only. Needs a workflow file and a repo run |
| Fix `ConnectSync` certificate and `iam-lab-automation` permissions | Real apps from earlier projects; left as recommendations |
| Conditional Access and Lifecycle Workflow for agents | No agent identity to test on, and no agent template exists |
| Managed identity | Needs an Azure subscription, which is deleted on 3 Jan 2027. Decision note only |

## 9. Proposed for production (not tested)

- Alerts on failed or unusual service principal sign-ins, using Log Analytics or Sentinel.
- Creating an agent identity from the blueprint and checking its sign-in logs.
- Conditional Access for agent identities, and an automatic sponsor hand-over when a sponsor leaves.
- Moving the remaining secret-based apps to certificates or federated credentials.
- Running the agent retirement runbook on a real agent.

## 10. Licensing

- **Conditional Access for agents** and **Lifecycle Workflows** are available here through the Entra Suite trial, which ends about 4 Jan 2027.
- **Log Analytics, Sentinel and managed identities** need an Azure subscription.

## 11. Cleanup

On 20 Dec 2026 the test objects were deleted: `P3-Expiring-Test`, `P3-Ownerless-Test`, `P3-WideAccess-Test`, `P3-Workload-Test` and `P3-Agent-Blueprint`. Real apps were not touched.

| App registrations: 8 real apps remain | Agent blueprints: 0 |
|---|---|
| ![app registrations after cleanup](evidence/app-registrations-all-after-cleanup.png) | ![agent blueprints after cleanup](evidence/agent-blueprints-empty-after-cleanup.png) |

## 12. Evidence and repo layout

```
p3-identity-posture-report/
├── README.md
├── evidence/    12 documents (01 to 12) and all screenshots
├── scripts/     empty on purpose, nothing to run
└── tests/       empty on purpose
```

Screenshots were blurred before publishing: browser tabs, signed-in accounts, email and username columns, object, tenant and application IDs, IP addresses, and credential value and ID columns. The second owner on the nine apps (Anita Rao) and the agent sponsors (Anil Verma, Divya Shetty) are **test users** standing in for real business owners.
