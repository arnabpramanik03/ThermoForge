
#define MyAppName "ThermoForge Engineering Analysis Studio"
#define MyAppVersion "1.0.0-rc2"
#define MyAppPublisher "Arnab Pramanik"
#define MyAppURL "https://github.com/arnabpramanik03/ThermoForge"
#define MyAppExeName "ThermoForge.exe"

[Setup]
AppId={{A7D82B51-4C36-49F8-9B20-72E6C1D40583}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

DefaultDirName={localappdata}\Programs\ThermoForge
DefaultGroupName=ThermoForge
DisableProgramGroupPage=yes
PrivilegesRequired=lowest

LicenseFile=D:\ThermoForge\LICENSE
SetupIconFile=D:\ThermoForge\assets\ThermoForge.ico

OutputDir=D:\ThermoForge\installer
OutputBaseFilename=ThermoForge_v1.0.0_RC2_Setup

Compression=lzma2
SolidCompression=yes
WizardStyle=modern

UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}

VersionInfoVersion=1.0.0.2
VersionInfoCompany=Arnab Pramanik
VersionInfoDescription=ThermoForge Windows Installer
VersionInfoCopyright=Copyright (c) 2026 Arnab Pramanik
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion=1.0.0.2

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "D:\ThermoForge\dist_refined\ThermoForge\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ThermoForge"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{group}\Uninstall ThermoForge"; Filename: "{uninstallexe}"
Name: "{autodesktop}\ThermoForge"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon
