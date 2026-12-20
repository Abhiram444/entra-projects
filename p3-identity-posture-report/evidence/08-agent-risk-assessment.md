# 08 - Agent risk assessment

An AI agent is a non-human identity that acts on its own, often faster than a person and with less supervision. The risks are the same as for any service account, plus a few that come from the agent acting without anyone watching.

Status column: **Tested** means I saw it in the portal. **Proposed** means it is my analysis and I did not test it.

| # | Risk | Why it matters | Control | Status |
|---|---|---|---|---|
| 1 | Agent has no sponsor | Nobody is accountable, so nobody retires it | Sponsor required at creation. A sponsor cannot be left blank | Tested: the wizard asks for a sponsor |
| 2 | Owner and sponsor are the same person | No second pair of eyes | Keep them separate by policy | Tested: set up separately |
| 3 | Sponsor leaves the company | The agent is orphaned | Add the new sponsor first, then remove the old one. Do it on both tabs | Tested, with one mistake (see note 10) |
| 4 | Credentials created and forgotten | A leaked secret gives the agent's access to an attacker | Prefer federated credentials or certificates. Give every credential an expiry and an owner | Tested: none exist on the blueprint. Policy proposed |
| 5 | Too many permissions | An agent that is tricked or hijacked can do all it is allowed to | Least privilege. Review granted permissions on a schedule | Tested: only the built-in permission present |
| 6 | Built-in permission overlooked | `AgentIdentity.CreateAsManager` lets the blueprint create more agent identities | Record it. Alert if anything beyond it is added | Tested: seen and recorded |
| 7 | Agent signs in from an unexpected place | Possible stolen credential | Conditional Access for agents, and alerts on new locations | Seen, not built. The Conditional Access policy form offers **All agent resources** as a target (default mode Report-only). I have no agent identity to test it on |
| 8 | Agent no longer needed but still active | Unused access stays open | Retirement runbook and a review date | Proposed (note 11) |
| 9 | Two agents share one credential | If one is compromised, both are, and logs cannot tell them apart | One credential boundary per blueprint. Never share | Proposed |
| 10 | Changes to the agent go unnoticed | Silent permission or sponsor changes | Alert on audit log events for the blueprint | Tested: events are logged. Alerts proposed |

## Licensing and what I could not check

- **Conditional Access:** the policy form has an **All agent resources** option, so the control exists in the tenant. I did not save a policy. With no agent identity there is nothing for it to evaluate, so a policy would prove nothing.
- **Lifecycle Workflows:** the template page shows 16 templates and **0 under Agents**. The only sponsor-related one is *Unsponsored guest cleanup*, which is for guests. There is no ready-made template for agent sponsors, so an agent sponsor workflow would have to be built from scratch. I did not build one.
- I did not create an agent identity, so I have no sign-in logs for an agent.
