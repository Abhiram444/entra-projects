# P3: Non-human identity governance (apps, workloads and AI agents)

## Purpose
People get joiner, mover and leaver processes. Apps, pipelines and AI agents usually don't, and that is where forgotten secrets, broad permissions and ownerless identities pile up. This project reviews the non-human identities in the lab tenant, fixes what it finds, and sets up the same controls for workload identity and AI agent identity.

Everything here was done in the Entra admin portal. No scripts.

## Status
Built and documented on 20 Dec 2026. Three parts:

| Part | Scope | Result |
|---|---|---|
| 3A | Application identity | Reviewed 11 app registrations, fixed four findings, wrote the reports |
| 3B | Workload identity | Federated credential configured, sign-in logs reviewed |
| 3C | AI agent identity | Agent blueprint built, sponsor transfer tested, governance documents written |

## Tested in the lab (20 Dec 2026)

**3A, application identity**
- Reviewed all 11 app registrations: credentials, permissions, owners, last sign-in, and whether an enterprise app exists.
- Main findings: one certificate expired in August with no sign-in since, one test app held a broad directory permission, eight of the eleven apps had no owner, one registration was an orphan with no enterprise app, and one app has seven broad read permissions.
- Fixed: added owners to nine apps, rotated an expiring secret (new secret added, switched, old one deleted), removed a broad permission from a test app, and removed two permissions that had never been granted.
- **Finding from the fixes:** removing a permission from an app registration does **not** remove consent that was already granted. It kept showing as granted until I revoked it separately on the enterprise app.
- Not changed, on purpose: the expired certificate and the seven permissions on the automation app. These are in the risk report as recommendations.

**3B, workload identity**
- Created an app with no permissions and added a federated credential for GitHub Actions, tied to one repository and the `main` branch by their numeric IDs.
- Added a second credential for a wrong branch to see what happens. The portal accepted it with no error, so a wrong subject only fails later at token exchange. Deleted afterwards.
- Reviewed one month of service principal sign-ins. Three apps signed in. Two failures (6 Dec and 17 Dec) were both error 7000215, an invalid client secret, caused by a wrong secret value and not by an attack.

**3C, AI agent identity**
- Created an agent blueprint with a separate owner and sponsor. It has no credentials. It holds one built-in permission, `AgentIdentity.CreateAsManager`, which I had not expected.
- Transferred the sponsor, adding the new one before removing the old one. The transfer has **two tabs** (blueprint and blueprint principal) and both need changing.
- Looked at Conditional Access and Lifecycle Workflows for agents. Neither was built (see Needs licensing).

## Proposed for production (not tested)
- A real GitHub Actions run to prove the federated credential accepts `main` and refuses other branches.
- Alerts on repeated failed sign-ins, long-silent apps that suddenly sign in, and new locations, using Log Analytics or Sentinel.
- Creating an agent identity from the blueprint and checking its sign-in logs.
- Conditional Access for agent identities, and an automatic sponsor hand-over.
- Moving the remaining secret-based apps to certificates or federated credentials.
- The retirement runbook for agents (written, never run).

## Needs licensing
- **Conditional Access for agents:** the policy form offers an **All agent resources** target. I did not build a policy, because with no agent identity there is nothing for it to evaluate.
- **Lifecycle Workflows:** 16 templates, none under Agents. The only sponsor-related one is for guests. An agent sponsor workflow would need to be built from scratch, and I did not.
- **Log Analytics, Sentinel and a managed identity** need an Azure subscription. The lab subscription is deleted on 3 Jan 2027, so the managed identity is a decision note only.

## Documents
All in [`evidence/`](evidence), together with the screenshots.

| # | Document | Part |
|---|---|---|
| 01 | [Application inventory](evidence/01-application-inventory.md) | 3A |
| 02 | [Credential expiry register](evidence/02-credential-expiry-register.md) | 3A |
| 03 | [Risk assessment](evidence/03-risk-assessment.md) | 3A |
| 04 | [Compromise report (draft)](evidence/04-compromise-report.md) | 3A |
| 05 | [Workload identity review](evidence/05-workload-identity-review.md) | 3B |
| 06 | [Managed identity decision note](evidence/06-managed-identity-decision-note.md) | 3B |
| 07 | [Agent governance record](evidence/07-agent-governance-record.md) | 3C |
| 08 | [Agent risk assessment](evidence/08-agent-risk-assessment.md) | 3C |
| 09 | [Agent scenarios](evidence/09-agent-scenarios.md) | 3C |
| 10 | [Sponsor transfer runbook](evidence/10-sponsor-transfer-runbook.md) | 3C |
| 11 | [Agent retirement runbook](evidence/11-agent-retirement-runbook.md) | 3C |
| 12 | [Architecture and governance standard](evidence/12-agent-architecture-and-governance-standard.md) | 3C |

## Evidence
Screenshots are in [`evidence/`](evidence). Browser tabs, signed-in accounts, email and username columns, object and tenant IDs, IP addresses, and credential value and ID columns were blurred before publishing.

The second owner on the nine apps (Anita Rao) and the agent sponsors are test users, standing in for real business owners.

## How to run
Nothing to run. This is a portal review. The `scripts/` and `tests/` folders are empty on purpose.

## Cleanup

On 20 Dec 2026 the test objects were deleted: P3-Expiring-Test, P3-Ownerless-Test, P3-WideAccess-Test, P3-Workload-Test and P3-Agent-Blueprint. Evidence: app-registrations-all-after-cleanup.png and agent-blueprints-empty-after-cleanup.png. Real apps were not touched.
