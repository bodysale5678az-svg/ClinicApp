# Exit 0 when the app answers on port 5177, exit 1 otherwise.
# A real HTTP request is used instead of a port check: a stale process can hold
# the port and still serve nothing, which is worse than not starting at all.
try {
    $response = Invoke-WebRequest 'http://localhost:5177/Account/Login' -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
    if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) { exit 0 }
    exit 1
}
catch {
    exit 1
}
