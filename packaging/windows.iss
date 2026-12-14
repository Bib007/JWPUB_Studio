#ifndef Target
  #define Target "x64"
#endif
#ifndef AppVersion
  #define AppVersion "0.1.1"
#endif
[Setup]
AppId={{E43C9645-D0FD-4E1D-9F7C-0486018DC4F4}
AppName=JWPUB Studio
AppVersion={#AppVersion}
AppPublisher=JWPUB Studio
AppPublisherURL=https://github.com/Bib007/JWPUB_Studio
DefaultDirName={localappdata}\Programs\JWPUB Studio
DefaultGroupName=JWPUB Studio
PrivilegesRequired=lowest
ArchitecturesAllowed={#Target}
ArchitecturesInstallIn64BitMode={#Target}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=JWPUB-Studio-Windows-{#Target}-Setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\JWPUB-Studio.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "danish"; MessagesFile: "compiler:Languages\Danish.isl"
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
[Files]
Source: "..\dist\JWPUB-Studio.exe"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\JWPUB Studio"; Filename: "{app}\JWPUB-Studio.exe"
Name: "{userdesktop}\JWPUB Studio"; Filename: "{app}\JWPUB-Studio.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\JWPUB-Studio.exe"; Description: "{cm:LaunchProgram,JWPUB Studio}"; Flags: nowait postinstall skipifsilent
