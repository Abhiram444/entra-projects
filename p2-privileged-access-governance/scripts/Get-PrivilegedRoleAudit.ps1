<#
.SYNOPSIS
    Read-only audit of privileged Entra role assignments (Active and Eligible).
.DESCRIPTION
    Lists every Active and Eligible role assignment with role, principal, type, start, end
    and whether it is permanent. Flags permanent eligible assignments and permanent active
    assignments that are not break-glass accounts. Changes nothing.
.EXAMPLE
    Connect-MgGraph -Scopes "RoleManagement.Read.Directory","User.Read.All"
    . ./Get-PrivilegedRoleAudit.ps1
    Get-PrivilegedRoleAudit -ExportCsv ~/entra-projects/p2-privileged-access-governance/evidence/role-audit-before.csv
#>
function Get-PrivilegedRoleAudit {
    [CmdletBinding()]
    param(
        [string]$BreakGlassPrefix = 'bg-emergency',
        [string]$ExportCsv
    )

    # 1. Must be connected with the two read scopes
    $ctx = Get-MgContext
    if (-not $ctx) { throw 'Not connected. Run Connect-MgGraph first.' }
    $needed  = 'RoleManagement.Read.Directory', 'User.Read.All'
    $missing = $needed | Where-Object { $_ -notin $ctx.Scopes }
    if ($missing) {
        throw "Missing scopes: $($missing -join ', '). Reconnect with Connect-MgGraph -Scopes $($needed -join ',')"
    }

    # 2. Check the export folder before doing any work
    if ($ExportCsv) {
        $ExportCsv = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ExportCsv)
        $folder = Split-Path -Path $ExportCsv -Parent
        if (-not (Test-Path -Path $folder -PathType Container)) {
            throw "Export folder does not exist: $folder"
        }
    }

    # 3. Lookup tables: role id -> role name, user id -> user
    $roles = @{}
    Get-MgRoleManagementDirectoryRoleDefinition -All | ForEach-Object { $roles[$_.Id] = $_.DisplayName }

    $users = @{}
    Get-MgUser -All -Property Id, DisplayName, UserPrincipalName | ForEach-Object { $users[$_.Id] = $_ }

    # 4. Read both assignment lists
    $active   = Get-MgRoleManagementDirectoryRoleAssignmentScheduleInstance -All
    $eligible = Get-MgRoleManagementDirectoryRoleEligibilityScheduleInstance -All

    # 5. Build one row per assignment
    $rows = foreach ($set in @(
            @{ State = 'Active';   Items = $active },
            @{ State = 'Eligible'; Items = $eligible })) {
        foreach ($i in $set.Items) {
            $u = $users[$i.PrincipalId]
            $isPermanent = -not $i.EndDateTime
            if ($set.State -eq 'Active') { $detail = $i.AssignmentType } else { $detail = $i.MemberType }

            $flag = ''
            if ($isPermanent -and $set.State -eq 'Eligible') {
                $flag = 'Permanent eligible'
            }
            elseif ($isPermanent -and $set.State -eq 'Active' -and $detail -eq 'Assigned') {
                $isBreakGlass = $u -and ($u.UserPrincipalName -like "$BreakGlassPrefix*")
                if (-not $isBreakGlass) { $flag = 'Permanent active (not break-glass)' }
            }

            [pscustomobject]@{
                State     = $set.State
                Role      = $roles[$i.RoleDefinitionId]
                Principal = if ($u) { $u.DisplayName } else { 'Non-user (service principal or group)' }
                UPN       = if ($u) { $u.UserPrincipalName } else { $i.PrincipalId }
                Type      = if ($u) { 'User' } else { 'Other' }
                Detail    = $detail
                Start     = $i.StartDateTime
                End       = $i.EndDateTime
                Permanent = $isPermanent
                Flag      = $flag
            }
        }
    }

    $rows = $rows | Sort-Object State, Role, Principal

    # 6. Show, summarise, optionally export
    $rows | Format-Table State, Role, Principal, Detail, Start, End, Permanent, Flag -AutoSize

    $flagged = @($rows | Where-Object Flag)
    if ($flagged.Count -gt 0) {
        Write-Warning "$($flagged.Count) assignment(s) flagged:"
        $flagged | ForEach-Object { Write-Warning "  $($_.Role): $($_.Principal) - $($_.Flag)" }
    }
    else {
        Write-Host 'No flagged assignments.' -ForegroundColor Green
    }

    if ($ExportCsv) {
        $rows | Export-Csv -Path $ExportCsv -NoTypeInformation
        Write-Host "Saved: $ExportCsv"
    }

    $rows
}
