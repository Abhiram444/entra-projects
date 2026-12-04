function Remove-LabUserBatch {

    [CmdletBinding(SupportsShouldProcess)]
    param(
        [ValidateRange(1,100)]
        [int]$MaxCount = 25
    )

    # STEP 1: Check Graph connection
    $context = Get-MgContext

    if (-not $context) {
        throw "Not connected to Microsoft Graph."
    }

    # STEP 2: Check required permission
    $scopes = $context.Scopes

    if ($scopes -notcontains "User.ReadWrite.All") {
        throw "Missing required permission: User.ReadWrite.All"
    }

    # STEP 3: Find lab users
    try {
        $users = @(
            Get-MgUser -Filter "department eq 'IAM-Lab-Test'" -All -ErrorAction Stop
        )
    }
    catch {
        $users = @(
            Get-MgUser -Filter "department eq 'IAM-Lab-Test'" `
                -ConsistencyLevel eventual `
                -CountVariable n `
                -All `
                -ErrorAction Stop
        )
    }

    # STEP 4: Check whether users were found
    if ($users.Count -eq 0) {
        Write-Output "Nothing to remove"
        return
    }

    # STEP 5: Safety limit
    if ($users.Count -gt $MaxCount) {
        throw "Safety limit exceeded. Found $($users.Count) users; MaxCount is $MaxCount. No users were removed."
    }

    # STEP 6: Display deletion targets
    $users |
        Select-Object UserPrincipalName, DisplayName |
        Format-Table -AutoSize

    Write-Output "Total users found: $($users.Count)"

    # STEP 7: Initialize results
    $results = @()

    # STEP 8: Remove users
    foreach ($u in $users) {
        try {
            if ($PSCmdlet.ShouldProcess($u.UserPrincipalName, "Remove user")) {
                Remove-MgUser -UserId $u.Id -ErrorAction Stop

                Write-Output "Removed $($u.UserPrincipalName)"

                $results += [PSCustomObject]@{
                    UPN    = $u.UserPrincipalName
                    Status = "Removed"
                    Error  = ""
                }
            }
            else {
                Write-Output "WhatIf $($u.UserPrincipalName)"

                $results += [PSCustomObject]@{
                    UPN    = $u.UserPrincipalName
                    Status = "WhatIf"
                    Error  = ""
                }
            }
        }
        catch {
            Write-Warning "Failed $($u.UserPrincipalName): $($_.Exception.Message)"

            $results += [PSCustomObject]@{
                UPN    = $u.UserPrincipalName
                Status = "Failed"
                Error  = $_.Exception.Message
            }
        }
    }

    # STEP 9: Display summary
    $results | Group-Object -Property Status |
        Select-Object Name, Count

}
