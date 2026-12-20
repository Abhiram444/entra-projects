# 10 - Sponsor transfer runbook

Use when a sponsor leaves, changes role, or hands over the agent. **This procedure was run in the lab on 20 Dec 2026 and tested.**

## Steps

1. Pick the new sponsor. It must be a real person who can answer for the agent. Never a break-glass or shared account.
2. Open Entra ID, then Agents, then Agent blueprints, then the blueprint, then **Owners and sponsors**.
3. On the **Agent blueprint** tab: **Add** the new sponsor first.
4. On the same tab: **Remove** the old sponsor.
5. Click the **Agent blueprint principal** tab and repeat steps 3 and 4.
6. Check the audit log for the add and remove events. Save a screenshot.

## Why add first and remove second

At no point is the agent without a sponsor. The audit log shows the add at 1:38:09 PM and the remove at 1:38:21 PM, so the agent was never left unowned.

## The mistake I made, and what it taught me

I did steps 3 and 4 on the first tab only. The audit log for the blueprint showed one add and one remove, and the log for creation had shown extra events for the principal, so I checked the second tab. The old sponsor was still there. I fixed it, and the confirmation message named the removed person.

**The lesson:** a sponsor transfer has two places to change. If you only change one, the old sponsor stays accountable on the other.

## Checks after

- Both tabs show the same sponsor.
- The owner is unchanged and is a different person from the sponsor.
- The audit log shows an add before every remove.

## Not tested

I checked Lifecycle Workflows for an automatic version. It has 16 templates and none under Agents. The only sponsor-related one is *Unsponsored guest cleanup*, which covers guests, not agents. So there is no built-in way to hand over an agent's sponsor automatically, and I did not build a custom workflow. This stays a manual runbook.
