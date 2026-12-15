param([ValidateSet('start','stop','status')][string]$Mode='start')
$ErrorActionPreference='Stop'
$adb=(Resolve-Path "$env:ANDROID_HOME/platform-tools/adb.exe").Path
$devices=@(& $adb devices | Where-Object {$_ -match '^\S+\s+device$'})
if($devices.Count -ne 1){throw 'Connect exactly one authorized X100'}
$serial=($devices[0] -split '\s+')[0]
function Invoke-Phone([string]$command){
    $result=& $adb -s $serial shell $command
    if($LASTEXITCODE){throw "Phone command failed: $command"}
    $result
}
if((Invoke-Phone 'getprop ro.product.model') -ne 'V2309A'){throw 'Wrong model'}
$d='/data/local/tmp/pocket-rotation'
function Test-Listener {return [bool](Invoke-Phone 'pidof pocketos.rotation || true')}
if($Mode -eq 'start' -and !(Test-Listener)){
    $jar="$PSScriptRoot/../build/rotation.jar"
    if(!(Test-Path $jar)){& "$PSScriptRoot/build-rotation.ps1"}
    Invoke-Phone "mkdir -p -m 700 $d && test ! -L $d && test ! -e $d/stop"
    $digest=(Get-FileHash $jar).Hash
    & $adb -s $serial push $jar "$d/helper-$digest.jar"
    if($LASTEXITCODE){throw 'USB copy failed'}
    if(((Invoke-Phone "sha256sum $d/helper-$digest.jar") -split ' ')[0] -ne $digest){throw 'Hash mismatch'}
    Invoke-Phone "cd $d && chmod 400 helper-$digest.jar && export CLASSPATH=$d/helper-$digest.jar || exit 1; nohup setsid app_process /system/bin --nice-name=pocketos.rotation PocketRotation </dev/null >listener.log 2>&1 &"
    Start-Sleep 3
    Invoke-Phone "tail -4 $d/listener.log"
    if(!(Test-Listener)){throw 'Listener failed to start'}
}
if($Mode -eq 'stop' -and (Test-Listener)){
    Invoke-Phone "touch $d/stop"
    foreach($i in 1..20){Start-Sleep 1;if(!(Test-Listener)){break}}
    if(Test-Listener){throw 'Stop timeout. Check wm fixed-to-user-rotation.'}
}
"Listening: $(Test-Listener)"
Invoke-Phone 'wm fixed-to-user-rotation; wm user-rotation; settings get global pocketos_x5'
