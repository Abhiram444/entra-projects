# 11 - Agent retirement runbook

**Status: proposed. I did not run this in the lab.** It is the process I would follow at work.

## When to retire

- The sponsor says the agent's job is over.
- The agent has not signed in for a long period.
- The sponsor has left and nobody takes over within the agreed time.

## Steps

1. **Confirm with the sponsor** in writing. Record who agreed and when.
2. **Disable first, delete later.** Disable the agent identity so it cannot sign in. Wait a set period (for example 30 days) to see whether anything breaks.
3. **Remove access.** Remove granted permissions and revoke consent. Removing a permission from the definition does not remove consent already granted.
4. **Remove credentials.** Delete every certificate, secret and federated credential on the blueprint.
5. **Delete the agent identity**, then the blueprint if nothing else uses it.
6. **Record it.** Save the audit log entries and note the date, the sponsor and the reason.

## What I would check before deleting

- Sign-in logs for the last period, to be sure nothing still depends on it.
- Which other systems use the agent's credential.

## Why not delete straight away

A deleted agent can be hard to restore. A disabled agent costs nothing and can be turned back on if something breaks.
