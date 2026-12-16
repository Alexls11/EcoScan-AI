$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$target=Join-Path $root 'build\instalada\EcoScan_AI.exe'
$state=Join-Path $env:LOCALAPPDATA 'EcoScanAI\port.txt'
$dest=Join-Path $root 'evidencias\pruebas\acceso.json'
if(Test-Path $state){throw 'Cerrar la instancia anterior'}
$desk=Join-Path ([Environment]::GetFolderPath('Desktop')) 'EcoScan AI.lnk'
$menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'EcoScan AI\EcoScan AI.lnk'
$ws=New-Object -ComObject WScript.Shell
foreach($lnk in @($desk,$menu)){
 if(-not (Test-Path $lnk) -or $ws.CreateShortcut($lnk).TargetPath -ne $target){throw "Acceso incorrecto $lnk"}
}
$env:PATH="$env:WINDIR\System32;$env:WINDIR"
Start-Process -FilePath $desk -WindowStyle Hidden
for($i=0;$i -lt 60;$i++){
 Start-Sleep 1
 if(Test-Path $state){break}
}
$proc=Get-Process -Name 'EcoScan_AI' | Where-Object { $_.Path -eq $target }
if(-not $proc){throw 'Fallo al abrir desde el escritorio'}
$base="http://127.0.0.1:$(Get-Content $state)"
$status=Invoke-RestMethod "$base/api/status" -NoProxy
if(-not $status.ready -or $status.classes.Count -ne 23){throw 'Estado inesperado'}
$modules=$proc.Modules | Where-Object { $_.ModuleName -match 'python314|pywrap_tensorflow_common|hdf5\.dll|tcl86t|tk86t' }
$names=@()
foreach($m in $modules){
 if(-not $m.FileName.StartsWith((Split-Path $target))){throw 'Se detectó una dependencia externa'}
 $names+=$m.ModuleName
}
if($names -notcontains 'python314.dll'){throw 'Falta Python local'}
$html=(Invoke-WebRequest "$base/" -NoProxy).Content
if($html -match 'eco-session" content="([a-f0-9]+)"'){
 $resp=Invoke-RestMethod "$base/api/close" -NoProxy -Method Post -Headers @{'X-EcoScan'=$Matches[1]}
 if(-not $resp.closed -or -not $proc.WaitForExit(25000) -or (Test-Path $state)){throw 'Error al cerrar'}
} else {throw 'Página inválida'}
[ordered]@{desktop=$true;start_menu=$true;loaded_from_install=$names;path='Windows + System32';ready=$true;closed=$true} | ConvertTo-Json | Set-Content $dest
Get-Content $dest
