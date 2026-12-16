$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$dir=Join-Path $root 'build\instalada'
$uninstaller=Join-Path $dir 'unins000.exe'
$reg='HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\EcoScanAI2026_is1'
$entry=Get-ItemProperty $reg
if($entry.UninstallString.Trim('"') -ne $uninstaller -or (Test-Path "$env:LOCALAPPDATA\EcoScanAI\port.txt")){throw 'Solo se permite desinstalar la copia temporal cerrada'}
$p=Start-Process -FilePath $uninstaller -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru -WindowStyle Hidden
Start-Sleep 2
$desk=Join-Path ([Environment]::GetFolderPath('Desktop')) 'EcoScan AI.lnk'
$menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'EcoScan AI\EcoScan AI.lnk'
if($p.ExitCode -ne 0 -or (Test-Path $dir) -or (Test-Path $reg) -or (Test-Path $desk) -or (Test-Path $menu)){throw 'Desinstalación incompleta'}
[ordered]@{exit=$p.ExitCode;removed_install=$true;removed_desktop=$true;removed_start_menu=$true;removed_registry=$true} | ConvertTo-Json | Set-Content "$root\evidencias\pruebas\desinstalacion.json"
Get-Content "$root\evidencias\pruebas\desinstalacion.json"
