# Exit 1 when something is already listening on port 5177, exit 0 otherwise.
# A plain TCP connect is used because Get-NetTCPConnection needs elevation here.
# No finally block: 'exit' inside it is swallowed and the script ends with 0.
$client = New-Object System.Net.Sockets.TcpClient
$open = $false
try {
    $client.Connect('127.0.0.1', 5177)
    $open = $true
}
catch {
    $open = $false
}
$client.Dispose()

if ($open) { exit 1 } else { exit 0 }
