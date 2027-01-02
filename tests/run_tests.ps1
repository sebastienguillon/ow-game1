# Runs the groups of tests/test_all.gd side by side, a few at a time, at low priority.
# Usage: run_tests.ps1 [-Only traffic,crowd] [-Jobs 4] [-Slowest 5]
# Only one run at a time on this PC: a second one waits, whichever checkout of the game it starts from.
param([string[]]$Only = @(), [int]$Jobs = 4, [int]$Slowest = 5)
$root = Split-Path $PSScriptRoot
$godot = Join-Path $root 'tools\godot\Godot_v4.8-stable_win64_console.exe'
# Each line is one process, the longest first: started last, a long one would keep the others waiting. Starting Godot takes 4 s, so the
# short groups share one. A failed check says which car it was.
$groups = @(
    'paris_places', 'paris', 'paris_map', 'demo', 'city_sounds', 'game', 'commands', 'doors', 'gps', 'streaming', 'rendezvous', 'trains', 'riding', 'passengers', 'metro_drive', 'railway', 'stations', 'under', 'under_2', 'under_5', 'under_3,under_3bis,under_7bis', 'under_9,under_12', 'under_8', 'under_7', 'under_13', 'under_11', 'under_4', 'under_1', 'under_10'
    'rolltop,fiesta,escort,mantab,gs,peugeot504,coupe,solara,landau,w123,j7,renault5,renault9,alfasud,typeh,porsche911,porsche911_open,pr180,w115,beetle,volvo245,audi80,estafette,corniche,ritmo,sg2,talbot1308,talbot1510,samba,jn90,berliet770,manta,countach,renault30,w116,mulsanne,f275,camargue,panda,xj6,a112'
    'renault11,saab99,golf1,laureate,e21,targa,targa_open,bx,cinquecento,v8gt,mustang_marginal,hatch205,renault4,renault4_f4,renault4_ptt,renault12,renault12_police,renault14,visa,ami8,simca1301,taunus,renault25,espace,renault16,peugeot104,mini,supercinq,peugeot305,peugeot505,cx,sc10,peugeot504_taxi,peugeot505_taxi,w123_taxi,talbot1510_taxi,trafic,trafic_sos,j9,simca1100,horizon,renault20,rancho,testarossa,delta,rangerover,a310,xj12'
    'budgets,distribution,handling'
    'sounds', 'traffic', 'crowd', 'people'
    'look,player,city,paint'
)
$Only = @($Only -split ',' | Where-Object { $_ })
$unknown = @($Only | Where-Object { ($groups -join ',').Split(',') -notcontains $_ })
if ($unknown) { Write-Host "No such test group: $unknown"; exit 1 }
if ($Only) { $groups = @($groups | ForEach-Object { @($_.Split(',') | Where-Object { $Only -contains $_ }) -join ',' } | Where-Object { $_ }) }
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
    # What fetches the map has tests of its own (5 s). They need no Godot and no network.
    . (Join-Path $root 'tools\python.ps1')
    $broken = 0
    if (-not $Only) {
        Invoke-Python (Join-Path $root 'tests\map_files_test.py')
        if ($LASTEXITCODE -ne 0) { $broken = 1; Write-Host '  tests\map_files_test.py failed' }
    }
    $logs = Join-Path ([IO.Path]::GetTempPath()) ('ow-game1-tests-' + $PID)
    New-Item -ItemType Directory -Force $logs | Out-Null
    $queue = [Collections.Queue]::new(@($groups))
    $running = @(); $done = @()
    $clock = [Diagnostics.Stopwatch]::StartNew()      # without the wait for another run
    while ($queue.Count -or $running) {
        while ($queue.Count -and $running.Count -lt $Jobs) {
            $g = $queue.Dequeue()
            # The logs are numbered: named after its cars, a long line made a path that Windows refuses, and its process never started.
            $log = Join-Path $logs ([array]::IndexOf($groups, $g))
            $p = Start-Process $godot -PassThru -NoNewWindow -ErrorAction Stop -RedirectStandardOutput "$log.txt" -RedirectStandardError "$log.err" `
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
    $failed = $broken; $ok = 0
    foreach ($g in $groups) {
        $r = $done | Where-Object { $_.Name -eq $g }
        $log = Join-Path $logs ([array]::IndexOf($groups, $g))
        $text = Get-Content "$log.txt" | Where-Object { $_ -and $_ -notmatch '^Godot Engine' }
        $text
        $errors = @(Get-Content "$log.err")
        $errors | Select-Object -First 20
        $ok += @($text | Where-Object { $_ -match '^  ok ' }).Count
        if ($r.Process.ExitCode -ne 0) { $failed++; Write-Host "  group '$g' failed (exit code $($r.Process.ExitCode))" }
        elseif ($errors -match 'SCRIPT ERROR|Failed to load script') { $failed++; Write-Host "  group '$g' failed: script errors" }
        elseif (-not ($text -match '^\d+ failure\(s\)')) { $failed++; Write-Host "  group '$g' failed: it never came to its end" }
    }
    Remove-Item -Recurse -Force $logs
    Write-Host "`nSlowest groups:"
    $done | Sort-Object { $_.Process.ExitTime - $_.Process.StartTime } -Descending | Select-Object -First $Slowest | ForEach-Object {
        Write-Host ('  {0,4:N0} s  {1}' -f ($_.Process.ExitTime - $_.Process.StartTime).TotalSeconds, $_.Name)
    }
    Write-Host "`n$ok checks passed, $failed of $($groups.Count) processes failed, $([int]$clock.Elapsed.TotalSeconds) s"
    # Others would get the code without its map.
    Invoke-Python (Join-Path $root 'tools\map_files.py') status | Out-Null
    if ($LASTEXITCODE -eq 3) { Write-Host "`nThe map that was tested is not published yet. Before you commit: python tools/map_files.py put" }
}
finally { $lock.ReleaseMutex(); $lock.Dispose() }
exit $failed
