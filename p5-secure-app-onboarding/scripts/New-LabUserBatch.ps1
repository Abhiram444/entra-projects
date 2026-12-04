function New-LabUserBatch {

    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory)]
        [ValidateScript({ Test-Path $_ -PathType Leaf })]
        [string]$CsvPath,

        [ValidatePattern('^[a-z0-9]+\.onmicrosoft\.com$')]
        [string]$Domain = "rabhi060gmail.onmicrosoft.com",

        [string]$ResultPath = "$HOME/iam-practice/results.csv"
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
    # STEP 3: Import CSV
    $rows = @(Import-Csv -Path $CsvPath)
    if ($rows.Count -eq 0) {
        throw "CSV file contains no data rows."
    }
    # STEP 4: Validate required columns
    $required = @("Number", "GivenName", "Surname", "Department", "City")

    $names = @(
        $rows[0] | Get-Member -MemberType NoteProperty |
        Select-Object -ExpandProperty Name
    )

    foreach ($col in $required) {
        if ($names -notcontains $col) {
            throw "Missing required CSV column: $col"
        }
    }

    # STEP 5: Initialize results
    $results = @()

    # STEP 6: Process each row
    $rowNumber = 0

    foreach ($row in $rows) {
        $rowNumber++

        $upn = "lab.bulk$($row.Number)@$Domain"
        $valid = $true

        # Validate row values
        foreach ($col in $required) {
            $value = $row.$col

            if ([string]::IsNullOrWhiteSpace($value)) {
                Write-Warning "Row $rowNumber`: $col is empty"

                $results += [PSCustomObject]@{
                    UPN    = $upn
                    Status = "Failed"
                    Error  = "Empty $col"
                    Time   = Get-Date
                }

                $valid = $false
            }
        }

        if (-not $valid) {
            continue
        }

        try {
            # STEP 7: Check whether user exists
            $existingUser = Get-MgUser `
                -Filter "userPrincipalName eq '$upn'" `
                -ErrorAction Stop

            if ($existingUser) {
                Write-Output "Skipped $upn"

                $results += [PSCustomObject]@{
                    UPN    = $upn
                    Status = "Skipped"
                    Error  = ""
                    Time   = Get-Date
                }

                continue
            }

            # STEP 8: Generate password
            $password = New-RandomPassword

            # STEP 9: Prepare user properties
            $params = @{
                DisplayName       = "$($row.GivenName) $($row.Surname)"
                GivenName         = $row.GivenName
                Surname           = $row.Surname
                UserPrincipalName = $upn
                MailNickname      = "lab.bulk$($row.Number)"
                AccountEnabled    = $true
                UsageLocation     = "IN"
                Department        = $row.Department
                City              = $row.City
                PasswordProfile   = @{
                    Password                      = $password
                    ForceChangePasswordNextSignIn = $true
                }
            }

            # STEP 10: Guard user creation
            if ($PSCmdlet.ShouldProcess($upn, "Create user")) {
                $null = New-MgUser @params -ErrorAction Stop

                Write-Output "Created $upn"

                $results += [PSCustomObject]@{
                    UPN    = $upn
                    Status = "Created"
                    Error  = ""
                    Time   = Get-Date
                }
            }
            else {
                Write-Output "WhatIf $upn"

                $results += [PSCustomObject]@{
                    UPN    = $upn
                    Status = "WhatIf"
                    Error  = ""
                    Time   = Get-Date
                }
            }
        }
        catch {
            Write-Warning "Failed $upn : $($_.Exception.Message)"

            $results += [PSCustomObject]@{
                UPN    = $upn
                Status = "Failed"
                Error  = $_.Exception.Message
                Time   = Get-Date
            }
        }
    }

    # STEP 11: Export results
    $results | Export-Csv -Path $ResultPath -NoTypeInformation

    # STEP 12: Display status counts
    $results |
        Group-Object -Property Status |
        Select-Object Name, Count

    # STEP 13: Report failures
    if (@($results | Where-Object { $_.Status -eq "Failed" }).Count -gt 0) {
        $failedCount = @(
            $results | Where-Object { $_.Status -eq "Failed" }
        ).Count

        Write-Warning "$failedCount rows failed. See $ResultPath"
    }

}
