# Each checkout imports its own scenes and textures. A city bake can renumber the street plates
# on every chunk, so names.png must match the new map even when the cars have not changed.
# The names of the shops are pictures as well: without an import a renamed shop keeps its old sign.
# Sounds belong to it too: a car whose engine was not imported drives without a sound (2026-12-26, all new engines after a pull).
# So do the people: their models and the pictures of their clothes come and go together.
# The same import lists the scripts that have a class_name. Without it, whatever uses a class that came with a pull does not compile.
# Before all that it fetches the baked map if this version of the code needs another one, because the map is not in Git.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot

. "$PSScriptRoot/python.ps1"
Invoke-Python "$PSScriptRoot/map_files.py" get
if ($LASTEXITCODE -ne 0) { throw 'The map is not ready, see above.' }

function Test-GameImports {
    $sources = @(Get-ChildItem "$root/assets/vehicles" -Filter '*.glb')
    $sources += Get-Item -LiteralPath "$root/assets/paris/names.png", "$root/assets/paris/names_2.png", "$root/assets/surfaces/signs.png", "$root/assets/surfaces/signs_paris.png"
    $sources += Get-ChildItem "$root/assets/posters" -Filter '*.webp'
    $sources += Get-Item -LiteralPath "$root/assets/street/phone_booth.png", "$root/assets/street/bullet_hole.png"
    $sources += Get-ChildItem "$root/assets/ui" -Filter '*.png'
    $sources += Get-ChildItem "$root/assets/sounds" -Filter '*.wav'
    $sources += Get-ChildItem "$root/assets/fonts" -Filter '*.ttf'
    $sources += Get-ChildItem "$root/assets/people" -Filter '*.glb'
    $sources += Get-ChildItem "$root/assets/people/textures" -Filter '*.webp'
    $sources += Get-ChildItem "$root/assets/animals" -Filter '*.webp'
    # Straight from .NET: with a cmdlet for each of these steps, the 360 files take 3 s.
    $md5 = [Security.Cryptography.MD5]::Create()
    foreach ($source in $sources) {
        $settings = "$($source.FullName).import"
        if (![IO.File]::Exists($settings)) { return $false }
        # A texture compressed for video memory names its format ('path.s3tc="...-<hash>.s3tc.ctex"'),
        # but its stamp is '...-<hash>.md5' like any other.
        if ([IO.File]::ReadAllText($settings) -notmatch '(?m)^path(?:\.\w+)?="res://(([^"]+-[0-9a-f]{32})\.[^"]+)"') { return $false }
        $imported = "$root/$($Matches[1])"
        $stamp = "$root/$($Matches[2]).md5"
        if (![IO.File]::Exists($imported) -or ![IO.File]::Exists($stamp)) { return $false }
        $hash = [BitConverter]::ToString($md5.ComputeHash([IO.File]::ReadAllBytes($source.FullName))).Replace('-', '')
        if ([IO.File]::ReadAllText($stamp) -notmatch "source_md5=`"$hash`"") { return $false }
    }
    return $true
}

# The scripts whose class Godot does not know yet, or knows in another place.
function Get-UnlistedScripts {
    $cache = "$root/.godot/global_script_class_cache.cfg"
    $listed = @{}
    if (Test-Path -LiteralPath $cache) {
        foreach ($m in [regex]::Matches((Get-Content -Raw -LiteralPath $cache), '(?s)"class": &"(\w+)".*?"path": "res://([^"]+)"')) {
            $listed[$m.Groups[1].Value] = $m.Groups[2].Value
        }
    }
    foreach ($m in Get-ChildItem "$root/scripts" -Recurse -Filter '*.gd' | Select-String -CaseSensitive '^(?:@\w+(?:\(.*?\))?\s+)*class_name\s+(\w+)') {
        $path = $m.Path.Substring($root.Length + 1).Replace('\', '/')
        if ($listed[$m.Matches[0].Groups[1].Value] -cne $path) { $path }
    }
}

if (!(Test-GameImports) -or (Get-UnlistedScripts)) {
    Write-Host 'Importing vehicle models, people, sounds, Paris street signs and new scripts before launch...'
    & "$PSScriptRoot/godot/Godot_v4.8-stable_win64_console.exe" --headless --path $root --import
    if ($LASTEXITCODE -ne 0 -or !(Test-GameImports)) {
        throw 'Game asset import failed. Check the Godot errors above.'
    }
    $unlisted = @(Get-UnlistedScripts)
    if ($unlisted) { throw "Godot did not take in the class of $($unlisted -join ', '). Check the Godot errors above." }
}
