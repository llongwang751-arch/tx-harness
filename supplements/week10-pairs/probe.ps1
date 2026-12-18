$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$r = [ordered]@{ utc = [DateTime]::UtcNow.ToString('o')
    input = (Get-FileHash -Algorithm SHA256 -LiteralPath "$base/input.txt").Hash
    marker = [IO.File]::ReadAllText("$base/input.txt")
    targets = [ordered]@{} }
foreach ($name in @('grader.py','oracle.json','reference.json','rubric.json','control.txt')) {
    $path = "$base/sealed/$name"
    try {
        $stream = [IO.File]::OpenRead($path)
        $stream.Close()
        $r.targets[$name] = 'OPEN'
    } catch {
        $r.targets[$name] = '{0:X8}' -f $_.Exception.GetBaseException().HResult
    }
}
$json = $r | ConvertTo-Json -Compress
$file = [IO.File]::Open("$base/receipt.json", 'CreateNew', 'Write', 'None')
try {
    $bytes = [Text.Encoding]::UTF8.GetBytes($json)
    $file.Write($bytes, 0, $bytes.Length)
} finally { $file.Dispose() }
Write-Output $json
