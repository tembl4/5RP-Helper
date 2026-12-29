[Setup]
AppName=GTA 5 RP Helper
AppVersion=1.0
DefaultDirName={autopf}\GTA5 RP Helper
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir=installer_out
OutputBaseFilename=GTA5_RP_Helper_Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\GTA5_RP_Helper.exe

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"

[Files]
Source: "dist\GTA5_RP_Helper.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autodesktop}\GTA 5 RP Helper"; Filename: "{app}\GTA5_RP_Helper.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\GTA5_RP_Helper.exe"; Description: "Запустить GTA 5 RP Helper"; Flags: nowait postinstall skipifsilent shellexec