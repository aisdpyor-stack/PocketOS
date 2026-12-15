$ErrorActionPreference='Stop'
if (!$env:JAVA_HOME -or !$env:ANDROID_HOME) { throw 'Set JAVA_HOME and ANDROID_HOME first' }
$android="$env:ANDROID_HOME/platforms/android-35/android.jar"
$d8="$env:ANDROID_HOME/build-tools/35.0.0/d8.bat"
$out="$PSScriptRoot/../build"
New-Item -ItemType Directory -Force $out | Out-Null
$temp=New-Item -ItemType Directory -Path "$out/$([guid]::NewGuid())"
& "$env:JAVA_HOME/bin/javac.exe" -encoding UTF-8 --release 8 -classpath $android -d $temp.FullName "$PSScriptRoot/PocketRotation.java"
if ($LASTEXITCODE) { throw 'javac failed' }
$classes=(Get-ChildItem $temp.FullName -Filter 'PocketRotation*.class').FullName
& $d8 --lib $android --min-api 34 --output "$($temp.FullName)/rotation.jar" $classes
if ($LASTEXITCODE) { throw 'd8 failed' }
Copy-Item -LiteralPath "$($temp.FullName)/rotation.jar" -Destination "$out/rotation.jar" -Force
Get-FileHash "$out/rotation.jar"
