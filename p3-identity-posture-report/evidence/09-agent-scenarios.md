# 09 - Agent scenarios

Six things that go wrong with agent identities, written the way I would handle them at work. These are **written scenarios, not tests**. Only the sponsor transfer was actually done in the lab (note 10).

---

## 1. The sponsor leaves the company

**What happens:** the person accountable for the agent is gone. The agent keeps running with no one answering for it.
**How it is detected:** the leaver process (HR trigger) or a quarterly review lists agents whose sponsor is disabled or deleted.
**How it is contained:** name a new sponsor first, then remove the old one, on both the blueprint and the blueprint principal. If no one claims the agent within a set time, disable it and retire it (note 11).

## 2. The agent has too many permissions

**What happens:** someone adds a broad permission "to make it work". If the agent is tricked or hijacked, the damage reaches everything it can read or change.
**How it is detected:** the granted permissions page, an audit log entry for the permission change, and a periodic review against the agent's stated purpose.
**How it is contained:** remove the extra permission, then revoke consent. Removing a permission from the definition does not remove consent that was already granted (I saw this on an app registration in this lab). Then check sign-in logs for how the access was used.

## 3. The agent's credential leaks

**What happens:** a secret ends up in a repository, chat or log. Anyone who has it can sign in as the agent.
**How it is detected:** secret scanning on the repository, a sign-in from a new IP or location, or a spike of failures.
**How it is contained:** add a new credential, switch the agent over, delete the leaked one, and then review what the agent did since the leak. Prefer federated credentials, where there is no secret to leak.

## 4. The agent is no longer needed

**What happens:** the project ended but the agent still exists with access.
**How it is detected:** no sign-ins for a long time, or the sponsor says it is finished at review.
**How it is contained:** follow the retirement runbook: disable, wait, remove access, delete, and record it.

## 5. A sign-in from an unexpected place

**What happens:** an agent that always runs from the same service suddenly signs in from a new IP or country.
**How it is detected:** sign-in logs, plus an alert rule on new locations. Conditional Access for agents can block it, if the licence allows.
**How it is contained:** disable the agent, rotate its credential, and review the logs for what it accessed.

## 6. Two agents share one credential

**What happens:** one secret is copied to two agents to save time. If either is compromised, both are, and the logs cannot say which one acted.
**How it is detected:** credential and sign-in review shows two apps using the same credential.
**How it is contained:** give each agent its own credential, rotate the shared one, and set a standard of one credential boundary per blueprint.
