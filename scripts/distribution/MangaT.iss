#define AppName "MangaT"

[Setup]
AppId={{57F6CF9C-5781-4186-A0FA-FED772B47A58}
AppName={#AppName}
AppVersion={#PackageVersion}
AppPublisher=MangaT
AppPublisherURL=https://github.com/TaiThanDen/MangaT
DefaultDirName={localappdata}\Programs\MangaT
DefaultGroupName=MangaT
DisableProgramGroupPage=yes
OutputDir={#OutputPath}
OutputBaseFilename=MangaT-Setup-x64
SetupIconFile={#BundleDir}\runtime\desktop_qt_ui\ui\icons\icon.ico
UninstallDisplayIcon={app}\MangaT.exe
LicenseFile={#BundleDir}\runtime\LICENSE.txt
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.22000
Compression=lzma2/fast
SolidCompression=yes

[Tasks]
Name: "desktopicon"; Description: "Create a MangaT desktop shortcut"

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\MangaT"; Filename: "{app}\MangaT.exe"; WorkingDir: "{app}"; AppUserModelID: "com.mangat.MangaT"
Name: "{userdesktop}\MangaT"; Filename: "{app}\MangaT.exe"; WorkingDir: "{app}"; AppUserModelID: "com.mangat.MangaT"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Google\Chrome\NativeMessagingHosts\com.mangat.library"; ValueType: string; ValueData: "{app}\com.mangat.library.json"; Flags: uninsdeletevalue uninsdeletekeyifempty

[Run]
Filename: "{app}\MangaT.exe"; Description: "Open MangaT"; Flags: nowait postinstall skipifsilent
