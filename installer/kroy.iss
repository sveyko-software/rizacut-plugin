; Kroy installer (Inno Setup 6). Per-user: no administrator rights needed.
; Installs the extension into %APPDATA%\inkscape\extensions\kroy.
; If Inkscape 1.x is not installed, it installs NOTHING: it explains and exits.
;
; Build:  ISCC.exe /DAppVersion=0.2.0 installer\kroy.iss
; Output: dist\Kroy-Setup-<version>.exe

#ifndef AppVersion
  #define AppVersion "0.0.0-dev"
#endif
#define AppName "Kroy"
#define SrcRoot ".."

[Setup]
AppId={{6F1C3B52-9E4A-4C7B-A1D5-3B8E2F0C7A41}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Kroy contributors
AppPublisherURL=https://github.com/vsveyko/cutter-plugin
DefaultDirName={userappdata}\inkscape\extensions\kroy
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
OutputDir={#SrcRoot}\dist
OutputBaseFilename=Kroy-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName={#AppName} - Inkscape extension for Silhouette cutters
UsedUserAreasWarning=no
ShowLanguageDialog=auto

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "ukrainian"; MessagesFile: "compiler:Languages\Ukrainian.isl"

[CustomMessages]
english.InkscapeMissing=Inkscape was not found on this computer, so nothing was installed.%n%nKroy is an Inkscape extension. Install Inkscape 1.2 or newer from inkscape.org, then run this installer again.%n%nOpen the Inkscape download page now?
ukrainian.InkscapeMissing=Inkscape на цьому комп'ютері не знайдено, тому нічого не встановлено.%n%nKroy — це розширення для Inkscape. Встановіть Inkscape 1.2 або новіший з inkscape.org і запустіть цей інсталятор ще раз.%n%nВідкрити сторінку завантаження Inkscape зараз?
english.InkscapeFound=Inkscape found: %1
ukrainian.InkscapeFound=Знайдено Inkscape: %1
english.DriverWarning=The cutter (%1) uses the "%2" driver, probably installed by Zadig for another program. Kroy needs the standard Windows driver "USB Printing Support".%n%nTo fix it: open Device Manager, right-click the cutter, choose Update driver > Browse my computer > Let me pick from a list, and select "USB Printing Support".%n%nKroy is installed anyway; it will find the cutter after the fix.
ukrainian.DriverWarning=Плотер (%1) використовує драйвер "%2", імовірно встановлений програмою Zadig для іншої програми. Kroy потребує стандартного драйвера Windows "USB Printing Support" ("Підтримка USB-принтера").%n%nЯк виправити: відкрийте Диспетчер пристроїв, клацніть плотер правою кнопкою, виберіть Оновити драйвер > Знайти драйвери на цьому комп'ютері > Вибрати драйвер зі списку і виберіть "USB Printing Support".%n%nKroy все одно встановлено; після виправлення він знайде плотер.
english.FinishText=Kroy is installed.%n%nRestart Inkscape, then open Extensions > Kroy > Send to Cutter.%n%nClose Silhouette Studio while cutting from Inkscape.
ukrainian.FinishText=Kroy встановлено.%n%nПерезапустіть Inkscape і відкрийте Розширення > Kroy > Надіслати на плотер.%n%nПід час різання з Inkscape тримайте Silhouette Studio закритою.

[InstallDelete]
; Remove files of an earlier version (or a developer copy) first.
Type: filesandordirs; Name: "{app}\cutter_engine"
Type: filesandordirs; Name: "{app}\locale"
Type: files; Name: "{app}\*.py"
Type: files; Name: "{app}\*.inx"

[Files]
Source: "{#SrcRoot}\extension\*.inx"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SrcRoot}\extension\*.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SrcRoot}\extension\locale\*"; DestDir: "{app}\locale"; Flags: ignoreversion recursesubdirs
Source: "{#SrcRoot}\cutter_engine\*.py"; DestDir: "{app}\cutter_engine"; Flags: ignoreversion
Source: "{#SrcRoot}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[UninstallDelete]
Type: filesandordirs; Name: "{app}\cutter_engine\__pycache__"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: dirifempty; Name: "{app}"

[Code]
var
  InkscapeRoot: String;

function IsInkscapeRoot(Root: String): Boolean;
begin
  Root := RemoveBackslashUnlessRoot(RemoveQuotes(Trim(Root)));
  { Inkscape 1.x ships its own Python in bin\, which the extension needs. }
  Result := (Root <> '') and FileExists(AddBackslash(Root) + 'bin\inkscape.exe')
            and FileExists(AddBackslash(Root) + 'bin\python.exe');
end;

function TryRoot(Root: String): Boolean;
begin
  Result := False;
  if (InkscapeRoot = '') and IsInkscapeRoot(Root) then
  begin
    InkscapeRoot := RemoveBackslashUnlessRoot(RemoveQuotes(Trim(Root)));
    Result := True;
  end;
end;

{ "C:\Inkscape\bin\inkscape.exe,0" -> "C:\Inkscape" }
function RootFromExe(Value: String): String;
var
  P: Integer;
begin
  Value := Trim(Value);
  P := Pos(',', Value);
  if P > 0 then
    Value := Copy(Value, 1, P - 1);
  Value := RemoveQuotes(Value);
  Result := ExtractFileDir(ExtractFileDir(Value));
end;

procedure SearchUninstallKeys(RootKey: Integer; KeyPath: String);
var
  Names: TArrayOfString;
  I: Integer;
  Sub, Display, Value: String;
begin
  if not RegGetSubkeyNames(RootKey, KeyPath, Names) then
    exit;
  for I := 0 to GetArrayLength(Names) - 1 do
  begin
    Sub := KeyPath + '\' + Names[I];
    if RegQueryStringValue(RootKey, Sub, 'DisplayName', Display) and
       (Pos('inkscape', Lowercase(Display)) = 1) then
    begin
      if RegQueryStringValue(RootKey, Sub, 'InstallLocation', Value) then
        TryRoot(Value);
      if RegQueryStringValue(RootKey, Sub, 'DisplayIcon', Value) then
        TryRoot(RootFromExe(Value));
    end;
  end;
end;

function FindInkscape(): Boolean;
var
  Value: String;
  D: Integer;
const
  Uninst = 'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall';
  AppPath = 'SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\inkscape.exe';
begin
  InkscapeRoot := '';
  if IsWin64 then
    SearchUninstallKeys(HKLM64, Uninst);
  SearchUninstallKeys(HKLM32, Uninst);
  SearchUninstallKeys(HKCU, Uninst);
  if RegQueryStringValue(HKLM, AppPath, '', Value) then TryRoot(RootFromExe(Value));
  if RegQueryStringValue(HKCU, AppPath, '', Value) then TryRoot(RootFromExe(Value));
  { Last resort: "Program Files\Inkscape" on every drive, not only C:. }
  for D := Ord('C') to Ord('Z') do
  begin
    TryRoot(Chr(D) + ':\Program Files\Inkscape');
    TryRoot(Chr(D) + ':\Program Files (x86)\Inkscape');
  end;
  Result := InkscapeRoot <> '';
end;

function InitializeSetup(): Boolean;
var
  ErrorCode: Integer;
begin
  Result := FindInkscape();
  if not Result then
  begin
    if SuppressibleMsgBox(CustomMessage('InkscapeMissing'), mbError, MB_YESNO, IDNO) = IDYES then
      ShellExecAsOriginalUser('open', 'https://inkscape.org/release/', '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
  end
  else
    Log(FmtMessage(CustomMessage('InkscapeFound'), [InkscapeRoot]));
end;

{ Warn when Zadig replaced the cutter's driver (libusb0 / WinUSB / libusbK). }
procedure CheckCutterDriver();
var
  Pids, Instances: TArrayOfString;
  I, J: Integer;
  Key, Service, Device: String;
begin
  SetArrayLength(Pids, 2);
  Pids[0] := '113A'; { Portrait 3 }
  Pids[1] := '113F'; { Portrait 4 }
  for I := 0 to GetArrayLength(Pids) - 1 do
  begin
    Key := 'SYSTEM\CurrentControlSet\Enum\USB\VID_0B4D&PID_' + Pids[I];
    if RegGetSubkeyNames(HKLM, Key, Instances) then
      for J := 0 to GetArrayLength(Instances) - 1 do
        if RegQueryStringValue(HKLM, Key + '\' + Instances[J], 'Service', Service) and
           (CompareText(Service, 'usbprint') <> 0) and (Service <> '') then
        begin
          Device := 'VID_0B4D&PID_' + Pids[I];
          SuppressibleMsgBox(FmtMessage(CustomMessage('DriverWarning'), [Device, Service]),
            mbInformation, MB_OK, IDOK);
          exit;
        end;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
    CheckCutterDriver();
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then
    WizardForm.FinishedLabel.Caption := CustomMessage('FinishText');
end;
