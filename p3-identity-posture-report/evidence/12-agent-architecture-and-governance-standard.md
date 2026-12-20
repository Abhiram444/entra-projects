# 12 - Agent architecture and governance standard

One page. This is what I would put in front of a team that wants to create AI agents.

## Architecture

- A **blueprint** is the parent. **Agent identities** are created from it. Credentials and permissions are set on the blueprint.
- Create **one blueprint per credential boundary**. Two agents that must not share access must not share a blueprint.

## Rules

1. **Sponsor and owner at creation.** Both are required. They are different people.
2. **No break-glass or shared accounts** as owner or sponsor.
3. **Least privilege.** Grant only what the agent's stated purpose needs. Record the built-in permission on every blueprint.
4. **No secrets where avoidable.** Prefer federated credentials or certificates. Every credential has an owner and an expiry.
5. **One credential, one agent.** Never share.
6. **Review on a date.** The sponsor reviews the agent, its permissions and its sign-ins every quarter.
7. **Changes are logged.** Permission, credential and sponsor changes are alerted on.
8. **Sponsor transfer:** add the new one first, remove the old one second, on both tabs (note 10).
9. **Retirement:** disable, wait, remove access, delete, record (note 11).

## What I tested and what I only proposed

| Item | Status |
|---|---|
| Blueprint with separate owner and sponsor | Tested |
| No credentials on a new blueprint | Tested |
| Built-in permission seen and recorded | Tested |
| Sponsor transfer on both tabs | Tested |
| Agent identity created from the blueprint | Not tested |
| Conditional Access for agents | Option seen (All agent resources target). Not built, no agent to test on |
| Lifecycle Workflows for sponsor changes | No agent template exists (0 of 16). Not built |
| Alerts on agent changes | Proposed |
| Retirement runbook | Proposed |
