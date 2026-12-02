[Setup]
AppId=LinguaTR.Desktop9
AppName=LinguaTR 9
AppVersion=9.0 Beta
DefaultDirName={localappdata}\Programs\LinguaTR9
DefaultGroupName=LinguaTR 9
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=LinguaTR_9.0_Windows_Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\LinguaTR.exe
CloseApplications=yes
[Files]
Source: "..\dist\LinguaTR\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\LinguaTR 9"; Filename: "{app}\LinguaTR.exe"
[Run]
Filename: "{app}\LinguaTR.exe"; Description: "LinguaTR'yi başlat"; Flags: nowait postinstall skipifsilent
