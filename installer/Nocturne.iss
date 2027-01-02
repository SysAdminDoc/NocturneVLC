; Nocturne for VLC: a per-user installer that copies the skin into VLC and switches VLC to it, and
; adds the Nocturne engine (VLC's skin engine with Windows fixes, see engine/README.md) through the
; VLC_PLUGIN_PATH user environment variable. Build it with tools/release.py, which builds the skins,
; the engine and the wizard art first and passes AppVersion, Dist, Art and Engine here, plus EngineArm64 (the
; ARM64 engine's build folder) when it built one. Without EngineArm64, an ARM64 VLC gets VLC's own skin engine.
;
; Command line (besides Inno's own /SILENT, /VERYSILENT, /LOG=...):
;   /SIZE=125        skin size in percent (100, 125, 150, 175, 200, 225, 250 or 300); default: this display's scale
;   /COLORS=light    dark, light or black (true black); default: the last install's, else dark
;   /VLCDIR=<folder> VLC's settings folder; default: %APPDATA%\vlc (a portable VLC keeps its own)
;   /MODE=engine     just the engine, keeping VLC's current skin (full: skin and engine); default: the last
;                    install's, else full. A VLC the engine can't load gets the full install, except when
;                    engine only was asked for (/MODE=engine, or a silent run after an engine-only install):
;                    then Setup stops and changes nothing.

#ifndef AppVersion
  #error Build this with tools/release.py, which passes /DAppVersion=...
#endif
#if Ver < EncodeVer(6, 7, 0)
  #error Needs Inno Setup 6.7.0 or newer, the first with the RedirectionGuard setting
#endif
#ifndef Dist
  #define Dist "..\dist"
#endif
#ifndef Art
  #define Art Dist + "\installer-art"
#endif
#ifndef Engine
  #define Engine "..\build\engine\out"
#endif

[Setup]
AppId={{016BC815-7010-4FFA-8142-5513B6E0328F}
AppName=Nocturne for VLC
AppVersion={#AppVersion}
AppVerName=Nocturne {#AppVersion} for VLC
AppPublisher=SysAdminDoc
AppPublisherURL=https://github.com/SysAdminDoc/NocturneVLC
AppSupportURL=https://github.com/SysAdminDoc/NocturneVLC/issues
AppUpdatesURL=https://github.com/SysAdminDoc/NocturneVLC/releases
AppCopyright=Copyright (c) 2026 SysAdminDoc
VersionInfoVersion={#AppVersion}
VersionInfoProductName=Nocturne
VersionInfoProductVersion={#AppVersion}
VersionInfoDescription=Nocturne for VLC Setup
DefaultDirName={autopf}\NocturneVLC
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
; RedirectionGuard (on by default since Inno 6.7.0) keeps an elevated Setup from following junctions a
; normal user planted. This Setup never asks for admin and refuses to run elevated (ElevatedByUac), and
; every program it starts inherits the guard, so the VLC that "Start VLC" opens couldn't play files
; through the user's own junctions or links (OneDrive Personal Vault is one) until it was restarted.
RedirectionGuard=no
MinVersion=10.0.14393
OutputDir={#Dist}
OutputBaseFilename=NocturneVLC-{#AppVersion}-Setup
SetupIconFile=..\icon.ico
UninstallDisplayIcon={uninstallexe}
UninstallDisplayName=Nocturne for VLC
WizardStyle=modern dark hidebevels includetitlebar
WizardBackColor=#131316
WizardSmallImageBackColor=#131316
WizardImageFile={#Art}\wizard-202.png,{#Art}\wizard-269.png,{#Art}\wizard-336.png,{#Art}\wizard-403.png,{#Art}\wizard-430.png
WizardSmallImageFile={#Art}\small-58.png,{#Art}\small-77.png,{#Art}\small-97.png,{#Art}\small-116.png,{#Art}\small-124.png
Compression=lzma2/max
SolidCompression=yes
CloseApplications=no
ShowLanguageDialog=no
ChangesEnvironment=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
FinishedHeadingLabel=Nocturne is ready
FinishedLabelNoIcons=VLC opens with the Nocturne skin from now on.%n%nTo go back to VLC's own look, uninstall Nocturne for VLC from Settings > Apps.
FinishedLabel=VLC opens with the Nocturne skin from now on.%n%nTo go back to VLC's own look, uninstall Nocturne for VLC from Settings > Apps.

[InstallDelete]
; v0.0.3 credited FreeType under the FTL; the engine takes its GPL 2 option now (FreeType-LICENSE.txt)
Type: files; Name: "{app}\FreeType-FTL.txt"
; skins\Nocturne.vlt from v0.0.4 and earlier goes in [Code] (RemoveLegacySkin), once vlcrc no longer points at it

[Files]
; every size of the chosen colors, so the engine can load the one for the monitor VLC is on
Source: "{#Dist}\Nocturne-100.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-100.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-125.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-125.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-150.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-150.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-175.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-175.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-200.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-200.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-225.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-225.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-250.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-250.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-300.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-300.vlt"; Flags: ignoreversion; Check: ColorsAre('dark')
Source: "{#Dist}\Nocturne-Light-100.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-100.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-125.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-125.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-150.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-150.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-175.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-175.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-200.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-200.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-225.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-225.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-250.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-250.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Light-300.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-300.vlt"; Flags: ignoreversion; Check: ColorsAre('light')
Source: "{#Dist}\Nocturne-Black-100.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-100.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-125.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-125.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-150.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-150.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-175.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-175.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-200.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-200.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-225.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-225.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-250.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-250.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "{#Dist}\Nocturne-Black-300.vlt"; DestDir: "{code:SkinsDir}\Nocturne"; DestName: "Nocturne-300.vlt"; Flags: ignoreversion; Check: ColorsAre('black')
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "..\NOTICE"; DestDir: "{app}"; DestName: "NOTICE.txt"; Flags: ignoreversion
Source: "..\nocturne\fonts\OFL.txt"; DestDir: "{app}"; DestName: "Inter-OFL.txt"; Flags: ignoreversion
Source: "..\nocturne\icons\LICENSE"; DestDir: "{app}"; DestName: "Lucide-LICENSE.txt"; Flags: ignoreversion
Source: "{#Engine}\libnocturne_plugin.dll"; DestDir: "{app}\plugins"; Flags: ignoreversion; Check: EngineFor('x64')
Source: "{#Engine}\licenses\*"; DestDir: "{app}"; Flags: ignoreversion; Check: EngineFor('x64')
#ifdef EngineArm64
Source: "{#EngineArm64}\libnocturne_plugin.dll"; DestDir: "{app}\plugins"; Flags: ignoreversion; Check: EngineFor('arm64')
Source: "{#EngineArm64}\licenses\*"; DestDir: "{app}"; Flags: ignoreversion; Check: EngineFor('arm64')
#endif

[UninstallDelete]
; written by VLC's vlc-cache-gen.exe after install (WritePluginCache), so Inno doesn't track it
Type: files; Name: "{app}\plugins\plugins.dat"

[Registry]
; what to put back on uninstall; the values are written by ApplySkin below
Root: HKCU; Subkey: "Software\NocturneVLC"; Flags: uninsdeletekey

[Run]
Filename: "{code:VlcExe}"; Description: "Start VLC"; Flags: postinstall nowait skipifsilent; Check: HasVlc

[Code]
const
  RegKey = 'Software\NocturneVLC';
  IntfLine = 'intf=skins2,any';
  EnvKey = 'Environment';
  EnvName = 'VLC_PLUGIN_PATH';
  EngineDll = 'libnocturne_plugin.dll';
  { VLC's own dark mode (Preferences > Interface > Enable Dark Mode): Qt's menus and dialogs go dark with
    the Fusion style, and the engine draws the skin's own menus dark to match }
  DarkLine = 'qt-dark-palette=1';
  QtIni = 'vlc-qt-interface.ini';
  QtStyle = 'Fusion';
  NoValue = '<none>';
  SPI_GETWORKAREA = $30;
  { the smallest main window at 100% (MIN_W, MIN_H in nocturne/theme.py) }
  MinWidth = 1016;
  MinHeight = 624;
  { where and how big the main window opens at 100% (the main window in nocturne/theme.py) }
  MainX = 120;
  MainY = 80;
  MainW = 1040;
  MainH = 680;
  TH32CS_SNAPPROCESS = $2;
  INVALID_HANDLE = $FFFFFFFF;
  ProcessEntrySize = 556;

var
  VlcDir: String;
  VlcExePath: String;
  Size: Integer;
  SizePage: TInputOptionWizardPage;
  Colors: String;
  ColorsPage: TInputOptionWizardPage;
  EngineOn: Boolean;
  EngineArch: String;
  { just the engine: no skin files, and VLC's interface, skin and dark mode stay as they are }
  EngineOnly: Boolean;
  { a full install was there before this run, so engine only would take the skin off again }
  WasFull: Boolean;
  { switching to engine only couldn't write VLC's earlier settings back, so they're kept for the next run }
  RestoreFailed: Boolean;
  { engine only was picked, but the engine DLL didn't go in, so nothing of VLC's was changed }
  EngineFailed: Boolean;
  ModePage: TInputOptionWizardPage;
  VlcVersion: String;
  UpdateLink: TNewStaticText;

function GetDpiForSystem: Cardinal;
  external 'GetDpiForSystem@user32.dll stdcall delayload';

function SetEnvironmentVariable(lpName, lpValue: String): BOOL;
  external 'SetEnvironmentVariableW@kernel32.dll stdcall';

{ ---- where things are ---- }

function SkinsDir(Param: String): String;
begin
  Result := VlcDir + '\skins';
end;

function SkinPath: String;
begin
  Result := VlcDir + '\skins\Nocturne\Nocturne-' + IntToStr(Size) + '.vlt';
end;

function ColorsAre(Want: String): Boolean;
begin
  Result := not EngineOnly and (Colors = Want);
end;

function VlcExe(Param: String): String;
begin
  Result := VlcExePath;
end;

function HasVlc: Boolean;
begin
  Result := VlcExePath <> '';
end;

function FindVlcExe: String;
var
  S: String;
begin
  Result := '';
  { a portable VLC keeps its settings in a folder next to vlc.exe }
  S := ExtractFilePath(VlcDir) + 'vlc.exe';
  if FileExists(S) then begin Result := S; Exit; end;
  if IsWin64 and RegQueryStringValue(HKLM64, 'SOFTWARE\VideoLAN\VLC', '', S) and FileExists(S) then
    begin Result := S; Exit; end;
  if RegQueryStringValue(HKLM32, 'SOFTWARE\VideoLAN\VLC', '', S) and FileExists(S) then
    begin Result := S; Exit; end;
  if RegQueryStringValue(HKCU, 'SOFTWARE\VideoLAN\VLC', '', S) and FileExists(S) then
    begin Result := S; Exit; end;
  if IsWin64 then
  begin
    S := ExpandConstant('{commonpf64}\VideoLAN\VLC\vlc.exe');
    if FileExists(S) then begin Result := S; Exit; end;
  end;
  S := ExpandConstant('{commonpf32}\VideoLAN\VLC\vlc.exe');
  if FileExists(S) then Result := S;
end;

{ ---- the engine: an x64 or ARM64 VLC 3 plugin that VLC finds through VLC_PLUGIN_PATH ---- }

{ the engine build for the found VLC, 'x64' or 'arm64' (DetectEngine sets it) }
function EngineFor(Arch: String): Boolean;
begin
  Result := EngineOn and (EngineArch = Arch);
end;

function PluginDir: String;
begin
  Result := ExpandConstant('{app}\plugins');
end;

{ the PE machine type the installed engine DLL must have }
function EngineMachine: Integer;
begin
  if EngineArch = 'arm64' then
    Result := $AA64
  else
    Result := $8664;
end;

{ The machine type in an exe's PE header: $8664 for x64, $14C for 32-bit x86, $AA64 for ARM64,
  0 if unreadable }
function ExeMachine(const FileName: String): Integer;
var
  Raw: AnsiString;
  PeOffset: Integer;
begin
  Result := 0;
  if not LoadStringFromFile(FileName, Raw) or (Length(Raw) < $40) then
    Exit;
  PeOffset := Ord(Raw[$3D]) or (Ord(Raw[$3E]) shl 8) or (Ord(Raw[$3F]) shl 16) or (Ord(Raw[$40]) shl 24);
  if (PeOffset <= 0) or (PeOffset + 6 > Length(Raw)) or (Copy(Raw, PeOffset + 1, 2) <> 'PE') then
    Exit;
  Result := Ord(Raw[PeOffset + 5]) or (Ord(Raw[PeOffset + 6]) shl 8);
end;

{ An x64 VLC 3 gets the x64 engine and an ARM64 one the ARM64 engine, when this Setup carries it. A 32-bit VLC,
  or another major version, can't load either (VLC would fall back to its own skin engine), so it's left out for
  one. With no VLC found the x64 engine goes in for whichever VLC turns up. }
function DetectEngine: Boolean;
var
  Version: String;
  Machine: Integer;
begin
  Result := True;
  EngineArch := 'x64';
  if VlcExePath = '' then
    Exit;
  Machine := ExeMachine(VlcExePath);
#ifdef EngineArm64
  if Machine = $AA64 then
    EngineArch := 'arm64'
  else
#endif
  if (Machine <> 0) and (Machine <> $8664) then
  begin
    Log(Format('This Setup has no Nocturne engine for VLC''s machine type $%.4x, so the engine is left out', [Machine]));
    Result := False;
    Exit;
  end;
  if GetVersionNumbersString(VlcExePath, Version) and (Copy(Version, 1, 2) <> '3.') then
  begin
    Log('VLC ' + Version + ' is not VLC 3, so the Nocturne engine is left out');
    Result := False;
  end
  else if EngineArch = 'arm64' then
    Log('VLC is an ARM64 build, so it gets the ARM64 engine');
end;

{ the found VLC's major version, 0 when there's none or it has no version }
function VlcMajor: Integer;
begin
  Result := StrToIntDef(Copy(VlcVersion, 1, Pos('.', VlcVersion) - 1), 0);
end;

{ the found VLC's version the way VideoLAN writes it: 3.0.23, not 3.0.23.0 }
function VlcShown: String;
var
  I, Dots: Integer;
begin
  Result := VlcVersion;
  Dots := 0;
  for I := 1 to Length(Result) do
    if Result[I] = '.' then
      Dots := Dots + 1;
  if (Dots = 3) and (Copy(Result, Length(Result) - 1, 2) = '.0') then
    SetLength(Result, Length(Result) - 2);
end;

{ VLC 3.0.23 and earlier have the skin archive path traversal and heap overflow VideoLAN fixed in 3.0.24
  (SB-VLC-3024). A 32-bit VLC runs its own skin engine for this skin (the Nocturne engine is x64 and ARM64 only),
  and the rest of an old VLC carries the other fixes it missed, so everyone on one is told to update. }
function VlcTooOld: Boolean;
var
  Found, Fixed: Int64;
begin
  Result := (VlcMajor > 0) and (VlcMajor < 4) and StrToVersion(VlcVersion, Found) and
    StrToVersion('3.0.24.0', Fixed) and (ComparePackedVersion(Found, Fixed) < 0);
end;

{ VLC 4's skin engine draws the skin but plays video in a separate window (nightly f39ad75c, 2026-12-31;
  the 2026-12-30 nightly never finished unpacking it), and the engine is a VLC 3 plugin, so VLC 4 keeps its
  own interface }
function VlcTooNew: Boolean;
begin
  Result := VlcMajor >= 4;
end;

procedure OpenVideoLan(Sender: TObject);
var
  Code: Integer;
begin
  ShellExec('open', 'https://www.videolan.org/vlc/', '', '', SW_SHOWNORMAL, ewNoWait, Code);
end;

function SamePath(const A, B: String): Boolean;
begin
  Result := CompareText(RemoveBackslashUnlessRoot(Trim(A)), RemoveBackslashUnlessRoot(Trim(B))) = 0;
end;

{ A ;-separated path list without Dir; the other entries keep their order }
function WithoutDir(const List, Dir: String): String;
var
  Rest, Item: String;
  P: Integer;
begin
  Result := '';
  Rest := List;
  while Rest <> '' do
  begin
    P := Pos(';', Rest);
    if P > 0 then
    begin
      Item := Copy(Rest, 1, P - 1);
      Rest := Copy(Rest, P + 1, Length(Rest));
    end
    else
    begin
      Item := Rest;
      Rest := '';
    end;
    if (Trim(Item) <> '') and not SamePath(Item, Dir) then
    begin
      if Result <> '' then
        Result := Result + ';';
      Result := Result + Item;
    end;
  end;
end;

procedure AddPluginPath;
var
  Value, NewValue: String;
begin
  if not RegQueryStringValue(HKCU, EnvKey, EnvName, Value) then
    Value := '';
  NewValue := WithoutDir(Value, PluginDir);
  if NewValue <> '' then
    NewValue := NewValue + ';';
  NewValue := NewValue + PluginDir;
  if NewValue = Value then
    Log(EnvName + ' already lists ' + PluginDir)
  else if RegWriteStringValue(HKCU, EnvKey, EnvName, NewValue) then
    Log(EnvName + ' set to ' + NewValue)
  else
    Log('Could not set ' + EnvName);
  { a VLC started from the last page gets Setup's own environment }
  SetEnvironmentVariable(EnvName, NewValue);
end;

procedure RemovePluginPath;
var
  Value, NewValue: String;
begin
  if not RegQueryStringValue(HKCU, EnvKey, EnvName, Value) then
    Exit;
  NewValue := WithoutDir(Value, PluginDir);
  if NewValue = Value then
    Exit;
  if NewValue = '' then
    RegDeleteValue(HKCU, EnvKey, EnvName)
  else
    RegWriteStringValue(HKCU, EnvKey, EnvName, NewValue);
  Log('Took ' + PluginDir + ' out of ' + EnvName);
end;

function IntDistance(A, B: Integer): Integer;
begin
  Result := A - B;
  if Result < 0 then Result := -Result;
end;

{ The sizes the skin is drawn at, in percent: SCALES in nocturne/__init__.py, and the same list as
  matchMonitorScale in the engine. Windows has no 275, so everything goes through this list. }
const
  ScaleCount = 8;

function ScaleAt(Index: Integer): Integer;
begin
  case Index of
    0: Result := 100;
    1: Result := 125;
    2: Result := 150;
    3: Result := 175;
    4: Result := 200;
    5: Result := 225;
    6: Result := 250;
  else
    Result := 300;
  end;
end;

{ -1 for a size there's no skin for }
function ScaleIndex(Scale: Integer): Integer;
var
  I: Integer;
begin
  Result := -1;
  for I := 0 to ScaleCount - 1 do
    if ScaleAt(I) = Scale then
      Result := I;
end;

{ Pick the size nearest the display's scale. }
type
  TWorkRect = record
    Left, Top, Right, Bottom: Integer;
  end;

function SystemParametersInfoRect(Action, Param: Cardinal; var Rect: TWorkRect; WinIni: Cardinal): Boolean;
  external 'SystemParametersInfoW@user32.dll stdcall';

{ The engine shrinks and moves the window to fit on a first run, so only the smallest window has to fit.
  VLC's own skin engine (a 32-bit VLC) opens it at the theme's size and place, so all of that has to. }
function SkinFits(Scale: Integer; const Work: TWorkRect): Boolean;
begin
  if EngineOn then
    Result := ((MinWidth * Scale + 50) div 100 <= Work.Right - Work.Left) and
              ((MinHeight * Scale + 50) div 100 <= Work.Bottom - Work.Top)
  else
    Result := (((MainX + MainW) * Scale + 50) div 100 <= Work.Right) and
              (((MainY + MainH) * Scale + 50) div 100 <= Work.Bottom);
end;

function DetectSize: Integer;
var
  Dpi, Want, I, Pick: Integer;
  Work: TWorkRect;
begin
  Dpi := 96;
  try
    Dpi := GetDpiForSystem;
  except
    Log('GetDpiForSystem is not available: ' + GetExceptionMessage);
  end;
  if Dpi <= 0 then Dpi := 96;
  Want := (Dpi * 100) div 96;
  Pick := 0;
  for I := 1 to ScaleCount - 1 do
    if IntDistance(Want, ScaleAt(I)) < IntDistance(Want, ScaleAt(Pick)) then
      Pick := I;
  { too big for the screen: the next size down on the list }
  if SystemParametersInfoRect(SPI_GETWORKAREA, 0, Work, 0) then
    while (Pick > 0) and not SkinFits(ScaleAt(Pick), Work) do
      Pick := Pick - 1;
  Result := ScaleAt(Pick);
  Log('Display: ' + IntToStr(Dpi) + ' dpi, so the ' + IntToStr(Result) + '% skin');
end;

function SizeFromCommandLine: Integer;
begin
  Result := StrToIntDef(ExpandConstant('{param:SIZE|}'), 0);
  if ScaleIndex(Result) < 0 then
  begin
    if Result <> 0 then
      Log('No ' + IntToStr(Result) + '% skin, so /SIZE is ignored');
    Result := 0;
  end;
end;

{ the colors page's rows, in order }
function ColorName(Index: Integer): String;
begin
  case Index of
    1: Result := 'light';
    2: Result := 'black';
  else
    Result := 'dark';
  end;
end;

function ColorIndex(const Name: String): Integer;
begin
  Result := -1;
  if Name = 'dark' then
    Result := 0
  else if Name = 'light' then
    Result := 1
  else if Name = 'black' then
    Result := 2;
end;

{ /COLORS= first, then the colors the last install used, then dark }
function StartColors: String;
var
  Saved: String;
begin
  Result := Lowercase(ExpandConstant('{param:COLORS|}'));
  if (ColorIndex(Result) < 0) and RegQueryStringValue(HKCU, RegKey, 'Colors', Saved) then
    Result := Lowercase(Saved);
  if ColorIndex(Result) < 0 then
    Result := 'dark';
end;

{ ---- VLC must be closed: it saves its settings on exit and would switch the skin back ---- }

type
  { PROCESSENTRY32W for this 32-bit Setup }
  TProcessEntry = record
    dwSize, cntUsage, th32ProcessID, th32DefaultHeapID, th32ModuleID, cntThreads,
      th32ParentProcessID: Cardinal;
    pcPriClassBase: Integer;
    dwFlags: Cardinal;
    szExeFile: array[0..259] of Char;
  end;

function CreateToolhelp32Snapshot(Flags, ProcessId: Cardinal): Cardinal;
  external 'CreateToolhelp32Snapshot@kernel32.dll stdcall';
function Process32First(Snapshot: Cardinal; var Entry: TProcessEntry): Boolean;
  external 'Process32FirstW@kernel32.dll stdcall';
function Process32Next(Snapshot: Cardinal; var Entry: TProcessEntry): Boolean;
  external 'Process32NextW@kernel32.dll stdcall';
function CloseHandle(Handle: Cardinal): Boolean;
  external 'CloseHandle@kernel32.dll stdcall';

{ Looks through the process list; False when Windows won't give one }
function ProcessListed(const ExeName: String; var Found: Boolean): Boolean;
var
  Snapshot: Cardinal;
  Entry: TProcessEntry;
  Name: String;
  I: Integer;
begin
  Found := False;
  Snapshot := CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
  Result := (Snapshot <> 0) and (Snapshot <> INVALID_HANDLE);
  if not Result then
    Exit;
  Entry.dwSize := ProcessEntrySize;
  Result := Process32First(Snapshot, Entry);
  while Result and not Found do
  begin
    Name := '';
    I := 0;
    while (I <= 259) and (Entry.szExeFile[I] <> #0) do
    begin
      Name := Name + Entry.szExeFile[I];
      I := I + 1;
    end;
    Found := CompareText(Name, ExeName) = 0;
    if not Found and not Process32Next(Snapshot, Entry) then
      Break;
  end;
  CloseHandle(Snapshot);
end;

function VlcRunning: Boolean;
var
  Locator, Service, Found: Variant;
  Listed: Boolean;
begin
  if ProcessListed('vlc.exe', Listed) then
  begin
    Result := Listed;
    Exit;
  end;
  Log('Could not list processes, so asking WMI whether VLC is running');
  Result := False;
  try
    Locator := CreateOleObject('WbemScripting.SWbemLocator');
    Service := Locator.ConnectServer('.', 'root\CIMV2');
    Found := Service.ExecQuery('SELECT ProcessId FROM Win32_Process WHERE Name = ''vlc.exe''');
    Result := Found.Count > 0;
  except
    { without WMI, a skin window still gives VLC away (skins2 windows have their own class) }
    Result := FindWindowByClassName('SkinWindowClass') <> 0;
    Log('Could not ask WMI whether VLC is running (' + GetExceptionMessage + '), so going by its windows');
  end;
end;

function WaitForVlcToClose(const Why: String): Boolean;
begin
  Result := True;
  while VlcRunning do
    if SuppressibleMsgBox('VLC is open. Close VLC, then click Retry.' + #13#10#13#10 + Why,
        mbError, MB_RETRYCANCEL, IDCANCEL) = IDCANCEL then
    begin
      Result := False;
      Exit;
    end;
end;

{ ---- vlcrc, edited in place: line endings, encoding and every other line stay as they are ---- }

function ReadText(const FileName: String; var Text: String): Boolean;
var
  Raw: AnsiString;
begin
  Result := LoadStringFromFile(FileName, Raw);
  if Result then
    Text := Utf8Decode(Raw);
end;

function WriteText(const FileName, Text: String): Boolean;
begin
  Result := SaveStringToFile(FileName, Utf8Encode(Text), False);
end;

function LineBreak(const Text: String): String;
begin
  if Pos(#13#10, Text) > 0 then
    Result := #13#10
  else
    Result := #10;
end;

{ The line VLC goes by for Key: the last one that sets it, or else the first commented-out default.
  Lines end at LF, and a CR before it stays with its line, so a file with mixed line endings
  keeps its other lines. Positions index into LF + Text; Last is where the line's ending starts. }
function FindKey(const Padded, Key: String; var First, Last: Integer): Boolean;
var
  A, P, E, From: Integer;
begin
  P := 0;
  From := 0;
  repeat
    A := Pos(#10 + Key + '=', Copy(Padded, From + 1, Length(Padded)));
    if A > 0 then
    begin
      P := From + A;
      From := P;
    end;
  until A = 0;
  if P = 0 then
    P := Pos(#10 + '#' + Key + '=', Padded);
  Result := P > 0;
  if not Result then
    Exit;
  First := P + 1;
  E := Pos(#10, Copy(Padded, First, Length(Padded)));
  if E = 0 then
    Last := Length(Padded) + 1
  else
    Last := First + E - 1;
  if (Last > First) and (Padded[Last - 1] = #13) then
    Last := Last - 1;
end;

function GetKeyLine(const Text, Key: String): String;
var
  Padded: String;
  First, Last: Integer;
begin
  Result := '';
  Padded := #10 + Text;
  if FindKey(Padded, Key, First, Last) then
    Result := Copy(Padded, First, Last - First);
end;

function SetKeyLine(const Text, Key, Line: String): String;
var
  NL, Padded: String;
  First, Last: Integer;
begin
  { a line Setup adds gets the file's own line ending }
  NL := LineBreak(Text);
  Padded := #10 + Text;
  if FindKey(Padded, Key, First, Last) then
    Padded := Copy(Padded, 1, First - 1) + Line + Copy(Padded, Last, Length(Padded))
  else
  begin
    if Padded[Length(Padded)] <> #10 then
      Padded := Padded + NL;
    Padded := Padded + Line;
  end;
  { VLC drops the last character of every line as its newline, the last line's too }
  if Padded[Length(Padded)] <> #10 then
    Padded := Padded + NL;
  Result := Copy(Padded, 2, Length(Padded));
end;

{ Comments out every line that is exactly Line }
function CommentOutLine(const Text, Line: String): String;
var
  Padded: String;
  N: Integer;
begin
  Padded := #10 + Text + #10;
  repeat
    N := StringChangeEx(Padded, #10 + Line + #10, #10 + '#' + Line + #10, True);
    N := N + StringChangeEx(Padded, #10 + Line + #13#10, #10 + '#' + Line + #13#10, True);
  until N = 0;
  Result := Copy(Padded, 2, Length(Padded) - 2);
end;

{ Puts Line where VLC reads Key, and comments out every other line that is exactly Owned (one Setup
  wrote): with the same setting twice, 0.0.3 edited the first one, which would take over again }
function RestoreKeyLine(const Text, Key, Line, Owned: String): String;
begin
  Result := CommentOutLine(SetKeyLine(Text, Key, '<nocturne-restore>'), Owned);
  StringChangeEx(Result, '<nocturne-restore>', Line, True);
end;

function LineValue(const Line: String): String;
var
  P: Integer;
begin
  Result := '';
  P := Pos('=', Line);
  if P > 0 then
    Result := Copy(Line, P + 1, Length(Line));
end;

{ skins\Nocturne.vlt from 0.0.4 and earlier, or any size in the skins\Nocturne folder }
function PointsAtNocturne(const Line: String): Boolean;
begin
  Result := (Line <> '') and (Copy(Line, 1, 1) <> '#') and
    ((CompareText(ExtractFileName(LineValue(Line)), 'Nocturne.vlt') = 0) or
     (CompareText(ExtractFileName(ExtractFileDir(LineValue(Line))), 'Nocturne') = 0));
end;

{ the engine switches to the size made for the monitor VLC moves to, so any file next to the
  installed one in the skins\Nocturne folder is still Nocturne }
function IsOurSkin(const Value, Skin: String): Boolean;
begin
  Result := (CompareText(Value, Skin) = 0) or
    ((CompareText(ExtractFileName(ExtractFileDir(Skin)), 'Nocturne') = 0) and
     (CompareText(ExtractFileDir(Value), ExtractFileDir(Skin)) = 0));
end;

function RestoreSkin(OwnInterface: Boolean): Boolean; forward;
function RestoreDarkMode: Boolean; forward;

procedure ApplySkin;
var
  RcPath, Backup, Text, Saved, PrevIntf, PrevSkin, OldDir, PrevDark: String;
begin
  { the saved settings belong to the folder Nocturne was set up in; moving to another folder puts that
    one back first, so each gets its own settings again on uninstall }
  if RegQueryStringValue(HKCU, RegKey, 'VlcDir', OldDir) and (CompareText(OldDir, VlcDir) <> 0) then
  begin
    Log('Moving from the VLC settings in ' + OldDir);
    RestoreSkin(False);
    RestoreDarkMode;
    RegDeleteValue(HKCU, RegKey, 'PrevIntf');
    RegDeleteValue(HKCU, RegKey, 'PrevSkin');
    RegDeleteValue(HKCU, RegKey, 'PrevDark');
    RegDeleteValue(HKCU, RegKey, 'PrevQtStyle');
  end;
  RcPath := VlcDir + '\vlcrc';
  Backup := VlcDir + '\vlcrc.before-nocturne';
  Text := '';
  if FileExists(RcPath) then
  begin
    if not ReadText(RcPath, Text) then
    begin
      SuppressibleMsgBox('Setup could not read ' + RcPath + '. The skin is in ' + SkinPath + '; ' +
        'pick it in VLC under Tools > Preferences > Use custom skin.', mbError, MB_OK, IDOK);
      Exit;
    end;
    if not FileExists(Backup) then
      CopyFile(RcPath, Backup, True);
  end;

  { remember what to put back on uninstall; a reinstall keeps the first answer }
  if not RegQueryStringValue(HKCU, RegKey, 'PrevIntf', PrevIntf) then
  begin
    PrevIntf := GetKeyLine(Text, 'intf');
    PrevSkin := GetKeyLine(Text, 'skins2-last');
    if PointsAtNocturne(PrevSkin) then
    begin
      { already on a copy of Nocturne: go by the settings saved before it, if there are any }
      Saved := '';
      if FileExists(Backup) and ReadText(Backup, Saved) then
      begin
        PrevIntf := GetKeyLine(Saved, 'intf');
        PrevSkin := GetKeyLine(Saved, 'skins2-last');
      end;
      if PointsAtNocturne(PrevSkin) or (Saved = '') then
      begin
        PrevIntf := '';
        PrevSkin := '';
      end;
    end;
    RegWriteStringValue(HKCU, RegKey, 'PrevIntf', PrevIntf);
    RegWriteStringValue(HKCU, RegKey, 'PrevSkin', PrevSkin);
  end;
  RegWriteStringValue(HKCU, RegKey, 'VlcDir', VlcDir);
  RegWriteStringValue(HKCU, RegKey, 'Skin', SkinPath);
  RegWriteStringValue(HKCU, RegKey, 'Colors', Colors);
  { dark mode came with 0.0.3, so an upgrade records it separately from the skin settings above }
  if not RegValueExists(HKCU, RegKey, 'PrevDark') then
    RegWriteStringValue(HKCU, RegKey, 'PrevDark', GetKeyLine(Text, 'qt-dark-palette'));
  if not RegValueExists(HKCU, RegKey, 'PrevQtStyle') then
    RegWriteStringValue(HKCU, RegKey, 'PrevQtStyle',
      GetIniString('MainWindow', 'QtStyle', NoValue, VlcDir + '\' + QtIni));

  Text := SetKeyLine(Text, 'intf', IntfLine);
  Text := SetKeyLine(Text, 'skins2-last', 'skins2-last=' + SkinPath);
  if Colors = 'light' then
  begin
    { light menus and dialogs go with the light skin: undo the dark mode an earlier install turned on,
      and leave it alone if it was on before Nocturne }
    if (GetKeyLine(Text, 'qt-dark-palette') = DarkLine) and
       RegQueryStringValue(HKCU, RegKey, 'PrevDark', PrevDark) then
    begin
      if PrevDark = '' then
        PrevDark := '#qt-dark-palette=0';
      Text := SetKeyLine(Text, 'qt-dark-palette', PrevDark);
    end;
  end
  else
    Text := SetKeyLine(Text, 'qt-dark-palette', DarkLine);
  if not SetIniString('MainWindow', 'QtStyle', QtStyle, VlcDir + '\' + QtIni) then
    Log('Could not set the Qt style in ' + VlcDir + '\' + QtIni);
  if WriteText(RcPath, Text) then
    Log('VLC set to use ' + SkinPath + ' in ' + RcPath)
  else
    SuppressibleMsgBox('Setup could not save ' + RcPath + '. The skin is in ' + SkinPath + '; ' +
      'pick it in VLC under Tools > Preferences > Use custom skin.', mbError, MB_OK, IDOK);
end;

{ OwnInterface: VLC opens its own interface even when the one saved before Nocturne was another skin (VLC 4,
  whose skin engine plays video in a window of its own); that skin stays saved as the one to use. False when
  vlcrc couldn't be read or saved, so the settings to put back are still needed. }
function RestoreSkin(OwnInterface: Boolean): Boolean;
var
  Dir, Skin, PrevIntf, PrevSkin, RcPath, Text: String;
begin
  Result := True;
  if not RegQueryStringValue(HKCU, RegKey, 'VlcDir', Dir) or
     not RegQueryStringValue(HKCU, RegKey, 'Skin', Skin) or (Skin = '') then
    Exit;
  RegQueryStringValue(HKCU, RegKey, 'PrevIntf', PrevIntf);
  RegQueryStringValue(HKCU, RegKey, 'PrevSkin', PrevSkin);
  RcPath := Dir + '\vlcrc';
  if not FileExists(RcPath) then
    Exit;
  if not ReadText(RcPath, Text) then
  begin
    Log('Could not read ' + RcPath);
    Result := False;
    Exit;
  end;
  if not IsOurSkin(LineValue(GetKeyLine(Text, 'skins2-last')), Skin) then
  begin
    Log('VLC uses another skin now, so its settings stay as they are');
    Exit;
  end;
  if PrevSkin = '' then
    PrevSkin := '#skins2-last=';
  Text := RestoreKeyLine(Text, 'skins2-last', PrevSkin, 'skins2-last=' + Skin);
  if GetKeyLine(Text, 'intf') = IntfLine then
  begin
    if PrevIntf = '' then
      PrevIntf := '#intf=';
    if OwnInterface and (Pos('skins', Lowercase(LineValue(PrevIntf))) > 0) then
    begin
      Log('VLC used a skin before Nocturne too (' + PrevIntf + '); it opens its own interface instead');
      PrevIntf := '#intf=';
    end;
    Text := RestoreKeyLine(Text, 'intf', PrevIntf, IntfLine);
  end;
  if WriteText(RcPath, Text) then
    Log('Put back VLC''s earlier skin settings in ' + RcPath)
  else
  begin
    Log('Could not save ' + RcPath);
    Result := False;
  end;
end;

{ Dark mode goes back to what it was, unless it was changed since. False when a file couldn't be read or saved. }
function RestoreDarkMode: Boolean;
var
  Dir, PrevDark, PrevStyle, RcPath, Ini, Text: String;
begin
  Result := True;
  if not RegQueryStringValue(HKCU, RegKey, 'VlcDir', Dir) then
    Exit;
  RcPath := Dir + '\vlcrc';
  if RegQueryStringValue(HKCU, RegKey, 'PrevDark', PrevDark) and FileExists(RcPath) then
  begin
    if not ReadText(RcPath, Text) then
    begin
      Log('Could not read ' + RcPath);
      Result := False;
    end
    else if GetKeyLine(Text, 'qt-dark-palette') = DarkLine then
    begin
      if PrevDark = '' then
        PrevDark := '#qt-dark-palette=0';
      if WriteText(RcPath, SetKeyLine(Text, 'qt-dark-palette', PrevDark)) then
        Log('Put back VLC''s dark mode setting')
      else
      begin
        Log('Could not save ' + RcPath);
        Result := False;
      end;
    end;
  end;
  Ini := Dir + '\' + QtIni;
  if RegQueryStringValue(HKCU, RegKey, 'PrevQtStyle', PrevStyle) and
     (GetIniString('MainWindow', 'QtStyle', '', Ini) = QtStyle) then
  begin
    if PrevStyle = NoValue then
    begin
      { DeleteIniEntry reports nothing, so the entry is read back }
      DeleteIniEntry('MainWindow', 'QtStyle', Ini);
      if IniKeyExists('MainWindow', 'QtStyle', Ini) then
      begin
        Log('Could not save ' + Ini);
        Result := False;
        Exit;
      end;
    end
    else if not SetIniString('MainWindow', 'QtStyle', PrevStyle, Ini) then
    begin
      Log('Could not save ' + Ini);
      Result := False;
      Exit;
    end;
    Log('Put back VLC''s interface style');
  end;
end;

{ the eight sizes Setup installs, then the folder if nothing else is in it }
procedure RemoveSkinFiles(const Dir: String);
var
  I: Integer;
begin
  for I := 0 to ScaleCount - 1 do
    DeleteFile(Dir + '\Nocturne-' + IntToStr(ScaleAt(I)) + '.vlt');
  if RemoveDir(Dir) then
    Log('Removed ' + Dir)
  else
    Log('Removed the skin files from ' + Dir + ', and the other files there stay');
end;

{ Engine only: VLC keeps the skin it uses. Coming from a full install, the interface, skin, dark mode and Qt
  style VLC had before Nocturne go back and the saved values go with them, so a later full install records
  them again. If vlcrc or the Qt ini can't be saved, the values stay for the next run or the uninstall. The
  skin's own files go too, once VLC no longer points at them. }
procedure KeepCurrentSkin;
var
  OldDir, Text: String;
  Restored: Boolean;
begin
  if RegValueExists(HKCU, RegKey, 'Skin') then
  begin
    Log('Switching to the engine only, so VLC gets back the settings it had before Nocturne');
    Restored := RestoreSkin(False);
    if not RestoreDarkMode then
      Restored := False;
    if not Restored then
    begin
      { the kept values belong to the VLC folder saved with them, so that folder stays the saved one }
      Log('Some of VLC''s earlier settings could not be put back, so Setup keeps them for the next run');
      RestoreFailed := True;
      Exit;
    end
    else
    begin
      RegDeleteValue(HKCU, RegKey, 'PrevIntf');
      RegDeleteValue(HKCU, RegKey, 'PrevSkin');
      RegDeleteValue(HKCU, RegKey, 'PrevDark');
      RegDeleteValue(HKCU, RegKey, 'PrevQtStyle');
      RegDeleteValue(HKCU, RegKey, 'Skin');
      if RegQueryStringValue(HKCU, RegKey, 'VlcDir', OldDir) and DirExists(OldDir + '\skins\Nocturne') then
      begin
        if FileExists(OldDir + '\vlcrc') and
           (not ReadText(OldDir + '\vlcrc', Text) or PointsAtNocturne(GetKeyLine(Text, 'skins2-last'))) then
          Log('VLC may still open the skin in ' + OldDir + '\skins\Nocturne, so it stays')
        else
          RemoveSkinFiles(OldDir + '\skins\Nocturne');
      end;
    end;
  end
  else
    Log('Engine only: VLC keeps its interface and skin settings');
  RegWriteStringValue(HKCU, RegKey, 'VlcDir', VlcDir);
end;

{ the last install's mode, or /MODE= }
function StartEngineOnly: Boolean;
var
  Mode: String;
begin
  Mode := Lowercase(ExpandConstant('{param:MODE|}'));
  if (Mode = '') and not RegQueryStringValue(HKCU, RegKey, 'Mode', Mode) then
    Mode := 'full';
  Result := Mode = 'engine';
end;

{ ---- running elevated ---- }

function GetCurrentProcess: Cardinal;
  external 'GetCurrentProcess@kernel32.dll stdcall';
function OpenProcessToken(Process, Access: Cardinal; var Token: Cardinal): Boolean;
  external 'OpenProcessToken@advapi32.dll stdcall';
function GetTokenInformation(Token, InfoClass: Cardinal; var Info: Cardinal; Size: Cardinal;
  var Returned: Cardinal): Boolean;
  external 'GetTokenInformation@advapi32.dll stdcall';

{ True for a token UAC elevated: "Run as administrator", or another account's sign-in typed into a UAC
  prompt, which makes HKCU and the AppData folders that account's. An elevated Setup would also follow
  junctions the signed-in user can plant, which RedirectionGuard would have stopped, and it's off here
  (see [Setup]). An account with UAC turned off has no other token to run with, so it isn't refused. }
function ElevatedByUac: Boolean;
var
  Token, ElevationType, Returned: Cardinal;
begin
  Result := False;
  if not IsAdmin then
    Exit;
  if OpenProcessToken(GetCurrentProcess, 8 { TOKEN_QUERY }, Token) then
  begin
    { TokenElevationType (18) is 2, TokenElevationTypeFull, for a UAC-elevated token }
    if GetTokenInformation(Token, 18, ElevationType, 4, Returned) then
      Result := ElevationType = 2;
    CloseHandle(Token);
  end;
  if not Result then
    Log('Running as an administrator without UAC, so the current account is the one set up');
end;

function RefuseElevated(const What: String): Boolean;
begin
  Result := ElevatedByUac;
  if Result then
  begin
    Log(What + ' was started as administrator, so it stops here');
    SuppressibleMsgBox(What + ' was started as administrator, so it would change the administrator''s ' +
      'VLC settings instead of yours. Close this and open it again normally, without Run as administrator. ' +
      'Nocturne installs just for you and never needs admin rights.', mbError, MB_OK, IDOK);
  end;
end;

{ An upgrade keeps the size VLC uses now: the Nocturne-NNN.vlt that vlcrc's skins2-last names in the skin's
  folder (picked by hand, or loaded by the engine for the monitor VLC was on); 0 for none }
function SavedSize: Integer;
var
  Text, Line, Name: String;
begin
  Result := 0;
  if not (FileExists(VlcDir + '\vlcrc') and ReadText(VlcDir + '\vlcrc', Text)) then
    Exit;
  Line := GetKeyLine(Text, 'skins2-last');
  if not PointsAtNocturne(Line) then
    Exit;
  Name := Lowercase(ExtractFileName(LineValue(Line)));
  if (Length(Name) > 13) and (Copy(Name, 1, 9) = 'nocturne-') and (Copy(Name, Length(Name) - 3, 4) = '.vlt') then
    Result := StrToIntDef(Copy(Name, 10, Length(Name) - 13), 0);
  if ScaleIndex(Result) < 0 then
    Result := 0
  else
    Log('Keeping the ' + IntToStr(Result) + '% skin VLC uses now');
end;

{ ---- Setup events ---- }

function InitializeSetup: Boolean;
var
  Saved: String;
begin
  Result := False;
  if RefuseElevated('Setup') then
    Exit;
  VlcDir := ExpandConstant('{param:VLCDIR|}');
  if (VlcDir = '') and RegQueryStringValue(HKCU, RegKey, 'VlcDir', Saved) then
    VlcDir := Saved;
  if VlcDir = '' then
    VlcDir := ExpandConstant('{userappdata}\vlc');
  { /VLCDIR may come with forward slashes; the skin path written to vlcrc is built from this folder }
  StringChangeEx(VlcDir, '/', '\', True);
  VlcDir := RemoveBackslashUnlessRoot(VlcDir);
  VlcExePath := FindVlcExe;
  if (VlcExePath = '') or not GetVersionNumbersString(VlcExePath, VlcVersion) then
    VlcVersion := '';
  EngineOn := DetectEngine;
  { engine only was asked for, but this VLC can't load the engine: installing the skin instead would change
    the settings that were meant to stay. An interactive run after an engine-only install shows the skin's
    pages instead, so the switch is in plain view. }
  if StartEngineOnly and not EngineOn and ((ExpandConstant('{param:MODE|}') <> '') or WizardSilent) then
  begin
    Log('Engine only was asked for, but the engine can''t go in for this VLC, so Setup changes nothing');
    SuppressibleMsgBox('Setup was asked to install just the Nocturne engine, but the VLC it found can''t load ' +
      'it, so nothing was changed. Run Setup with /MODE=full to install the Nocturne skin instead.',
      mbError, MB_OK, IDOK);
    Exit;
  end;
  EngineOnly := EngineOn and StartEngineOnly;
  WasFull := RegValueExists(HKCU, RegKey, 'Skin');
  Size := SizeFromCommandLine;
  if Size = 0 then
    Size := SavedSize;
  if Size = 0 then
    Size := DetectSize;
  Colors := StartColors;
  Log('VLC settings folder: ' + VlcDir + '; VLC: ' + VlcExePath + ' ' + VlcVersion + '; colors: ' + Colors +
    '; engine only: ' + IntToStr(Ord(EngineOnly)));
  Result := True;
end;

procedure ShowInstallButton;
begin
  if EngineOnly then
    WizardForm.NextButton.Caption := SetupMessage(msgButtonInstall)
  else
    WizardForm.NextButton.Caption := SetupMessage(msgButtonNext);
end;

procedure ModeClicked(Sender: TObject);
begin
  EngineOnly := ModePage.SelectedValueIndex = 1;
  ShowInstallButton;
end;

procedure InitializeWizard;
var
  I, Detected, Step: Integer;
  Caption, Notice: String;
begin
  if WasFull then
  begin
    ModePage := CreateInputOptionPage(wpWelcome, 'What to install', 'Pick the Nocturne skin, or just its engine.',
      'The Nocturne engine fixes maximize, menus and tooltips in VLC''s skin engine, for any skin. Just the ' +
      'engine takes the Nocturne skin off and puts back the interface and skin VLC had before it.', True, False);
    ModePage.Add('Nocturne skin and engine');
    ModePage.Add('Just the engine, for the skin VLC had before Nocturne');
  end
  else
  begin
    ModePage := CreateInputOptionPage(wpWelcome, 'What to install', 'Pick the Nocturne skin, or just its engine.',
      'The Nocturne engine fixes maximize, menus and tooltips in VLC''s skin engine, for any skin. With just the ' +
      'engine, VLC keeps the skin it uses now.', True, False);
    ModePage.Add('Nocturne skin and engine');
    ModePage.Add('Just the engine, for the skin VLC uses now');
  end;
  ModePage.SelectedValueIndex := Ord(EngineOnly);
  ModePage.CheckListBox.OnClickCheck := @ModeClicked;

  { after an engine-only install, a VLC that can't load the engine gets the skin's pages, and says why }
  Notice := '';
  if StartEngineOnly and not EngineOn then
    Notice := 'This VLC can''t load the Nocturne engine, so Setup installs the Nocturne skin this time. ' +
      'Click Cancel to keep the skin VLC uses now.' + #13#10#13#10;
  SizePage := CreateInputOptionPage(ModePage.ID, 'Skin size', 'Pick the size that matches your display.',
    Notice + 'Nocturne is drawn separately for each Windows display scale, so text and icons stay sharp. ' +
    'The marked size matches this PC (Settings > System > Display > Scale).', True, False);
  Detected := DetectSize;
  for I := 0 to ScaleCount - 1 do
  begin
    Step := ScaleAt(I);
    Caption := IntToStr(Step) + '%';
    if Step = Detected then
      Caption := Caption + '   (this display)';
    SizePage.Add(Caption);
  end;
  SizePage.SelectedValueIndex := ScaleIndex(Size);

  ColorsPage := CreateInputOptionPage(SizePage.ID, 'Colors', 'Pick the skin''s colors.',
    'Light also turns VLC''s dark mode back off if Nocturne turned it on, so menus and dialogs match.', True, False);
  ColorsPage.Add('Dark');
  ColorsPage.Add('Light');
  ColorsPage.Add('True black (for OLED screens)');
  ColorsPage.SelectedValueIndex := ColorIndex(Colors);
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := ((PageID = ModePage.ID) and not EngineOn) or
    (EngineOnly and ((PageID = SizePage.ID) or (PageID = ColorsPage.ID)));
end;

procedure CurPageChanged(CurPageID: Integer);
var
  Bottom: Integer;
begin
  if CurPageID = ModePage.ID then
    ShowInstallButton;
  if CurPageID = ColorsPage.ID then
    WizardForm.NextButton.Caption := SetupMessage(msgButtonInstall);
  if (CurPageID = wpFinished) and (VlcTooNew or VlcTooOld or EngineOnly) then
  begin
    if EngineOnly then
    begin
      WizardForm.FinishedHeadingLabel.Caption := 'The Nocturne engine is ready';
      if EngineFailed then
      begin
        WizardForm.FinishedHeadingLabel.Caption := 'The Nocturne engine didn''t go in';
        WizardForm.FinishedLabel.Caption := 'Setup couldn''t copy the engine, so VLC was left as it was. Close ' +
          'any program that plays video with VLC and run Setup again.';
      end
      else if WasFull and RestoreFailed then
        WizardForm.FinishedLabel.Caption := 'VLC runs on the Nocturne engine from the next time it starts, but ' +
          'Setup couldn''t save VLC''s settings, so VLC keeps the Nocturne skin for now. Run Setup again to put ' +
          'back the skin VLC had before.' + #13#10#13#10 +
          'To remove the engine, uninstall Nocturne for VLC from Settings > Apps.'
      else if WasFull then
        WizardForm.FinishedLabel.Caption := 'VLC has the interface and skin it had before Nocturne again. ' +
          'Whatever skin it uses runs on the Nocturne engine from the next time it starts.' + #13#10#13#10 +
          'To remove the engine, uninstall Nocturne for VLC from Settings > Apps.'
      else
        WizardForm.FinishedLabel.Caption := 'VLC keeps the skin it uses now and runs it on the Nocturne engine ' +
          'the next time it starts.' + #13#10#13#10 +
          'To remove the engine, uninstall Nocturne for VLC from Settings > Apps.';
      if VlcTooOld then
        WizardForm.FinishedLabel.Caption := WizardForm.FinishedLabel.Caption + #13#10#13#10 + 'VLC ' +
          VlcShown + ' has skin file bugs that VLC 3.0.24 fixed, so please update VLC.'
      else
        WizardForm.FinishedLabel.Caption := WizardForm.FinishedLabel.Caption + #13#10#13#10 +
          SetupMessage(msgClickFinish);
    end
    else if VlcTooNew then
    begin
      WizardForm.FinishedHeadingLabel.Caption := 'Nocturne is installed';
      WizardForm.FinishedLabel.Caption := 'The skin is installed, but VLC ' + VlcShown + ' isn''t ready for it ' +
        'yet. VLC 4''s skin engine plays video in a window of its own, so VLC keeps its own interface for now.' + #13#10#13#10 +
        'To remove the skin, uninstall Nocturne for VLC from Settings > Apps.' + #13#10#13#10 +
        SetupMessage(msgClickFinish);
    end
    else
      { the videolan.org link goes right under this, so the page leaves out "Click Finish to exit Setup." }
      WizardForm.FinishedLabel.Caption := SetupMessage(msgFinishedLabel) + #13#10#13#10 + 'VLC ' + VlcShown +
        ' has skin file bugs that VLC 3.0.24 fixed, so please update VLC.';
    { the new text has its own height, so the controls under it move to match }
    WizardForm.FinishedLabel.AdjustHeight;
    Bottom := WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height;
    if VlcTooOld then
    begin
      if UpdateLink = nil then
      begin
        UpdateLink := TNewStaticText.Create(WizardForm);
        UpdateLink.Parent := WizardForm.FinishedPage;
        UpdateLink.Caption := 'Get the latest VLC at videolan.org';
        UpdateLink.Cursor := crHand;
        UpdateLink.Font.Style := [fsUnderline];
        UpdateLink.OnClick := @OpenVideoLan;
        UpdateLink.Left := WizardForm.FinishedLabel.Left;
      end;
      UpdateLink.Top := Bottom + ScaleY(12);
      Bottom := UpdateLink.Top + UpdateLink.Height;
    end;
    WizardForm.RunList.Top := Bottom + ScaleY(16);
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  if CurPageID = ModePage.ID then
    EngineOnly := ModePage.SelectedValueIndex = 1;
  if CurPageID = SizePage.ID then
    Size := ScaleAt(SizePage.SelectedValueIndex);
  if CurPageID = ColorsPage.ID then
    Colors := ColorName(ColorsPage.SelectedValueIndex);
  Result := True;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Fresh: Integer;
begin
  Result := '';
  if not WaitForVlcToClose('VLC saves its settings when it closes, so it would switch the skin back.') then
  begin
    Result := 'VLC is still open. Close VLC and run Setup again.';
    Exit;
  end;
  { VLC saves the size it had on as it closes, which may be one the engine switched to for another monitor.
    A silent upgrade with no /SIZE= keeps that one; the wizard keeps the size its page showed. }
  if WizardSilent and (SizeFromCommandLine = 0) then
  begin
    Fresh := SavedSize;
    if Fresh > 0 then
      Size := Fresh;
  end;
end;

{ Without a plugins.dat, every 64-bit libVLC 3 program loads each DLL in a VLC_PLUGIN_PATH folder at startup
  to read its description. The found VLC's own cache tool writes one for the engine folder. It tries VLC's own
  plugins folder too, which a per-user Setup can't write, and which is what VLC's installer does anyway. The
  cache names the VLC version, so after a VLC update libVLC ignores it and scans the folder until Setup runs again. }
procedure WritePluginCache;
var
  CacheGen: String;
  Code: Integer;
begin
  DeleteFile(PluginDir + '\plugins.dat');
  if VlcExePath = '' then
  begin
    Log('VLC is not installed, so the engine folder gets no plugin cache yet');
    Exit;
  end;
  CacheGen := ExtractFilePath(VlcExePath) + 'vlc-cache-gen.exe';
  if not FileExists(CacheGen) then
  begin
    Log('No ' + CacheGen + ', so the engine folder gets no plugin cache');
    Exit;
  end;
  WizardForm.StatusLabel.Caption := 'Writing VLC''s plugin cache...';
  if Exec(CacheGen, AddQuotes(PluginDir), PluginDir, SW_HIDE, ewWaitUntilTerminated, Code) then
    Log(Format('vlc-cache-gen exited with %d', [Code]))
  else
    Log('vlc-cache-gen did not start: ' + SysErrorMessage(Code));
  if not FileExists(PluginDir + '\plugins.dat') then
    Log('No plugins.dat was written; VLC scans the engine folder instead');
end;

{ v0.0.4 and earlier copied one size to skins\Nocturne.vlt; all of them live in skins\Nocturne now. It goes
  only once vlcrc points elsewhere: when vlcrc couldn't be saved, VLC would otherwise open a deleted skin. }
procedure RemoveLegacySkin;
var
  Legacy, Text: String;
begin
  Legacy := SkinsDir('') + '\Nocturne.vlt';
  if not FileExists(Legacy) then
    Exit;
  if FileExists(VlcDir + '\vlcrc') and
     (not ReadText(VlcDir + '\vlcrc', Text) or
      (CompareText(LineValue(GetKeyLine(Text, 'skins2-last')), Legacy) = 0)) then
  begin
    Log('VLC may still open ' + Legacy + ', so it stays');
    Exit;
  end;
  if DeleteFile(Legacy) then
    Log('Removed ' + Legacy + ' (the skin lives in ' + SkinsDir('') + '\Nocturne now)')
  else
    Log('Could not remove ' + Legacy);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  OldDir: String;
begin
  if CurStep = ssPostInstall then
  begin
    { the plugin folder goes on VLC's path only with the right build in it (a copy skipped after an error
      leaves none, or an older install's for another machine type). Engine only without it changes none of
      VLC's settings and keeps the last install's mode. }
    if EngineOn and (ExeMachine(PluginDir + '\' + EngineDll) <> EngineMachine) then
    begin
      Log('The engine in ' + PluginDir + ' is missing or not the ' + EngineArch + ' build, so it is left out');
      EngineOn := False;
      EngineFailed := EngineOnly;
    end;
    if VlcTooOld then
      Log('VLC ' + VlcShown + ' is older than 3.0.24, which fixed skin file bugs (VideoLAN SB-VLC-3024); ' +
        'update VLC from https://www.videolan.org/vlc/');
    if VlcTooNew then
    begin
      Log('VLC ' + VlcShown + ' isn''t ready for the skin yet (its skin engine plays video in a separate ' +
        'window), so VLC keeps its own interface; the skin is in ' + SkinPath);
      { an earlier install for VLC 3 may have set the skin in this folder; put VLC's own interface back so
        VLC 4 opens. Nocturne set up in another folder (a VLC 3 next to this VLC 4) stays as it is. }
      if RegQueryStringValue(HKCU, RegKey, 'VlcDir', OldDir) and (CompareText(OldDir, VlcDir) = 0) then
        RestoreSkin(True);
    end
    else if EngineFailed then
      Log('Engine only, but without the engine, so VLC''s skin settings stay as they are')
    else if EngineOnly then
      KeepCurrentSkin
    else
      ApplySkin;
    if EngineOnly and not EngineFailed then
      RegWriteStringValue(HKCU, RegKey, 'Mode', 'engine')
    else if not EngineOnly then
      RegWriteStringValue(HKCU, RegKey, 'Mode', 'full');
    RemoveLegacySkin;
    if EngineOn then
    begin
      AddPluginPath;
      WritePluginCache;
    end
    else
    begin
      { an earlier install may have put the engine in for a VLC that has since changed }
      RemovePluginPath;
      DeleteFile(PluginDir + '\' + EngineDll);
      DeleteFile(PluginDir + '\plugins.dat');
    end;
  end;
end;

{ ---- Uninstall events ---- }

function InitializeUninstall: Boolean;
var
  Mode: String;
begin
  Result := False;
  if RefuseElevated('Uninstall') then
    Exit;
  { engine only whose switch couldn't put VLC's skin back still has VLC pointing at Nocturne }
  if RegQueryStringValue(HKCU, RegKey, 'Mode', Mode) and (Mode = 'engine') and
     not RegValueExists(HKCU, RegKey, 'Skin') then
    Result := WaitForVlcToClose('VLC has the Nocturne engine loaded, so it can''t be removed while VLC runs.')
  else
    Result := WaitForVlcToClose('VLC saves its settings when it closes, so it would keep pointing at Nocturne.');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
  begin
    RestoreSkin(False);
    RestoreDarkMode;
    RemovePluginPath;
  end;
end;
