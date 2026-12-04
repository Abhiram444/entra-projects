function New-RandomPassword {

    $characters = 'abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789!@#$%'

    $password = -join (
        1..16 | ForEach-Object {
            $characters[(Get-Random -Maximum $characters.Length)]
        }
    )

    return $password

}
