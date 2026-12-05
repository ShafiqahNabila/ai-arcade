; Inno Setup script for the AI Arcade Player build (Windows).
; Built by packaging/build.py:  ISCC /DAppVersion=1.0.0 packaging\windows\arcade.iss

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{6F2C1E0B-8A4D-4C7B-9E51-3A1C0DE0A001}
AppName=AI Arcade
AppVersion={#AppVersion}
AppPublisher=AI Arcade student project
DefaultDirName={localappdata}\AIArcade
DefaultGroupName=AI Arcade
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=AIArcade-Setup-{#AppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=AI Arcade

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"

[InstallDelete]
; An update replaces the program files. The player's data and settings live in %APPDATA%\AIArcade and are kept.
Type: filesandordirs; Name: "{app}\svc"
Type: filesandordirs; Name: "{app}\web"
Type: filesandordirs; Name: "{app}\launcher"

[Files]
Source: "..\..\dist\AIArcade\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\AI Arcade"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\launcher\launcher.py"""; WorkingDir: "{app}"
Name: "{autodesktop}\AI Arcade"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\launcher\launcher.py"""; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\launcher\launcher.py"""; WorkingDir: "{app}"; Description: "Start AI Arcade now"; Flags: postinstall nowait skipifsilent
