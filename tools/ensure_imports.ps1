# Each checkout imports its own scenes and textures. A city bake can renumber the street plates
# on every chunk, so names.png must match the new map even when the cars have not changed.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot

function Test-GameImports {
    $sources = @(Get-ChildItem "$root/assets/vehicles" -Filter '*.glb')
    $sources += Get-Item -LiteralPath "$root/assets/paris/names.png"
    foreach ($source in $sources) {
        $settings = "$($source.FullName).import"
        if (!(Test-Path -LiteralPath $settings)) { return $false }
        # A texture compressed for video memory names its format ('path.s3tc="...-<hash>.s3tc.ctex"'),
        # but its stamp is '...-<hash>.md5' like any other.
        if ((Get-Content -Raw -LiteralPath $settings) -notmatch '(?m)^path(?:\.\w+)?="res://(([^"]+-[0-9a-f]{32})\.[^"]+)"') { return $false }
        $imported = Join-Path $root $Matches[1]
        $stamp = Join-Path $root "$($Matches[2]).md5"
        if (!(Test-Path -LiteralPath $imported)) { return $false }
        if (!(Test-Path -LiteralPath $stamp)) { return $false }
        $hash = (Get-FileHash -LiteralPath $source.FullName -Algorithm MD5).Hash
        if ((Get-Content -Raw -LiteralPath $stamp) -notmatch "source_md5=`"$hash`"") { return $false }
    }
    return $true
}

if (!(Test-GameImports)) {
    Write-Host 'Importing vehicle models and Paris street signs before launch...'
    & "$PSScriptRoot/godot/Godot_v4.8-stable_win64_console.exe" --headless --path $root --import
    if ($LASTEXITCODE -ne 0 -or !(Test-GameImports)) {
        throw 'Game asset import failed. Check the Godot errors above.'
    }
}
