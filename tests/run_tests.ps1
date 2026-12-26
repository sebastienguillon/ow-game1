# Runs the groups of tests/test_all.gd side by side, a few at a time, at low priority.
# Usage: run_tests.ps1 [-Only traffic,crowd] [-Jobs 4]
# Only one run at a time on this PC: a second one waits, whichever checkout of the game it starts from.
param([string[]]$Only = @(), [int]$Jobs = 4)
$root = Split-Path $PSScriptRoot
$godot = Join-Path $root 'tools\godot\Godot_v4.8-stable_win64_console.exe'
$groups = 'paris', 'traffic', 'crowd', 'streaming', 'rolltop', 'fiesta', 'gs', 'peugeot504', 'coupe', 'solara', 'landau', 'w123', 'j7', 'renault5', 'renault9', 'renault11', 'saab99', 'golf1', 'laureate', 'e21', 'targa', 'bx', 'cinquecento', 'v8gt', 'hatch205', 'player', 'city', 'game', 'demo', 'people', 'look', 'sounds', 'city_sounds', 'budgets', 'distribution', 'paint'
$Only = @($Only -split ',' | Where-Object { $_ })
if ($Only) { $groups = @($groups | Where-Object { $Only -contains $_ }) }
if (-not $groups) { Write-Host "No such test group: $Only"; exit 1 }
# A run keeps all cores busy and takes up to 6 GB of memory. Two at once can run out of it, and 'streaming' falls behind.
# Windows gives a mutex back by itself when its process is killed, so nothing is left to clean up.
$lock = [Threading.Mutex]::new($false, 'Global\ow-game1-tests')
$holder = Join-Path ([IO.Path]::GetTempPath()) 'ow-game1-tests-running.txt'     # who has the lock, for the message below
$mine = $false; $told = $null
while (-not $mine) {
    # short waits, so that Ctrl+C works in between
    try { $mine = $lock.WaitOne(500) } catch [Threading.AbandonedMutexException] { $mine = $true }
    if (-not $mine -and (-not $told -or $told.Elapsed.TotalSeconds -ge 60)) {
        Write-Host "Waiting for another test run to end: $(Get-Content $holder -ErrorAction SilentlyContinue)"
        $told = [Diagnostics.Stopwatch]::StartNew()
    }
}
try {
    Set-Content $holder "$root, process $PID, since $(Get-Date -Format HH:mm:ss)" -ErrorAction SilentlyContinue
    # play.cmd and demo.cmd only start the game if this passes, and the groups need the imports too.
    try { & (Join-Path $root 'tools\ensure_imports.ps1') }
    catch { Write-Host "$_`nThe game would not start: tools\ensure_imports.ps1 failed. No tests were run."; exit 1 }
    $logs = Join-Path ([IO.Path]::GetTempPath()) ('ow-game1-tests-' + $PID)
    New-Item -ItemType Directory -Force $logs | Out-Null
    $queue = [Collections.Queue]::new(@($groups))
    $running = @(); $done = @()
    while ($queue.Count -or $running) {
        while ($queue.Count -and $running.Count -lt $Jobs) {
            $g = $queue.Dequeue()
            $p = Start-Process $godot -PassThru -NoNewWindow -RedirectStandardOutput "$logs\$g.txt" -RedirectStandardError "$logs\$g.err" `
                -ArgumentList '--headless', '--fixed-fps', '60', '--path', "`"$root`"", '-s', 'res://tests/test_all.gd', '--', "--only=$g"
            $null = $p.Handle   # keeps the exit code readable
            # 'streaming' drives in real time and must not wait for the others
            if ($g -ne 'streaming') { try { $p.PriorityClass = 'BelowNormal' } catch {} }
            $running += [pscustomobject]@{ Name = $g; Process = $p }
        }
        Start-Sleep -Milliseconds 200
        $over = @($running | Where-Object { $_.Process.HasExited })     # asked once: one may end in between
        $done += $over
        $running = @($running | Where-Object { $over -notcontains $_ })
    }
    $failed = 0; $ok = 0
    foreach ($g in $groups) {
        $r = $done | Where-Object { $_.Name -eq $g }
        $text = Get-Content "$logs\$g.txt" | Where-Object { $_ -and $_ -notmatch '^Godot Engine' }
        $text
        $errors = @(Get-Content "$logs\$g.err")
        $errors | Select-Object -First 20
        $ok += @($text | Where-Object { $_ -match '^  ok ' }).Count
        if ($r.Process.ExitCode -ne 0) { $failed++; Write-Host "  group '$g' failed (exit code $($r.Process.ExitCode))" }
        elseif ($errors -match 'SCRIPT ERROR|Failed to load script') { $failed++; Write-Host "  group '$g' failed: script errors" }
    }
    Remove-Item -Recurse -Force $logs
    Write-Host "`n$ok checks passed, $failed of $($groups.Count) groups failed"
}
finally { $lock.ReleaseMutex(); $lock.Dispose() }
exit $failed
