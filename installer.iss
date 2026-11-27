#define AppName      "Nidhi Flow"
#define AppVersion   "1.0.0"
#define AppPublisher "Nidhi Flow"
#define AppURL       "https://nidhiflow.netlify.app"
#define AppExeName   "NidhiFlow.exe"
#define AppDesc      "Voice-to-text dictation for Windows"

[Setup]
AppId={{F3A2B1C4-8E5D-4F6A-9B2C-1D3E7F8A0B4C}}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
AllowNoIcons=no
LicenseFile=LICENSE.txt
OutputDir=installer_output
OutputBaseFilename=NidhiFlow-Setup
SetupIconFile=NidhiFlow.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
WizardSmallImageFile=NidhiFlow.ico
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName}
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"
Name: "startmenuicon"; Description: "Create a &Start Menu shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "dist\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "NidhiFlow.ico";      DestDir: "{app}"; Flags: ignoreversion
; config.json is NOT bundled here — it's downloaded per-user from the web dashboard

[Icons]
; Desktop shortcut
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\NidhiFlow.ico"; Tasks: desktopicon; Comment: "Voice dictation — hold hotkey and speak"

; Start Menu shortcut
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\NidhiFlow.ico"; Tasks: startmenuicon; Comment: "Voice dictation — hold hotkey and speak"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"

[Run]
; After install — remind user to drop config.json
Filename: "{app}\{#AppExeName}"; Description: "Launch {#AppName} now"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Messages]
WelcomeLabel1=Welcome to the {#AppName} Setup Wizard
WelcomeLabel2=This will install {#AppName} {#AppVersion} on your computer.%n%nNidhi Flow lets you dictate text anywhere on your PC — hold a hotkey, speak, release.%n%nClick Next to continue.
FinishedHeadingLabel=Setup complete!
FinishedLabel=Nidhi Flow has been installed.%n%nDrop your config.json (downloaded from your dashboard) into:%n%n  {app}%n%nThen launch the app from your desktop shortcut.
