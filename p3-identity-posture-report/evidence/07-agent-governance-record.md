# 07 - Agent governance record: P3-Agent-Blueprint

**Date built:** 20 Dec 2026, in the lab tenant, through the portal.
**What it is:** an AI agent blueprint. A blueprint is the parent object. Agent identities (the actual running agents) are created from it. Credentials and permissions live on the blueprint.

## Record

| Field | Value | How I know |
|---|---|---|
| Name | P3-Agent-Blueprint | Portal |
| Owner (technical) | Abhi Admin | Owners and sponsors page |
| Sponsor (business accountability) | Divya Shetty (was Anil Verma until transfer) | Owners and sponsors page, both tabs |
| Credentials | None. Certificates 0, secrets 0, federated 0 | Credentials page |
| Permissions | One, built in: `AgentIdentity.CreateAsManager` (application, implicit) | Granted permissions page |
| Agent identities created from it | None | Not created. Not tested |
| Review date | Quarterly, set by the sponsor | Proposed |

## Owner and sponsor are different people on purpose

- The **owner** changes the technical settings.
- The **sponsor** is accountable to the business for why the agent exists, and decides when it is no longer needed.

I did not make one person both. If one person holds both roles, nobody else can challenge the agent.

## What the creation left in the audit log

Ten directory events within four seconds on 20 Dec at 1:34 PM: an application and its owner, service principal records, and owner and sponsor entries. Creating a blueprint creates more than one object, and both the blueprint and the blueprint principal carry their own owners and sponsors.

## One thing I got wrong before I looked

I expected a new blueprint to hold no permissions at all. It holds one by default, which lets it create and manage its own agent identities. It gives no access to data (mail, files, users). I record it here so nobody is surprised by it later.

## Not tested

- Creating an agent identity from the blueprint.
- Adding a credential to the blueprint.
- Conditional Access for agents and Lifecycle Workflows. Both were looked at in the portal and not built (see notes 08 and 10).
