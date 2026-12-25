# Git delivers the GLBs and import settings, but each checkout needs its own Godot scenes.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot

function Test-VehicleImports {
    foreach ($model in Get-ChildItem "$root/assets/vehicles" -Filter '*.glb') {
        $settings = "$($model.FullName).import"
        if (!(Test-Path -LiteralPath $settings)) { return $false }
        if ((Get-Content -Raw -LiteralPath $settings) -notmatch '(?m)^path="res://([^"]+)"') { return $false }
        $scene = Join-Path $root $Matches[1]
        if (!(Test-Path -LiteralPath $scene)) { return $false }
        $stamp = [IO.Path]::ChangeExtension($scene, 'md5')
        if (!(Test-Path -LiteralPath $stamp)) { return $false }
        $hash = (Get-FileHash -LiteralPath $model.FullName -Algorithm MD5).Hash
        if ((Get-Content -Raw -LiteralPath $stamp) -notmatch "source_md5=`"$hash`"") { return $false }
    }
    return $true
}

if (!(Test-VehicleImports)) {
    Write-Host 'Importing vehicle models before launch...'
    & "$PSScriptRoot/godot/Godot_v4.8-stable_win64_console.exe" --headless --path $root --import
    if ($LASTEXITCODE -ne 0 -or !(Test-VehicleImports)) {
        throw 'Vehicle import failed. Check the Godot errors above.'
    }
}
