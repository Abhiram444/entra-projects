# Runbook 2: A user is missing or stale in Entra after sync

**Use when:** an on-premises user or change does not show in Entra.
**Tested in:** P6, Entra Connect 2.6.92.0 on `iamlab-dc01`, password hash sync, one OU in scope.

## The rule this runbook is built on

A sync run that says **success** does not prove a value landed. Check the object in **both** places: the connector space (what Entra Connect holds) and the Entra user.

## Steps

1. **Is the user in scope?** Only the OU `P6-Sync-Test` is synced. This read-only command lists the OUs in scope (`p6-09`):
   `(Get-ADSyncConnector -Name "iamlab.local").Partitions.ConnectorPartitionScope.ContainerInclusionList`
   Do **not** open the Containers dialog unless you know the Entra Connect service account password. A wrong password adds failed-authentication entries for that account and can lock it. Cancel and use the command.
2. **Is the sync running?** Open **Synchronization Service Manager → Operations**. In P6 there were 84 runs, all `success`, every 30 minutes, on both connectors (`p6-04`). A gap in the times means the scheduler stopped.
3. **Is the object known to Entra Connect?** Connectors → the Entra connector → **Search Connector Space**. In P6 the Entra connector held 14 objects. Three users were connected (`p6-10`).
4. **Is anything waiting to export?** Search the same connector for **Pending Export**. P6 showed 0 (`p6-11`).
5. **Is the value right?** Open the object and read its attributes. P6 User1, 2 and 3 show `onPremisesSamAccountName`, department `IAM-Lab-Test` and the OU in the distinguished name, all with Changes = `none` (`p6-12` to `p6-14`).
6. **Does Entra agree?** In the Entra admin center, open the user. **On-premises sync enabled = Yes** and a recent last-sync time (`p6-06`).

## Not covered

- **Duplicate `mail` or `proxyAddresses`.** The three test users have neither attribute, so I could not show this drill. I have no screenshot and make no claim about it.
- **Forcing a sync.** `Start-ADSyncSyncCycle -PolicyType Delta` starts a delta cycle. I did not use it in this lab.

## Prevent

- Use a dedicated Entra Connect server. Mine runs on a domain controller, which is a lab shortcut.
- Alert on a missing run, not only on an error.
