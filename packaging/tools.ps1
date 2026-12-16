$ErrorActionPreference='Stop'
$tools=Join-Path (Split-Path $PSScriptRoot) 'build\tools'
New-Item -ItemType Directory -Force -Path $tools | Out-Null
function Get-EcoScanBuildTool($name,$url,$hash,$publisher){
 $path=Join-Path $tools $name
 if(-not(Test-Path -LiteralPath $path)) { Invoke-WebRequest -UseBasicParsing $url -OutFile $path }
 $sig=Get-AuthenticodeSignature $path
 if((Get-FileHash $path).Hash -ne $hash -or $sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch $publisher){throw "Comprueba el editor y el SHA256 de $name antes de actualizar la version fijada."}
}
Get-EcoScanBuildTool 'vc_latest.exe' 'https://aka.ms/vc14/vc_redist.x64.exe' '7ACA0477C32519E54D888102ECF02495C8C05F83D61858A73BF75958DDC29835' 'Microsoft Corporation'
Get-EcoScanBuildTool 'inno.exe' 'https://github.com/jrsoftware/issrc/releases/download/is-6_7_4/innosetup-6.7.4.exe' 'A549929319F9120716677C685535CA4671E4B937B5FDC87E2585F32D8EB30E8C' 'Pyrsys B.V.'
if(-not(Test-Path "$tools\Inno\ISCC.exe")){
 $p=Start-Process -FilePath "$tools\inno.exe" -WindowStyle Hidden -ArgumentList ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /NOICONS /TASKS="" /DIR="'+$tools+'\Inno"') -Wait -PassThru
 if($p.ExitCode -ne 0){throw 'Fallo Inno Setup'}
}
