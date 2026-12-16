[Setup]
AppId=EcoScanAI2026
AppName=EcoScan AI
AppVersion=1.0.1
AppPublisher=Alex Yujans Lopinta Soel
VersionInfoVersion=1.0.1.0
VersionInfoDescription=Instalador de EcoScan AI
DefaultDirName={localappdata}\Programs\EcoScan AI
DefaultGroupName=EcoScan AI
DisableProgramGroupPage=yes
DisableDirPage=no
DisableWelcomePage=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0
OutputDir=..\release
OutputBaseFilename=EcoScan_AI_Setup
SetupIconFile=..\static\EcoScan.ico
UninstallDisplayIcon={app}\EcoScan_AI.exe
WizardStyle=modern
WizardImageFile=..\build\wizard328.bmp
WizardSmallImageFile=..\build\wizard110.bmp
WizardImageStretch=yes
Compression=lzma2/fast
SolidCompression=yes
AppMutex=Local\EcoScanAI_10
CloseApplications=no
UsePreviousAppDir=no

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Messages]
WelcomeLabel1=Instalación de EcoScan AI
WelcomeLabel2=Clasifica dispositivos y componentes electrónicos en tu equipo.%n%nEl asistente instalará EcoScan AI 1.0.1 y los dos modelos de inteligencia artificial. No necesitas conexión a Internet.

[Files]
Source: "..\build\tools\vc_latest.exe"; DestDir: "{tmp}"; Flags: dontcopy
Source: "..\dist\EcoScan_AI\*"; DestDir: "{app}"; Excludes: "*.pyi,*.h"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userdesktop}\EcoScan AI"; Filename: "{app}\EcoScan_AI.exe"; WorkingDir: "{app}"
Name: "{group}\EcoScan AI"; Filename: "{app}\EcoScan_AI.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\EcoScan_AI.exe"; Description: "Abrir EcoScan AI"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{localappdata}\EcoScanAI\port.txt"
Type: files; Name: "{localappdata}\EcoScanAI\inicio.log"
Type: files; Name: "{localappdata}\EcoScanAI\keras\keras.json"
Type: dirifempty; Name: "{localappdata}\EcoScanAI\keras"
Type: dirifempty; Name: "{localappdata}\EcoScanAI"

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
  Minor: Cardinal;
begin
  Result := '';
  if RegQueryDWordValue(HKLM64, 'SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64', 'Minor', Minor)
     and (Minor >= 51) and FileExists(ExpandConstant('{sys}\msvcp140.dll'))
     and FileExists(ExpandConstant('{sys}\vcruntime140_threads.dll')) then
  begin
    Log('VC++ x64 disponible.');
    exit;
  end;
  ExtractTemporaryFile('vc_latest.exe');
  if not ShellExec('runas', ExpandConstant('{tmp}\vc_latest.exe'), '/install /passive /norestart', '', SW_SHOW, ewWaitUntilTerminated, Code) then
    Result := 'Windows necesita autorización para instalar Microsoft Visual C++ x64 incluido. Vuelve a intentarlo.'
  else if Code = 3010 then NeedsRestart := True
  else if Code <> 0 then
    Result := 'No se pudo instalar Microsoft Visual C++ x64. Código ' + IntToStr(Code) + '.';
end;

