function New-LabGuestBatch {
    [CmdletBinding(supportsShouldProcess)]
    param (
        [Parameter(Mandatory = $true)]
        [string]$CsvPath,
        [string]$RedirectUrl = "https://myapps.microsoft.com",
        [string]$ResultPath = "/Users/abhiramkulkarni/entra-projects/p4-guest-access-lifecycle/evidence/results.csv"
    )
    $Context = Get-Mgcontext
    if (-not $Context) {
        throw "No Microsoft Graph context found. Please connect to Microsoft Graph using Connect-MgGraph."
    }
    $requiredScopes = @("User.Readwrite.All")
    foreach ($scope in $requiredScopes) {
        if($Context.Scopes -notcontains $scope) {
            throw "The required scope '$scope' is not present in the current Microsoft Graph context. Please ensure you have the necessary permissions."
        }
    }
    $Csv = Import-Csv -Path $CsvPath
    if(-not $Csv -or $Csv.Count -eq 0) {
        throw "The CSV file at path '$CsvPath' is empty or not formatted correctly. Please provide a valid CSV file."
    }

    $Columns1 = $CSV[0].PSObject.Properties.Name
    $RequiredColumns = @("Number", "DisplayName", "Email")
    foreach ($column in $RequiredColumns) {
        if (-not ($Columns1 -contains $column)) {
            throw "The required column '$column' is not present in the CSV file. Please ensure the CSV file has the correct columns."
        }
    }


    $CsvData = Import-Csv -Path $CsvPath
    foreach ($row in $CsvData) {
        $Number = $row.Number
        $DisplayName = $row.DisplayName
        $Email = $row.Email
        if ($PSCmdlet.ShouldProcess("Creating guest user: $DisplayName <$Email>")) {
            try {
                $GuestUser = New-MgInvitation -InvitedUserEmailAddress $Email -InvitedUserDisplayName $DisplayName -InviteRedirectUrl $RedirectUrl -SendInvitationMessage
                # Append the result to the result file
                Add-Content -Path $ResultFilePath -Value "$Number,$DisplayName,$Email,Success"
            } catch {
                throw "Failed to create guest user: $DisplayName <$Email>. Error: $_"
                # Append the failure to the result file
                Add-Content -Path $ResultFilePath -Value "$Number,$DisplayName,$Email,Failure"
            }
        }
    }
}