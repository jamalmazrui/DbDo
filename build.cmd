@echo off
rem ====================================================================
rem build.cmd - build script for DbDo.exe, built on the Homer Development Kit.
rem
rem DbDo compiles against the kit's shared classes in C:\HomerDev\exec\CSharp rather
rem than its own copies of them. What that buys: a fix to Lbc or Say reaches
rem DbDo, EdSharp and FileDir together; the version DbDo was built against is
rem recorded in this log; and the kit's own checks prove those classes still
rem compile before DbDo ever sees them.
rem
rem Compiles two assemblies with the stock .NET Framework compilers:
rem
rem   1. DbDo.dll -- JScript .NET support module, compiled from
rem      DbDo.js by jsc.exe. Used by the Help > Invoke Snippet
rem      feature to run user-written .js snippets against the running
rem      DbDoForm and DbDoManager.
rem
rem   2. DbDo.exe -- the main WinForms application, compiled from
rem      DbDo.cs by csc.exe. The exe calls DbDo.JS.runScript(...)
rem      via reflection (Assembly.LoadFrom + GetType + GetMethod),
rem      so csc.exe does NOT take /reference:DbDo.dll at compile time.
rem      Avoiding the compile-time reference also prevents an assembly-
rem      name collision at load time: the EXE is also named DbDo,
rem      so Assembly.Load("DbDo") would resolve to DbDo.exe instead
rem      of DbDo.dll. We use Assembly.LoadFrom with the full path to
rem      DbDo.dll for an unambiguous load.
rem
rem ---------- Why bare compilers, not MSBuild + NuGet ----------
rem
rem v1.0.42 and v1.0.43 used MSBuild + NuGet to pull in the Roslyn
rem C# scripting package (Microsoft.CodeAnalysis.CSharp.Scripting),
rem which dragged about a dozen transitive DLLs (~25-30 MB) into the
rem DbDo install folder. That worked but was disproportionate to the
rem feature it enabled. v1.0.44 follows EdSharp's model: JScript .NET
rem via jsc.exe. JScript .NET ships with every .NET 4.x install in the
rem v4.0.30319 framework folder; no NuGet package, no shipped DLLs,
rem no binding redirects. The whole scripting subsystem is one ~10 KB
rem DbDo.dll plus the snippet folder.
rem
rem ---------- Compiler search order ----------
rem
rem csc.exe AND jsc.exe both live next to each other under either:
rem   - Visual Studio / Build Tools Roslyn folder (Roslyn-era csc.exe)
rem   - %SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\
rem
rem The Framework folder is present on every Windows install with
rem .NET 4.x, so the build works without Visual Studio. We prefer the
rem Visual Studio csc.exe when available for better diagnostics but
rem always use the Framework jsc.exe (no Roslyn equivalent for JScript).
rem ====================================================================

setlocal enableextensions enabledelayedexpansion

rem THE SCRIPT'S OWN FOLDER, CAPTURED ONCE, BEFORE ANYTHING CHANGES DIRECTORY.
rem
rem %~dp0 is not a constant. When a script is started by its bare name --
rem "build.cmd", which is how scripts\check runs it -- %0 carries no path,
rem and %~dp0 is resolved against the CURRENT directory every time it is used.
rem After the pushd into exec it became C:\DbDo\exec\, so the JScript compile
rem looked for exec\DbDo.js, and fixEncoding was looked for there too and
rem silently never ran. Two failures, one cause.
rem
rem sHere is taken here and every later use names it instead.
pushd "%~dp0"
set "sHere=%CD%\"


rem THE LOG IS NAMED BY FULL PATH. It was relative, so once the build moved into
rem exec\ to compile, every line from the compile went to exec\build.log
rem instead -- and the log beside this script jumped from the compiler check to
rem "Back to", saying nothing about whether DbDo.exe was built at all.
rem EVERY SESSION ITS OWN LOG, IN logs\, named as the program names its own:
rem <App>-<task>-yyyyMMdd-HHmmss.log. An alphabetical sort is then a
rem chronological one, and zipping logs\ gathers everything.
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "sStamp=%%i"
if not exist "!sHere!logs" mkdir "!sHere!logs"
set "log=!sHere!logs\DbDo-build-%sStamp%.log"
rem THE START AND END LINES CARRY AN ISO 8601 TIME (HomerDev 1.43.21), with
rem the UTC offset, from PowerShell rather than %DATE% %TIME%, whose form
rem follows the regional settings; and they name the event and its result as
rem every Homer log does.
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz'"`) do set "sIso=%%i"
> "!log!" echo !sIso! INFO  build start app=DbDo
echo Script directory: !sHere! >> "!log!"
echo Working directory: %CD% >> "!log!"
echo. >> "!log!"

rem ---- check source files ----
if not exist "DbDo.cs"  goto :no_dbdo_cs
if not exist "DbDoMacros.cs"  goto :no_dbdo_cs
if not exist "DbDoLibrary.cs" goto :no_dbdo_cs
if not exist "DbDo.js"  goto :no_dbdo_js
goto :have_sources

:no_dbdo_cs
echo ERROR: DbDo.cs, DbDoMacros.cs or DbDoLibrary.cs not found. >> "!log!"
echo ERROR: DbDo.cs, DbDoMacros.cs or DbDoLibrary.cs not found in script directory.
popd
exit /b 1

:no_dbdo_js
echo ERROR: DbDo.js not found. >> "!log!"
echo ERROR: DbDo.js not found in script directory.
popd
exit /b 1

:have_sources
echo Found: DbDo.cs, DbDoMacros.cs, DbDoLibrary.cs, DbDo.js >> "!log!"
rem THE MACRO FILES' STRAY COPIES GO (15 November 2026). The first macro build did not name DbDoMacros.cs and
rem scripts\auditMacros in RepoFiles.txt, so tidy moved them to notes\other as strays and the next check could not
rem build. RepoFiles.txt names them now; a copy left in notes\other beside the real file is removed here.
for %%F in (DbDoMacros.cs auditMacros.cmd auditMacros.py) do if exist "notes\other\%%F" (
  del /q "notes\other\%%F" && echo Stray copy removed: notes\other\%%F >> "!log!"
)
rem The three commands are one block, so the guard reads as what it is. (cmd
rem already treats the chained commands as the if's consequent; an audit of
rem 8 October 2026 read them as unconditional, and the block settles it.)
if not exist "DbDo.manifest" (
  echo ERROR: DbDo.manifest not found.
  popd
  exit /b 1
)


rem ---- find the Homer Development Kit ----
rem DbDo no longer carries its own copies of the Homer classes. They live in
rem one place, so a fix reaches every app that uses them, and so the version
rem DbDo compiles against is a fact rather than a guess. Looked for in order:
rem the HomerDev environment variable, C:\HomerDev, then this folder.
rem THE NEWEST KIT FOUND IS USED (HomerDev 1.92.5). The HomerDev variable and C:\HomerDev are each considered
rem and the higher version wins; the log names both. Names in cmd ignore case, so the variable is read before
rem homerDev is emptied. Taken first as it stood, the variable named an installed kit at 1.77.6 in Program Files.
set "sKitFromEnv=%HomerDev%"
set "homerDev="
set "sKitVersion="
rem THE DEVELOPMENT KIT WINS A TIE (HomerDev 1.239.0, 15 November 2026): C:\HomerDev is considered first, so when
rem the installed kit the HomerDev variable names has the same version, the build uses the one being developed --
rem whose logs folder can be written, and whose files are the ones just unzipped.
call :considerKit "C:\HomerDev"
call :considerKit "%sKitFromEnv%"
if not defined homerDev if exist "%CD%\exec\CSharp\Lbc.cs" set "homerDev=%CD%"
if not defined homerDev (
  echo ERROR: The Homer Development Kit was not found.
  echo Unzip it into C:\HomerDev, or set the HomerDev environment variable.
  echo ERROR: kit not found >> "!log!"
  popd
  exit /b 1
)
set "homerVer=unknown"
rem READ THE VERSION WITHOUT ITS BYTE ORDER MARK. version.txt is not supposed
rem to carry one, but something wrote one into the kit's on 25 September, and
rem "set /p" reads it as part of the number: [version]'<BOM>1.40.1' cannot be
rem parsed, so a kit that was newer than required was refused as "older". A
rem check on a version number must not depend on an invisible character.
if exist "!homerDev!\version.txt" (
  for /f "usebackq delims=" %%v in (`powershell -NoProfile -Command "(Get-Content -Raw -LiteralPath '!homerDev!\version.txt').Trim([char]0xFEFF, ' ', [char]13, [char]10)"`) do set "homerVer=%%v"
)
echo Kit: !homerDev! version !homerVer! >> "!log!"
echo Kit: !homerDev! version !homerVer!

rem THE KIT MUST BE NEW ENOUGH FOR THE SOURCE. DbDo.cs uses what the kit gives
rem it -- Say.onSpoken, LbcMenuItem, Elevate -- and a kit older than the source
rem fails deep in the compiler with "Say does not contain a definition for
rem onSpoken", which names the symptom and not the cause. So the build says the
rem cause, first. Raise this whenever DbDo starts using something new.
rem 1.64.5: Play Tutorials calls MediaPlayer.playTutorials, which older kits lack;
rem a build against 1.64.4 failed to compile on 8 October 2026 rather than saying so.
rem 1.231.0: the macro recorder compiles the kit's Macro.cs, with its expected-against-actual audit.
rem 1.278.0: Show Columns and Order Records list each group's columns with Lbc's addChoiceButton.
rem 1.297.0: Homer.Log.watchUi logs any freeze of the window with its call stack.
rem 1.298.0: InixCodec.writeValues saves Recent Files in one write instead of about 2,000.
rem 1.299.0: KeyMap.answer says the say-word first, and answerPrecise spells the precise value on a second press.
rem 1.333.0 (30 November 2026): the registry states its format and each database's hash, for the library client.
rem 1.334.0 (30 November 2026): the library measure names changed tables and checks a database opens in any SQLite reader.
rem 1.335.0 (30 November 2026): build_release's library step publishes, as Library.inix's publishing= allows.
rem 1.336.0 (30 November 2026): the registry commit travels as a file, for the WCAG pilot.
rem 1.337.0 (30 November 2026): Library.cs's auditSchema, for Get Database, which also manages the library.
rem 1.339.0 (30 November 2026): the library client hashes before the audit and retries a refused swap.
rem 1.346.0 (1 December 2026): JobPostingReader.fromHtml and StructuredData.pageText, for Add-Job-from-Posting.js.
rem 1.348.0 (1 December 2026): homerWiki, for RadioTrail's station histories.
rem 1.349.0 (1 December 2026): the Office 97 formats are read, never offered as targets.
rem 1.354.0 (1 December 2026): records engine knows DbDo field names; recordFieldFor and isRecordFile.
rem 1.362.0 (2 December 2026): Homer.Timing and ProgressPacer, the kit's one double-press window and paced progress.
rem 1.363.0 (3 December 2026): Search.literal, the current cell as a search, and Hints.inix See lines.
rem 1.370.0 (3 December 2026): homerLaunchWanted, for setup's /nolaunch, which HomerSuite_setup.exe gives.
rem 1.371.0 (3 December 2026): MenuSpeech.watchItem, so menu descriptions are said for the keyboard too.
rem 1.401.0 (5 December 2026): Lbc checks every pattern on OK and lists each failure in one message box.
rem 1.402.0 (5 December 2026): the player plays a YouTube search address as its top match.
rem 1.403.0 (5 December 2026): setup /default restarts through the shell when Exec is refused.
rem 1.450.0 (11 December 2026): ReportTemplate.cs, the report language, and scripts\getNuGet, which fetches Handlebars.Net.
rem 1.451.0 (11 December 2026): MenuSpeech.watchHelp, Shift+F1 on a menu item, in the menu bar and the Context Menu.
rem 1.452.0 (11 December 2026): ReportTemplate.lsProblems, the failed {{js}} expressions Run Report counts, and the
rem   report tidying that keeps hard line breaks and fenced code.
rem 1.456.0 (12 December 2026): Control+F2 opens a pick box, beside F4 and Alt+DownArrow, as Edit Settings picks in every Homer app.
set "kitNeeded=1.470.10"
powershell -NoProfile -Command "if ([version]'!homerVer!' -lt [version]'!kitNeeded!') { exit 1 } else { exit 0 }" >nul 2>&1
if errorlevel 1 (
  echo ERROR: DbDo needs HomerDev !kitNeeded! or later, and C:\HomerDev is !homerVer!. >> "!log!"
  echo.
  echo DbDo needs HomerDev !kitNeeded! or later, and C:\HomerDev is !homerVer!.
  echo Unzip HomerDev.zip into C:\HomerDev, then build again.
  exit /b 1
)
rem THE KIT'S CODE, NOT ONLY ITS NUMBER (5 November 2026). A build at 18:40 on 4 November compiled against a kit
rem whose version.txt said 1.132.0, yet whose Lbc.cs predated LbcMessage: the zip carrying that Lbc.cs was never
rem unzipped, while later zips brought newer version files. 109 compile errors followed instead of one sentence. So
rem the build also confirms the kit's code holds what DbDo calls, and names what is missing, before compiling.
set "kitMissing="
findstr /c:"public static class Delimited" "!homerDev!\exec\CSharp\Lbc.cs" >nul 2>&1 || set "kitMissing=!kitMissing! Delimited (Lbc.cs, kit 1.364.0)"
findstr /c:"public static class MenuSpeech" "!homerDev!\exec\CSharp\Say.cs" >nul 2>&1 || set "kitMissing=!kitMissing! MenuSpeech (Say.cs, kit 1.364.0)"
findstr /c:"public static string literal" "!homerDev!\exec\CSharp\Lbc.cs" >nul 2>&1 || set "kitMissing=!kitMissing! Search.literal (Lbc.cs, kit 1.363.0)"
findstr /c:"public static class Timing" "!homerDev!\exec\CSharp\Say.cs" >nul 2>&1 || set "kitMissing=!kitMissing! Timing (Say.cs, kit 1.362.0)"
findstr /c:"public static class LbcMessage" "!homerDev!\exec\CSharp\Lbc.cs" >nul 2>&1 || set "kitMissing=!kitMissing! LbcMessage (Lbc.cs, kit 1.128.0)"
findstr /c:"public void setPattern(" "!homerDev!\exec\CSharp\Lbc.cs" >nul 2>&1 || set "kitMissing=!kitMissing! setPattern (Lbc.cs, kit 1.127.0)"
findstr /c:"public Func<string> fUnavailable" "!homerDev!\exec\CSharp\KeyMap.cs" >nul 2>&1 || set "kitMissing=!kitMissing! fUnavailable (KeyMap.cs)"
findstr /c:"public static class ColumnTypes" "!homerDev!\exec\CSharp\Schema.cs" >nul 2>&1 || set "kitMissing=!kitMissing! ColumnTypes (Schema.cs, kit 1.138.0)"
findstr /c:"string expect(MacroStep macroStep);" "!homerDev!\exec\CSharp\Macro.cs" >nul 2>&1 || set "kitMissing=!kitMissing! the macro engine's audit (Macro.cs, kit 1.231.0)"
findstr /c:"public static bool drawChart(" "!homerDev!\exec\CSharp\DataReport.cs" >nul 2>&1 || set "kitMissing=!kitMissing! the chart engine (DataReport.cs, kit 1.269.0)"
findstr /c:"public Button addChoiceButton(" "!homerDev!\exec\CSharp\Lbc.cs" >nul 2>&1 || set "kitMissing=!kitMissing! addChoiceButton (Lbc.cs, kit 1.278.0)"
findstr /c:"public sealed class ReportTemplate" "!homerDev!\exec\CSharp\ReportTemplate.cs" >nul 2>&1 || set "kitMissing=!kitMissing! the report language (ReportTemplate.cs, kit 1.450.0)"
findstr /c:"public List<LibraryResult> updateReferences(" "!homerDev!\exec\CSharp\Library.cs" >nul 2>&1 || set "kitMissing=!kitMissing! the Library's reference updates (Library.cs, kit 1.469.39)"
if defined kitMissing (
  echo ERROR: C:\HomerDev says !homerVer! but its code lacks:!kitMissing! >> "!log!"
  echo.
  echo C:\HomerDev says version !homerVer!, but its code lacks what DbDo needs:!kitMissing!.
  echo A HomerDev.zip was probably not unzipped. Unzip the newest HomerDev.zip into C:\HomerDev, then build again.
  exit /b 1
)
echo Kit code check: LbcMessage, setPattern, fUnavailable, ColumnTypes, the macro engine, the chart engine and addChoiceButton present >> "!log!"
rem THE MACRO ENGINE IS PROVED BEFORE DBDO COMPILES IT (15 November 2026). The kit's testMacro compiles Macro.cs at
rem C# 5, the compiler this build uses, records, saves, loads and plays six steps against a pretend view, and compares
rem the row each step was expected to reach with the row it reached; then it proves that a step which claims success
rem without moving is stopped. A failure stops this build, so DbDo never ships an engine that has not passed on this
rem computer. The test keeps its own log, logs\HomerDev-testMacro-<time>.log in the kit, and names it.
echo Macro engine test: python "!homerDev!\scripts\testMacro.py" >> "!log!"
python "!homerDev!\scripts\testMacro.py" >> "!log!" 2>&1
if errorlevel 1 (
  echo ERROR: the kit's macro engine test failed; its log is named above >> "!log!"
  echo.
  echo The kit's macro engine failed its test. See !log! for the test's own log, then fix the kit and build again.
  popd
  exit /b 1
)
echo Macro engine test passed >> "!log!"
rem A RETIRED WALK'S AUDIO GOES (5 November 2026; 27 November 2026, Tutorial 7 became Search a Library): Tutorial 8 became Analyze a Dataset, so the old walk's sound and
rem fingerprint are removed, rather than ship beside the new one.
for %%F in ("!sHere!help\Tutorial_7_More_Templates.inix" "!sHere!help\tutorials\7_More_Templates.mp3" "!sHere!help\tutorials\7_More_Templates.sha256" "!sHere!help\Tutorial_8_Ask_with_SQL.inix" "!sHere!help\tutorials\8_Ask_with_SQL.mp3" "!sHere!help\tutorials\8_Ask_with_SQL.sha256" axeScan.cmd axeScan.py axeWindow.cmd axeWindow.py recordWalk.cmd recordWalk.py) do if exist "%%~F" (
  del /q "%%~F" && echo Retired tutorial file removed: %%~nxF >> "!log!"
)

rem A MODULE MAY NEED ANOTHER MODULE: Mdi.cs uses KeyMap. DbDo keeps its own MDI
rem frame for now, but compiles Mdi.cs (19 October 2026) for the kit's SuiteCommands,
rem the one copy of the commands every Homer app shares: the clipboard family, Say
rem Time and Copy Log. KeyMap was already here for the hotkey document.
set "homerSources="
rem EVERY FILE CONVERSION THROUGH THE KIT (19 October 2026): Conversion chooses the way
rem from exec\conversions.inix, Table reads the formats it needs, and ConversionMedia
rem plugs Media.cs's audio and video conversions into it.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Conversion.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\ConversionMedia.cs""
rem DataReport.cs too (kit 1.269.0, 21 November 2026): Generate Graphics draws its charts with Python through it.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\DataReport.cs""
rem Fts.cs too (kit 1.324.0, 29 November 2026): Design Database's Search index makes a table's full-text index with the
rem same statements as the kit's homerFts, so an index made by either is found and kept by both.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Fts.cs""
rem Names.cs too (kit 1.325.0, 29 November 2026): a typed table name is matched forgivingly at the dot prompt -- case,
rem spaces, hyphens, underscores, singular or plural -- when exactly one table is meant.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Names.cs""
rem ConversionPage.cs too (kit 1.87.1): every web page in the Homer page form, as in every app.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\ConversionPage.cs""
rem ConversionPdf.cs and PdfReader.cs (kit 1.88.0): PDFs read with the kit's own reader, as in every app.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\ConversionPdf.cs" "!homerDev!\exec\CSharp\PdfReader.cs""
rem Voice.cs too (kit 1.84.0): ConversionMedia transcribes speech through Voice.transcribe.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Voice.cs""
rem Quality.cs too (kit 1.92.0): extCheck's rules, which judge every file Conversion makes.
rem ReportTemplate.cs too (kit 1.450.0, 11 December 2026): Run Report's language, Markdown with Handlebars tags.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\ReportTemplate.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Quality.cs""
rem ELEVATE GOES WHEREVER LBC GOES (kit 1.31 and later): Lbc's Help box carries
rem the version section and the F11 update offer, which are Elevate's.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Elevate.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Inix.cs""
rem Library.cs too (kit 1.337.0, 30 November 2026): Get Database installs, updates and removes library
rem databases through the kit's client, and Get Database audits a shared database by the same rules.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Library.cs""
rem StructuredData.cs too (kit 1.345.0, 30 November 2026): the schema.org reader JobTrail will use to fill a job record
rem from a saved posting page; compiled now so the app build proves it alongside the kit's own test.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\StructuredData.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\KeyMap.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\KeyName.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Lbc.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Log.cs""
rem THE MACRO RECORDER (15 November 2026): DbDoMacros.cs plays and records on the kit's engine.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Macro.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Mdi.cs""
rem THE HOMER PLAYER, shared with FileDir since kit 1.51.1: Play Stream hands a
rem record's stream address to it, and mpv does the playing.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Media.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\MediaPlayer.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Mpv.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Ollama.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Paths.cs""
rem PICTURE (kit 1.470.9, 21 December 2026): Image Actions (Alt+I) describes a record's picture with the publisher's
rem words first, then the picture's own, then a local vision model's.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Picture.cs""
rem Schema.cs too (kit 1.94.0): upgrades without loss -- a template's new fields, the edited trigger.
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Schema.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Say.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Table.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Util.cs""
set "homerSources=!homerSources! "!homerDev!\exec\CSharp\Web.cs""
echo Homer modules: !homerSources! >> "!log!"


rem ---- refresh the kit's tools into scripts\ ----
rem
rem ONE SOURCE OF TRUTH. These tools belong to the kit; DbDo keeps a working
rem copy so they are there beside the project, and every build takes the kit's
rem version again. Nothing here is edited in place: a fix made in the kit
rem reaches DbDo on its next build, and a change made here would be overwritten,
rem which is the point.
if not exist "scripts" mkdir "scripts"
rem
rem EVERY SCRIPT THE INSTALLER RUNS IS IN THIS LIST (15 October 2026). installMpv.cmd
rem was missing, so the finish page's mpv box ran a script that was never shipped;
rem installModels.cmd likewise. The kit's check (shipped) now fails a build whose
rem installer runs a script that is not here. Each copy is logged, and a name the
rem kit does not have is logged as missing rather than skipped in silence.
rem recordWalk joined the list on 5 November 2026: DbDo's own older copy kept running, so walks never named
rem the build they walked; now every build brings the kit's. runMacro and testSay joined on 17 November 2026: testSay
rem is the kit's for every app now, and plays its Say commands as a macro script through runMacro. installDataTools joined
rem on 21 November 2026: Generate Graphics offers it when Python or its chart packages are missing. homerFetch and homerFts
rem joined on 25 November 2026: makeBrailleForum fetches with the first and builds its full-text index with the second.
rem recordWalk was back out of the list by 28 November 2026, so the push gate's walk ran an old copy and none of kit
rem 1.313.0's recordWalk fixes reached it; it is in the list again, and the kit's runMacro now prefers the kit's copy.
for %%F in (buildTutorials.cmd buildTutorials.ps1 check.cmd check.py checkTutorial.cmd checkTutorial.py finish.cmd fixEncoding.cmd fixEncoding.py homerFetch.py homerFts.py homerWiki.py installCommon.cmd installDataTools.cmd installModels.cmd installMpv.cmd installOllama.cmd installScreenReaderSupport.cmd kind.cmd kind.py makeTutorials.cmd makeTutorials.py menuCode.py publishLibrary.cmd publishLibrary.py push.cmd recordWalk.cmd recordWalk.py release.cmd release.ps1 runMacro.cmd runMacro.py testSay.cmd testSay.py tidy.cmd tidy.py uiCheck.cmd uiCheck.py unpushed.cmd unpushed.py verifyTutorials.cmd verifyTutorials.py) do (
  if exist "!homerDev!\scripts\%%F" (
    copy /y "!homerDev!\scripts\%%F" scripts\ >nul
    echo Kit script copied: %%F, exit code !ERRORLEVEL! >> "!log!"
  ) else (
    echo WARN kit script not found in !homerDev!\scripts: %%F >> "!log!"
  )
)

rem WHICH STEP WRITES A TEMPLATE (7 December 2026): scripts\watchTemplates hashes the template databases at four points
rem and logs, in logs\DbDo-watchTemplates-<date>.log, any that changed since the last point, naming it. The first point
rem also shows what the previous cycle's tidy, push, release or library step changed after its build ended.
if exist "!sHere!scripts\watchTemplates.py" python "!sHere!scripts\watchTemplates.py" build start >nul 2>&1
rem ---- the templates: RadioTrail made when missing, then every template repaired and checked ----
rem
rem STRAY LOGS COME HOME (12 October 2026). The kit's checkDb wrote its logs in a
rem logs folder beside each database until kit 1.72.2, so templates\RadioTrail\logs
rem gathered two dozen of them, outside the project's logs and against the Homer
rem pattern. Any logs folder inside templates is emptied into logs and removed.
for /d %%D in ("!sHere!templates\*") do if exist "%%D\logs\" (
  move /y "%%D\logs\*" "!sHere!logs\" >> "!log!" 2>&1
  rd "%%D\logs" 2>nul
  echo Moved stray logs from %%D\logs into logs>> "!log!"
)
rem
rem RADIOTRAIL IS BUILT HERE, NEVER KEPT IN GIT. It is DbDo's first-run database
rem and the installer ships it, but the installer takes templates with
rem skipifsourcedoesntexist, so a missing RadioTrail.db once meant an installer
rem without it and no error (audit of 12 October 2026). When it is missing, the
rem catalog is fetched now, into an empty database built from RadioTrail.schema;
rem if that fails, the template check below stops the build.
rem
rem THE CONVENTIONS STEP RAN ONCE PER KIT TOOL. It sat inside the loop above that
rem copies the kit's tools, so every build ran it about twenty-five times. It now
rem runs once.
rem THE DEFS RENAME FIRST (4 November 2026): every template's lookups table becomes defs before any step opens a
rem template, since RadioTrail's conventions step below expects defs. describeFields --rename-only does only that, and
rem repairs a template .inix still naming the old table; it changes nothing on later builds.
echo defs rename: python scripts\describeFields.py --rename-only >> "!log!"
python "!sHere!scripts\describeFields.py" --rename-only
if errorlevel 1 (
  echo The rename of the templates' definitions table failed. Its log is in logs, named DbDo-describeFields with the date and time.
  echo defs rename failed>> "!log!"
  popd & exit /b 1
)
if exist "!sHere!templates\RadioTrail\fetchStations.py" if not exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail.db is missing, so its station catalog is being fetched. This can take up to fifteen minutes.
  echo RadioTrail: no database; fetchStations --catalog-only >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --catalog-only >> "!log!" 2>&1
  echo RadioTrail catalog fetch: exit code !errorlevel!>> "!log!"
)
rem TAKING BACK A WALK'S ROW, ONCE (13 December 2026). The build's film of Tutorial 4 opened the person's own AmericanPlaces
rem instead of JobTrail and added a county row to it. scripts\undoWalkRecord removes only a row the template lacks with no
rem geoid and no population, backs the copy up first, and records that it ran, so later builds skip it in a moment.
if exist "!sHere!scripts\undoWalkRecord.py" (
  echo undoWalkRecord >> "!log!"
  python "!sHere!scripts\undoWalkRecord.py"
  echo undoWalkRecord: exit code !errorlevel!>> "!log!"
)
rem PUTTING BACK WHAT THE FIRST SWEEP TOOK, ONCE (4 December 2026). The 2 December English-only sweep left out English
rem stations it should have kept: iHeartRadio stations tagged "Spanish", and stations in South Africa, Nigeria and Ghana.
rem fetchStations --restore-due reads the template as it was at commit e3fb786 with git show, adds back each station
rem the revised rules keep or a home page may decide, and records that it ran, so later builds skip it in a moment.
rem It runs before the conventions, so they apply to what it adds; the English-only step below judges it all.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: fetchStations --restore-due >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --restore-due "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail restore: exit code !errorlevel!>> "!log!"
)
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  python "!sHere!templates\RadioTrail\fetchStations.py" --conventions "!sHere!templates\RadioTrail\RadioTrail.db" >> "!log!" 2>&1
  echo RadioTrail conventions: exit code !errorlevel!>> "!log!"
)
rem DEAD TWINS, MONTHLY (26 November 2026). Two records of one name and home page, one on a stream the station left
rem (Mushroom Escape's old server beside its new one): fetchStations asks each such stream, twice if it fails, and
rem merges a dead one into its live twin. About five minutes, with a line every ten seconds; it says nothing and
rem returns at once when the last check, kept in data\RadioTrail.inix, is under thirty days old.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: fetchStations --twins-due >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --twins-due "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail twins: exit code !errorlevel!>> "!log!"
)
rem ON-AIR NAMES, MONTHLY (10 December 2026). A station Radio Browser knows by an old name -- KIRO 710 ESPN Seattle,
rem now Seattle Sports 710 -- gains the branding its Wikipedia infobox gives, as a tag and as its slogan when the slogan
rem only repeated the call sign, so a search by the name a listener hears on the air finds it. fetchStations
rem --brands-due reads the matched articles fifty a request, a few minutes, and returns at once when the last reading,
rem kept in data\RadioTrail.inix, is under thirty days old.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: fetchStations --brands-due >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --brands-due "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail brands: exit code !errorlevel!>> "!log!"
)
rem WORLD SOURCES, MONTHLY (2 December 2026). fetchStations --world-due adds English-speaking countries' stations that
rem Radio Browser lacks: BlindRadio's curated networks, IPRD's directory and Wikidata's stream addresses. Each new
rem stream is asked whether it answers, forty at a time, and only those that do come in. It says nothing and returns
rem at once when the last reading, kept in the database's files table, is under thirty days old. It runs before the
rem histories, so stations it adds can get theirs in the same build. A failure is logged but does not stop the build.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: fetchStations --world-due >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --world-due "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail world sources: exit code !errorlevel!>> "!log!"
)
rem ENGLISH ONLY (2 December 2026). The template DbDo ships holds English stations only; a listener's own copy can hold
rem any language. fetchStations --english-only takes the others out of the template, by language code, then the
rem station's own words, then its slogan and description, then its home page, then its country, as fetchStations.py
rem explains. The first run after 4 December 2026 asks about 9,000 home pages, about ten minutes with a line every ten
rem seconds; their answers are kept in the database, so later runs take seconds. It runs after
rem the world sources and before the histories, so no history is fetched for a station that goes.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: fetchStations --english-only >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --english-only "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail english only: exit code !errorlevel!>> "!log!"
)
rem STATION HISTORIES (1 December 2026; no time limit since that afternoon, so the rest are fetched in one build). fetchStations --history-due fills RadioTrail's history
rem field from each station's Wikipedia article and Wikidata's facts, asking for at most five minutes' worth of
rem articles, one a second, with a line every ten seconds. Every answer is kept in data\RadioTrail\wiki, so the next
rem build carries on where this one stopped, and once every article is kept a build takes seconds and asks nothing.
rem fetchStations --history does it all in one run. A failure is reported and logged but does not stop the build.
if exist "!sHere!templates\RadioTrail\fetchStations.py" if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo RadioTrail: station histories; the first build after the change fetches the rest, about half an hour ...
  echo RadioTrail: fetchStations --history-due >> "!log!"
  python "!sHere!templates\RadioTrail\fetchStations.py" --history-due "!sHere!templates\RadioTrail\RadioTrail.db"
  echo RadioTrail histories: exit code !errorlevel!>> "!log!"
)
rem DESCRIBEDFILMS IS FETCHED WHEN MISSING (19 November 2026). Its English movies come from the Audio
rem Description Project's title directory at adp.acb.org, about two hundred pages fetched one a second, so the
rem database is made here the first time and kept after that. scripts\makeDescribedFilms rebuilds it by hand.
rem A failed fetch stops the build, since a template without its database would ship broken.
rem A TEMPLATE FROM BEFORE THE FILM COLUMN IS FETCHED AGAIN (26 November 2026): offers are now known by film, service,
rem terms and voice, not by a web address, and an older DescribedFilms.db lacks the film column that needs. It is set
rem aside as .previous while the new one is fetched, and put back if the fetch fails.
if exist "!sHere!scripts\makeDescribedFilms.py" if exist "!sHere!templates\DescribedFilms\DescribedFilms.db" (
  python "!sHere!scripts\makeDescribedFilms.py" --stale
  if "!errorlevel!"=="3" (
    echo DescribedFilms.db is out of date: its offers have no film column, so it is fetched again.
    echo DescribedFilms: stale, set aside as DescribedFilms.db.previous>> "!log!"
    move /y "!sHere!templates\DescribedFilms\DescribedFilms.db" "!sHere!templates\DescribedFilms\DescribedFilms.db.previous" >nul
  )
)
if exist "!sHere!scripts\makeDescribedFilms.py" if not exist "!sHere!templates\DescribedFilms\DescribedFilms.db" (
  echo DescribedFilms.db is missing, so the Audio Description Project's directory of English movies is being fetched. This takes about five minutes.
  echo DescribedFilms: no database; python scripts\makeDescribedFilms.py >> "!log!"
  python "!sHere!scripts\makeDescribedFilms.py"
  set "iFilms=!errorlevel!"
  echo DescribedFilms fetch: exit code !iFilms!>> "!log!"
  if not "!iFilms!"=="0" (
    echo makeDescribedFilms failed. Its log is in logs, named DbDo-makeDescribedFilms with the date and time.
    if exist "!sHere!templates\DescribedFilms\DescribedFilms.db.previous" move /y "!sHere!templates\DescribedFilms\DescribedFilms.db.previous" "!sHere!templates\DescribedFilms\DescribedFilms.db" >nul
    popd & exit /b 1
  )
)
if exist "!sHere!templates\DescribedFilms\DescribedFilms.db.previous" if exist "!sHere!templates\DescribedFilms\DescribedFilms.db" del /q "!sHere!templates\DescribedFilms\DescribedFilms.db.previous"
rem BRAILLEFORUM IS FETCHED WHEN MISSING (25 November 2026), as DescribedFilms is. Its issues and articles come from
rem acb.org: the first run asks for every issue page, text file and article page, about an hour at one request a
rem second, and keeps them in data\BrailleForum, so scripts\makeBrailleForum rebuilds by hand later asking only about
rem recent issues. The database and that cache stay on this computer: LocalFiles.txt keeps them off GitHub, and the
rem installer leaves templates\BrailleForum out. A failed build stops this one, since the template check needs the file.
rem BRAILLEMONITOR TOO (26 November 2026, Jamal asked for BrailleMonitor.db "structured in an analogous manner"):
rem makeBrailleMonitor builds the NFB's Braille Monitor with makeBrailleForum's own code, from nfb.org, one page a
rem second; its first run reads about ten thousand pages, so it takes some hours, saying how far it has got every five
rem issues. Each magazine is fetched when its database is missing and mended in place otherwise.
for %%M in (BrailleForum BrailleMonitor) do (
  if exist "!sHere!scripts\make%%M.py" if not exist "!sHere!templates\%%M\%%M.db" (
    echo %%M.db is missing, so its issues are being fetched. The first time takes an hour or more; progress shows here.
    echo %%M: no database; python scripts\make%%M.py>> "!log!"
    python "!sHere!scripts\make%%M.py"
    set "iForum=!errorlevel!"
    echo %%M fetch: exit code !iForum!>> "!log!"
    if not "!iForum!"=="0" (
      echo make%%M failed. Its log is in logs, named DbDo-make%%M with the date and time.
      popd & exit /b 1
    )
  ) else if exist "!sHere!scripts\make%%M.py" (
    rem An existing database is mended in place by each build, fetching nothing (25 November 2026: the retired
    rem views table that the first version made failed the kit's checkDb at push).
    rem ITS MESSAGES REACH THE CONSOLE (26 November 2026). The repair's output went only to the build log, so when
    rem it found BrailleMonitor.db out of date and rebuilt it, half an hour of progress lines went to the file and
    rem the console sat silent after "defs: 0 databases renamed", which looked hung. The script keeps its own
    rem detailed log; the console gets its few lines, and the build log the command and exit code.
    echo %%M repair: python scripts\make%%M.py --repair>> "!log!"
    echo Checking %%M.db.
    python "!sHere!scripts\make%%M.py" --repair
    echo %%M repair: exit code !errorlevel!>> "!log!"
  )
)
rem TALKING BOOK TOPICS (27 November 2026, Jamal: "go ahead. Make sure that I get succinct status updates as the harvest
rem is occurring"). makeTalkingBookTopics finds every issue of the NLS magazine, live and in the web archive, and builds
rem templates\TalkingBookTopics\TalkingBookTopics.db from all of them (cycle 2; cycle 1 built a pilot of 24), with a line
rem on the console for each issue and a heartbeat at least every ten seconds. --due returns at once, saying nothing, when
rem the template is newer than the script, so it runs once per version of the script. A failure is reported and logged
rem but does not stop the build: its log (DbDo-makeTalkingBookTopics) and coverage report (DbDo-tbtCoverage) say why.
if exist "!sHere!scripts\makeTalkingBookTopics.py" (
  echo TalkingBookTopics: python scripts\makeTalkingBookTopics.py --due>> "!log!"
  python "!sHere!scripts\makeTalkingBookTopics.py" --due
  set "iTbt=!errorlevel!"
  echo TalkingBookTopics: exit code !iTbt!>> "!log!"
  if not "!iTbt!"=="0" echo The TalkingBookTopics template was not built; its log in logs names why. The build goes on.
)
rem DISABILITY EMPLOYMENT (28 November 2026, Jamal: "Give me DisabilityEmployment.db. This one should be public.").
rem makeDisabilityEmployment builds templates\DisabilityEmployment\DisabilityEmployment.db from a clone of the Disability
rem Employment repository (the DisabilityEmployment environment variable, or DisabilityEmployment at a drive's root), each
rem publication's body the best Markdown the kit's bestMarkdown finds among its .doc, .docx, .pdf and .htm. It ships with
rem DbDo. --due returns at once when the database is newer than the script, the kit's bestMarkdown and every publication;
rem with no clone, the database is kept as it is. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeDisabilityEmployment.py" (
  echo DisabilityEmployment: python scripts\makeDisabilityEmployment.py --due>> "!log!"
  python "!sHere!scripts\makeDisabilityEmployment.py" --due
  set "iDe=!errorlevel!"
  echo DisabilityEmployment: exit code !iDe!>> "!log!"
  if not "!iDe!"=="0" echo DisabilityEmployment.db was not built; its log in logs names why. The build goes on.
)
rem ALI MAZRUI (3 December 2026, Jamal: "Create AliMazrui.db, containing a knowledge base of material by and about Ali
rem Mazrui (my father). Find the best Markdown, use FTS"). makeAliMazrui builds templates\AliMazrui\AliMazrui.db from a
rem clone of github.com/JamalMazrui/AliMazrui (the AliMazrui environment variable, AliMazrui at a drive's root, or the
rem clone it makes once in data\AliMazrui and pulls after), each document's best Markdown from its PDF, .htm and .txt,
rem with topics and full-text search. --due returns at once when nothing changed; the first build reads all 144
rem documents and can take half an hour or more. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeAliMazrui.py" (
  echo AliMazrui: python scripts\makeAliMazrui.py --due>> "!log!"
  python "!sHere!scripts\makeAliMazrui.py" --due
  set "iAli=!errorlevel!"
  echo AliMazrui: exit code !iAli!>> "!log!"
  if not "!iAli!"=="0" echo AliMazrui.db was not built; its log in logs names why. The build goes on.
)
rem WCAG (29 November 2026, Jamal: "Add public WCAG.md with fts"; later, "I only want WCAG material included that relates
rem to the latest official version ... I do want related support docs to WCAG if also published by the W3C"). makeWCAG
rem builds templates\WCAG\WCAG.db from the W3C's WCAG repository (the wcag environment variable, wcag or wcag-main at a
rem drive's root, or DbDo's sources folder, where makeWCAG --fetch puts it): WCAG 2.2's 86 success criteria with their
rem Understanding documents and techniques, the guidelines, the glossary, the W3C's techniques and failures, its approved
rem ACT rules and WCAG 2.2's other publications. It ships with DbDo. --due returns at once when the database is newer than
rem the script and the repository. --fetch gets the repository into DbDo's sources folder when no copy is found, as the
rem build's rule that it fetches what it needs asks (30 November 2026: on Jamal's computer there was no copy, so the
rem database was kept as it shipped and never gained its license facts); if the fetch fails, the database is kept as it
rem is; the fetch and any build write their own log in logs. Then makeWCAG --check compares
rem each criterion's words with the official WCAG 2.2 page at W3C, once per change of the database, and says any that
rem differ. A failure of either is reported and logged but does not stop the build.
rem THE LATEST, NOT THE FIRST (8 December 2026, Jamal: WCAG.db "should be the latest and greatest official WCAG-related
rem material from the W3C"): --fetch now also downloads the repository again when the copy in DbDo's sources folder is
rem over 7 days old, and rebuilds WCAG.db only when the W3C's zip changed. ONE WCAG DATABASE (8 December 2026, Jamal: "There
rem should be a single db for WCAG called WCAG.db"): makeWCAGBook.py, the builder from WCAG in a Book retired on 29
rem November and kept for rollback, is removed, so nothing suggests a second WCAG database. Git's history keeps it.
if exist "!sHere!scripts\makeWCAGBook.py" (
  del /q "!sHere!scripts\makeWCAGBook.py"
  echo Retired scripts\makeWCAGBook.py: WCAG.db is built from the W3C's repository by makeWCAG alone.>> "!log!"
)
rem THE JOBTRAIL WALK IS RETIRED (10 December 2026, Jamal: "You do not have to continue the test about JobTrail. I just
rem wanted to make sure all its parts were working."). Its 29 steps played after every build. The kit's exploreUi now tries
rem one family of keys each build instead, and scripts\tests keeps the tests of new features. Git's history keeps it.
if exist "!sHere!scripts\tests\jobTrailWalk.inix" (
  del /q "!sHere!scripts\tests\jobTrailWalk.inix"
  echo Retired scripts\tests\jobTrailWalk.inix: the JobTrail walk had done its job.>> "!log!"
)
if exist "!sHere!scripts\makeWCAG.py" (
  echo WCAG: python scripts\makeWCAG.py --due --fetch>> "!log!"
  python "!sHere!scripts\makeWCAG.py" --due --fetch
  set "iWcag=!errorlevel!"
  echo WCAG: exit code !iWcag!>> "!log!"
  if not "!iWcag!"=="0" echo WCAG.db was not built; its log in logs names why. The build goes on.
  echo WCAG: python scripts\makeWCAG.py --check>> "!log!"
  python "!sHere!scripts\makeWCAG.py" --check
  set "iWcagCheck=!errorlevel!"
  echo WCAG: official comparison exit code !iWcagCheck!>> "!log!"
)
rem ACCESS ICT (29 November 2026, Jamal: "also create public AccessICT.db with fts"). makeAccessICT builds
rem templates\AccessICT\AccessICT.db from a clone of the Access ICT repository (the AccessICT environment variable, or
rem AccessICT at a drive's root), each publication's body the best Markdown the kit's bestMarkdown finds among its .docx,
rem .epub, .xlsx, .pdf and .htm, sorted into 30 topics. It ships with DbDo through the installer; at over 100 MB it is not
rem pushed (LocalFiles.txt). --due returns at once when the database is newer than the script, the kit's bestMarkdown and
rem every publication; with no clone, the database is kept as it is. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeAccessICT.py" (
  echo AccessICT: python scripts\makeAccessICT.py --due>> "!log!"
  python "!sHere!scripts\makeAccessICT.py" --due
  set "iAict=!errorlevel!"
  echo AccessICT: exit code !iAict!>> "!log!"
  if not "!iAict!"=="0" echo AccessICT.db was not built; its log in logs names why. The build goes on.
)
rem OPENGOV (14 December 2026, Jamal: "consider which each one belongs in an fts db"). makeOpenGov builds
rem templates\OpenGov\OpenGov.db from C:\docs\opengov_doc (or the OpenGov environment variable), limited to the 137 current works
rem data\OpenGov\Selection.tsv names as shareable, each body the best Markdown of its copies. An extra in DbDo's library;
rem not pushed (LocalFiles.txt). --due returns at once when nothing changed; a failure is logged and the build goes on.
if exist "!sHere!scripts\makeOpenGov.py" (
  echo OpenGov: python scripts\makeOpenGov.py --due>> "!log!"
  python "!sHere!scripts\makeOpenGov.py" --due
  set "iOgov=!errorlevel!"
  echo OpenGov: exit code !iOgov!>> "!log!"
  if not "!iOgov!"=="0" echo OpenGov.db was not built; its log in logs names why. The build goes on.
)
rem BEATLES (3 December 2026, Jamal: "create Beatles.db as an optional download in the DbDoLibrary. As a huge Beatles
rem fan, of course, you can also install it locally for me. Include whatever scripts are needed in the build_release
rem process to populate the database with accurate, free data"). makeBeatles fetches its pages into data\Beatles, one a
rem second, when the last fetch is a month old (a week after one with failures), reads their facts with harvestBeatles,
rem checks the releases against MusicBrainz, and builds templates\Beatles\Beatles.db; the install step below puts it
rem in %LOCALAPPDATA%\DbDo\templates. --due returns at once when nothing is due. New facts that would shrink a table by
rem more than a tenth are kept apart, so a site that refuses the fetch cannot empty the database. A failure is reported
rem and logged but does not stop the build.
if exist "!sHere!scripts\makeBeatles.py" (
  echo Beatles: python scripts\makeBeatles.py --due>> "!log!"
  python "!sHere!scripts\makeBeatles.py" --due
  set "iBeatles=!errorlevel!"
  echo Beatles: exit code !iBeatles!>> "!log!"
  if not "!iBeatles!"=="0" echo Beatles.db was not built; its log in logs names why. The build goes on.
)
rem LIFESKILLS (3 December 2026, Jamal: "extend and offer this in DbDoLibrary"). makeLifeSkills builds
rem templates\LifeSkills\LifeSkills.db from the curated lists in data\LifeSkills -- practice paths, free sources and the
rem links between them -- with no network. --due returns at once when the database is newer than the lists and the
rem script. It is pushed with DbDo and published in the library, not shipped by Setup. A failure is reported and logged
rem but does not stop the build.
if exist "!sHere!scripts\makeLifeSkills.py" (
  echo LifeSkills: python scripts\makeLifeSkills.py --due>> "!log!"
  python "!sHere!scripts\makeLifeSkills.py" --due
  set "iLife=!errorlevel!"
  echo LifeSkills: exit code !iLife!>> "!log!"
  if not "!iLife!"=="0" echo LifeSkills.db was not built; its log in logs names why. The build goes on.
)
rem BLINDVIBECODING (10 December 2026, Jamal: "help me design another public db ... that helps a blind vibe coder").
rem makeBlindVibeCoding builds templates\BlindVibeCoding\BlindVibeCoding.db from the curated lists in
rem data\BlindVibeCoding -- prompts, configuration files, guidelines, workflows, and the skills and resources of his
rem A11ySkills and Blind Vibe Coding pages -- and the Homer Skills read from the kit, so a change to a skill rebuilds it.
rem No network. Pushed with DbDo and published in the library, not shipped by Setup. A failure is reported and logged
rem but does not stop the build.
if exist "!sHere!scripts\makeBlindVibeCoding.py" (
  echo BlindVibeCoding: python scripts\makeBlindVibeCoding.py --due>> "!log!"
  python "!sHere!scripts\makeBlindVibeCoding.py" --due
  set "iVibe=!errorlevel!"
  echo BlindVibeCoding: exit code !iVibe!>> "!log!"
  if not "!iVibe!"=="0" echo BlindVibeCoding.db was not built; its log in logs names why. The build goes on.
)
rem TECHTRAINING WITH TRANSCRIPTS (17 December 2026, Jamal: "Please add available transcripts to an appropriate field
rem in TechTraining.db and consider making it FTS"). makeTechTraining rebuilds templates\TechTraining\TechTraining.db from
rem MyPages' Tech Training directory, with its full-text index. It looks on the web for at most five minutes' more
rem transcripts (publishers' pages, and videos' captions through yt-dlp), then hears recordings that have none with the
rem kit's speech recognition for at most fifteen minutes, a line every ten seconds. Every answer is kept in
rem data\TechTraining, so the next build carries on where this one stopped; scripts\makeTechTraining --listen 28800 hears
rem more overnight. It runs before the template check, which describes the new fields. A failure is reported and logged
rem but does not stop the build, and the old database is kept.
rem OVERNIGHT (20 December 2026, Jamal: "Give me a DbDo build_release process now that I can run overnight to complete
rem the transcripts"). "build_release overnight" sets HomerOvernight=1 (kit 1.470.4), and the transcripts then get
rem hours: TechTraining an hour on the web and six and a half of speech recognition, BlindSkills a quarter hour and an
rem hour, about eight hours in all with the rest of the build. Web time YouTube's refusal leaves unused goes to listening.
set "sTechArgs=--transcripts 300 --listen 900"
set "sTechSaid=up to five minutes on the web and fifteen of speech recognition"
set "sSkillsArgs=--transcripts 120 --listen 300"
rem DESCRIBED TOURS TOO (20 December 2026, Jamal: "make sure DescribedTours.db includes [transcripts], preferring the
rem official ones"): makeDirectoryDbs gets the same kind of time, and overnight TechTraining gives up an hour of
rem listening to it, so the whole night stays about eight hours.
set "sToursArgs=--transcripts 120 --listen 300"
if "%HomerOvernight%"=="1" (
  set "sTechArgs=--transcripts 3600 --listen 19800"
  set "sTechSaid=overnight: up to an hour on the web and five and a half hours of speech recognition"
  set "sSkillsArgs=--transcripts 900 --listen 3600"
  set "sToursArgs=--transcripts 900 --listen 3600"
)
if exist "!sHere!scripts\makeTechTraining.py" (
  echo TechTraining: transcripts, !sTechSaid! ...
  echo TechTraining: python scripts\makeTechTraining.py !sTechArgs!>> "!log!"
  python "!sHere!scripts\makeTechTraining.py" !sTechArgs!
  set "iTech=!errorlevel!"
  echo TechTraining: exit code !iTech!>> "!log!"
  if not "!iTech!"=="0" echo TechTraining.db was not rebuilt; its log in logs, named DbDo-makeTechTraining, names why. The build goes on.
)
rem NFB EVENT RECORDINGS (21 December 2026, Jamal: "Add the step, but I want you to decide what to include in each
rem directory, based on application of its eligibility criteria"). gatherNfbEvents reads the recording archives of the
rem NFB Seniors Division, the tenBroek Disability Law Symposium and Dare to Be Remarkable (not Access On: Tech Training has it), proves
rem each recording plays with no sign-in, measures its length, and lists the candidates in notes\NfbEvents-candidates.md
rem and results\NfbEvents-candidates.json. It changes no directory: the candidates are judged against Blind Skills' and
rem Tech Training's criteria afterward. It gathers once, then again only when its version changes.
if exist "!sHere!scripts\gatherNfbEvents.py" (
  echo NFB event recordings: python scripts\gatherNfbEvents.py>> "!log!"
  python "!sHere!scripts\gatherNfbEvents.py"
  set "iNfbEvents=!errorlevel!"
  echo NFB event recordings: exit code !iNfbEvents!>> "!log!"
  if not "!iNfbEvents!"=="0" echo NFB event recordings were not gathered; its log in logs, named DbDo-gatherNfbEvents, names why. The build goes on.
)
rem RESOLUTIONS (8 December 2026, Jamal: "add two, optional public databases: ACBResolutions.db and NFBResolutions.db.
rem Since resolutions are intended as public documents, I approve them now being in a public database ... This should be an
rem FTS db."). makeResolutions builds both with one schema, from each organization's resolutions pages at acb.org and
rem nfb.org, and from BrailleForum.db and BrailleMonitor.db when they are here (so it runs after their steps), keeping the
rem pages in data\ACBResolutions and data\NFBResolutions. --due returns at once unless the script or a magazine changed,
rem or a database is over 30 days old, since each summer's convention adds resolutions. They are published in the
rem library, not shipped by Setup. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeResolutions.py" (
  echo Resolutions: python scripts\makeResolutions.py --due>> "!log!"
  python "!sHere!scripts\makeResolutions.py" --due
  set "iRes=!errorlevel!"
  echo Resolutions: exit code !iRes!>> "!log!"
  if not "!iRes!"=="0" echo A resolutions database was not built; its log in logs names why. The build goes on.
)
rem SPEECHIMPACT (3 December 2026, Jamal: "extend and incorporate this optional db from ChatGPT work"). makeSpeechImpact
rem builds templates\SpeechImpact\SpeechImpact.db from the lists in data\SpeechImpact: speeches with a documented effect,
rem their evidence, and each speech's whole text. --due returns at once unless the lists or the script changed, a speech
rem still lacks its text, or a recording's check has aged; then it asks each such recording for its first bytes and
rem fetches missing texts from the Miller Center's public archive, once. A speech whose recording never answers waits
rem for the next build. It is pushed with DbDo and published in the library, not shipped by Setup. A failure is
rem reported and logged but does not stop the build.
if exist "!sHere!scripts\makeSpeechImpact.py" (
  echo SpeechImpact: python scripts\makeSpeechImpact.py --due>> "!log!"
  python "!sHere!scripts\makeSpeechImpact.py" --due
  set "iSpeech=!errorlevel!"
  echo SpeechImpact: exit code !iSpeech!>> "!log!"
  if not "!iSpeech!"=="0" echo SpeechImpact.db was not built; its log in logs names why. The build goes on.
)
rem RECIPETRAIL (11 December 2026, Jamal: "Rather than dummy records, please find open-source recipes for cuisine related
rem to the subcultures of my (late) father and mother: Mombasa, Kenya and Yorkshire, England"; and "all recipes must be in
rem the English language"). makeRecipeTrail fills templates\RecipeTrail\RecipeTrail.db with recipes of the Swahili coast
rem and of Yorkshire from the Wikibooks Cookbook (CC BY-SA 4.0), each named in English and crediting its page. --due
rem returns at once unless the script changed, the database holds no Wikibooks recipes, or 30 days have passed. A
rem failure is reported and logged but does not stop the build; the database is then left as it was.
if exist "!sHere!scripts\makeRecipeTrail.py" (
  echo RecipeTrail: python scripts\makeRecipeTrail.py --due>> "!log!"
  python "!sHere!scripts\makeRecipeTrail.py" --due
  set "iRecipe=!errorlevel!"
  echo RecipeTrail: exit code !iRecipe!>> "!log!"
  if not "!iRecipe!"=="0" echo RecipeTrail.db was not filled; its log in logs names why. The build goes on.
)
rem AMERICANPLACES (12 December 2026, Jamal: "Go ahead and create AmericanPlaces.db to test"). makeAmericanPlaces fills
rem templates\AmericanPlaces\AmericanPlaces.db with every state, county, place and ZIP code area of the United States
rem and Puerto Rico from the Census Bureau's Gazetteer files and population estimates (public domain), with each place's
rem nearest places, distances and directions worked out here, so the database needs no geo extension. The Census files
rem are kept in data\AmericanPlaces\cache and fetched again after 90 days; the first run downloads about 10 MB. --due
rem returns at once otherwise. A failure is reported and logged but does not stop the build. It is for testing: it is
rem not in configs\Library.inix, so it is never published.
if exist "!sHere!scripts\makeAmericanPlaces.py" (
  echo AmericanPlaces: python scripts\makeAmericanPlaces.py --due>> "!log!"
  python "!sHere!scripts\makeAmericanPlaces.py" --due
  set "iPlaces=!errorlevel!"
  echo AmericanPlaces: exit code !iPlaces!>> "!log!"
  if not "!iPlaces!"=="0" echo AmericanPlaces.db was not built; its log in logs names why. The build goes on.
)
rem BESTBOOKS BECAME BESTBOOKS2026 (16 December 2026, Jamal: "rename BestBooks to BestBooks2026 throughout Homer").
rem Unpacking the zip adds the new names but leaves the old ones, so the build moves them aside here, before the builder
rem runs: the catalogs' cache moves to data\BestBooks2026\cache, so no answer is asked for again; the old template folder,
rem data folder and builder scripts move to notes\retired. Each move is logged. A copy in a user's own data folder is
rem theirs, and nothing here touches it.
if exist "data\BestBooks\cache" if not exist "data\BestBooks2026\cache" (
  if not exist "data\BestBooks2026" mkdir "data\BestBooks2026"
  move "data\BestBooks\cache" "data\BestBooks2026\cache" >nul
  echo Moved data\BestBooks\cache to data\BestBooks2026\cache: exit code !errorlevel!>> "!log!"
)
for %%f in (templates\BestBooks data\BestBooks) do if exist "%%f" (
  if not exist "notes\retired\BestBooks" mkdir "notes\retired\BestBooks"
  if /i "%%f"=="templates\BestBooks" (set "sOld=notes\retired\BestBooks\templates") else (set "sOld=notes\retired\BestBooks\data")
  if exist "!sOld!" rd /s /q "!sOld!"
  move "%%f" "!sOld!" >nul
  echo Retired %%f into !sOld!: exit code !errorlevel!>> "!log!"
)
for %%F in (makeBestBooks.py makeBestBooks.cmd) do if exist "!sHere!scripts\%%F" (
  if not exist "notes\retired\BestBooks" mkdir "notes\retired\BestBooks"
  move /y "!sHere!scripts\%%F" "notes\retired\BestBooks\%%F" >nul
  echo Retired scripts\%%F: makeBestBooks2026 builds BestBooks2026.db now.>> "!log!"
)
rem BESTBOOKS (12 December 2026, Jamal: "enhance this from ChatGPT as an optional public db"). makeBestBooks2026 fills
rem templates\BestBooks2026\BestBooks2026.db from data\BestBooks2026: the books Publishers Weekly and TIME named the best of the
rem year, linked to their lists. --due returns at once unless the script, kbCore or a data file changed. It is published
rem in the library, not shipped by Setup. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeBestBooks2026.py" (
  echo BestBooks2026: python scripts\makeBestBooks2026.py --due>> "!log!"
  python "!sHere!scripts\makeBestBooks2026.py" --due
  set "iBest=!errorlevel!"
  echo BestBooks2026: exit code !iBest!>> "!log!"
  if not "!iBest!"=="0" echo BestBooks2026.db was not built; its log in logs names why. The build goes on.
)
rem MLB (12 December 2026, Jamal: "Go with MLB.db"). makeMLB fills templates\MLB\MLB.db with Major League Baseball from
rem 1871 on, the Negro Leagues too, from the Lahman Baseball Database (CC BY-SA 3.0): SABR's newest release, else the
rem Chadwick Baseball Databank on GitHub. The files are kept in data\MLB\cache and fetched again after 90 days; the first
rem run downloads about 50 MB. --due returns at once otherwise. It is a library download, not shipped by Setup. A
rem failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeMLB.py" (
  echo MLB: python scripts\makeMLB.py --due>> "!log!"
  python "!sHere!scripts\makeMLB.py" --due
  set "iMlb=!errorlevel!"
  echo MLB: exit code !iMlb!>> "!log!"
  if not "!iMlb!"=="0" echo MLB.db was not built; its log in logs names why. The build goes on.
)
rem AWARDS (4 December 2026, Jamal: "Extend, enhance, optimize, and add these as free optional dbs in DbDoLibrary").
rem makeAwards builds the seven award databases -- ArtAwards, BookAwards, FilmAwards, JournalismAwards, MusicAwards, ScienceAwards
rem and SportsAwards, alike
rem in tables, saved searches and report -- in templates\<name> from ChatGPT's lists in data\Awards and from Wikidata:
rem every winner of each prize in data\Awards\<name>\prizes.tsv, a win only, of a work in English or of a person.
rem Wikidata's answers are kept in data\Awards\cache and asked again monthly; the first run asks some hundreds of
rem questions, one a second, about ten minutes in all, with a line every ten seconds. --due returns at once otherwise.
rem They are pushed with DbDo and published in the library, not shipped by Setup. A failure is reported and logged but
rem does not stop the build.
if exist "!sHere!scripts\makeAwards.py" (
  echo Awards: python scripts\makeAwards.py --due>> "!log!"
  python "!sHere!scripts\makeAwards.py" --due
  set "iAwards=!errorlevel!"
  echo Awards: exit code !iAwards!>> "!log!"
  if not "!iAwards!"=="0" echo An award database was not built; its log in logs names why. The build goes on.
)
rem MICHAEL JACKSON (3 December 2026, Jamal: "Now give me MichaelJackson.db and support files. In this case, I want data
rem for his whole music career, including the Jackson 5 and beyond"). makeMichaelJackson asks MusicBrainz, whose core
rem data is public domain, one request a second, about every official release of Michael Jackson, the Jackson 5 and the
rem Jacksons; keeps each answer in data\MichaelJackson; asks again monthly; and writes the template's settings and saved
rem searches beside the database, keeping a search only when it finds records. The first run takes about 20 minutes.
rem The install step below puts it in %LOCALAPPDATA%\DbDo\templates. A failure leaves no half-made template folder, is
rem reported and logged, and does not stop the build.
if exist "!sHere!scripts\makeMichaelJackson.py" (
  echo MichaelJackson: python scripts\makeMichaelJackson.py --due>> "!log!"
  python "!sHere!scripts\makeMichaelJackson.py" --due
  set "iJackson=!errorlevel!"
  echo MichaelJackson: exit code !iJackson!>> "!log!"
  if not "!iJackson!"=="0" echo MichaelJackson.db was not built; its log in logs names why. The build goes on.
)
rem THE BANDS (10 December 2026, Jamal: "do optional dbs for a few more of my favorite bands: RollingStones.db,
rem Eagles.db, and Doors.db. Go ahead and make this Homer proud"). makeBand builds each band named in its dBands from
rem MusicBrainz, makeMichaelJackson's way: one request a second, every answer kept in data\<Band>, asked again monthly,
rem gaps filled, and a saved search kept only when it finds records. Each band's first run takes 10 to 30 minutes. The
rem install step below puts each in %LOCALAPPDATA%\DbDo\templates. A failure leaves no half-made template folder, is
rem reported and logged, and does not stop the build.
if exist "!sHere!scripts\makeBand.py" (
  echo Bands: python scripts\makeBand.py --all --due>> "!log!"
  python "!sHere!scripts\makeBand.py" --all --due
  set "iBands=!errorlevel!"
  echo Bands: exit code !iBands!>> "!log!"
  if not "!iBands!"=="0" echo A band's database was not built; its log in logs names why. The build goes on.
)
rem APP HELP GUIDES (27 November 2026, Jamal: "create AppHelpGuides.db as part of the build_release process, and like
rem the Braille Forum/Monitor dbs, make it personal to me"). makeAppHelpGuides reads every guide in the AppHelpGuides
rem folder into templates\AppHelpGuides\AppHelpGuides.db with a full-text index. LocalFiles.txt keeps the script and the
rem template folder off GitHub, the installer leaves the folder out, and the install step below puts it in
rem %LOCALAPPDATA%\DbDo\templates. --due returns at once when the database is newer than the script and every guide; with
rem no AppHelpGuides folder, or no script, nothing happens. A failure is reported and logged but does not stop the build.
if exist "!sHere!scripts\makeAppHelpGuides.py" (
  echo AppHelpGuides: python scripts\makeAppHelpGuides.py --due>> "!log!"
  python "!sHere!scripts\makeAppHelpGuides.py" --due
  set "iAhg=!errorlevel!"
  echo AppHelpGuides: exit code !iAhg!>> "!log!"
  if not "!iAhg!"=="0" echo AppHelpGuides.db was not built; its log in logs names why. The build goes on.
)
rem PODCAST DIRECTORIES (27 November 2026, Jamal: "how about a personal PodcastDirectories.db. Naturally, Control+P would
rem play each particular podcast"). makePodcastDirectories reads every show's directory page in the PodcastDirectories
rem folder into templates\PodcastDirectories\PodcastDirectories.db, one episode a record with its audio in stream_url,
rem and a full-text index. Personal, as AppHelpGuides is, and run the same way: --due, never stopping the build.
if exist "!sHere!scripts\makePodcastDirectories.py" (
  echo PodcastDirectories: python scripts\makePodcastDirectories.py --due>> "!log!"
  python "!sHere!scripts\makePodcastDirectories.py" --due
  set "iPod=!errorlevel!"
  echo PodcastDirectories: exit code !iPod!>> "!log!"
  if not "!iPod!"=="0" echo PodcastDirectories.db was not built; its log in logs names why. The build goes on.
)
rem MORE PERSONAL KNOWLEDGE BASES (27 November 2026, Jamal: "continue the pattern of making personal knowledgebases
rem available to me via DbDo"). Each builder here shares scripts\kbCore and runs the same way, --due, never stopping the
rem build: makeDocCollections builds ConsumerPubs.db, AmericanCivics.db and WritingGuides.db from those collections'
rem folders, and makeDirectoryDbs builds AudioVault.db and DescribedTours.db from those MyPages directories. A builder
rem that is not here is passed over. makeConsumerPubs, which makeDocCollections replaced (28 November 2026), is retired.
for %%F in (makeConsumerPubs.py makeConsumerPubs.cmd) do if exist "!sHere!scripts\%%F" (
  del /q "!sHere!scripts\%%F"
  echo Retired scripts\%%F: makeDocCollections builds ConsumerPubs.db now.>> "!log!"
)
for %%S in (makeDocCollections makeDirectoryDbs) do if exist "!sHere!scripts\%%S.py" (
  set "sKbArgs="
  if /i "%%S"=="makeDirectoryDbs" set "sKbArgs=!sToursArgs!"
  echo %%S: python scripts\%%S.py --due !sKbArgs!>> "!log!"
  python "!sHere!scripts\%%S.py" --due !sKbArgs!
  set "iKb=!errorlevel!"
  echo %%S: exit code !iKb!>> "!log!"
  if not "!iKb!"=="0" echo %%S did not finish; its log in logs names why. The build goes on.
)
rem REFERENCE COPIES PUT BACK (28 November 2026). A reference database is read, not edited, and DbDo follows its template
rem only when the template is newer; testSay's run of 28 November deleted a record from the working copy of
rem TalkingBookTopics, which is newer than its template, so nothing would have put it back. refreshReferenceCopies
rem compares each reference copy's records with its template's and puts back one that differs, keeping the old copy as
rem a .bak; a copy that may be open is left for the next build. It never stops the build.
if exist "!sHere!scripts\refreshReferenceCopies.py" (
  echo refreshReferenceCopies: python scripts\refreshReferenceCopies.py>> "!log!"
  python "!sHere!scripts\refreshReferenceCopies.py"
  echo refreshReferenceCopies: exit code !errorlevel!>> "!log!"
)
rem JOBTRAIL FOR A BLIND JOB SEEKER (29 November 2026, Jamal: "See if there are learnings from DisabilityEmployment.db
rem for design (and configuration) of JobTrail.db"). upgradeJobTrail adds what the DisabilityEmployment publications showed
rem a blind or low vision job seeker keeps track of: disclosure and commute on each job, accommodation, outcome, kind, role,
rem document and story choices, a used_for link from a story to a job, and full-text indexes on jobs, actions, stories and
rem contacts. It adds and never removes, in one transaction, and writes nothing when a database is already current. With
rem --working it upgrades your own copy in %LOCALAPPDATA%\DbDo\data\JobTrail too, keeping JobTrail.db.before-upgrade.bak;
rem a copy that may be open is left for the next build. A template that cannot be upgraded stops the build; your copy never does.
if exist "!sHere!scripts\upgradeJobTrail.py" (
  echo upgradeJobTrail: python scripts\upgradeJobTrail.py --working>> "!log!"
  python "!sHere!scripts\upgradeJobTrail.py" --working
  set "iJt=!errorlevel!"
  echo upgradeJobTrail: exit code !iJt!>> "!log!"
  if not "!iJt!"=="0" (
    echo The JobTrail template could not be upgraded. Its log is in logs, named DbDo-upgradeJobTrail with the date and time.
    popd & exit /b 1
  )
)
rem THE DIRECTORY TEMPLATES ARE MADE BEFORE THE TEXT FIELD TYPES (7 December 2026), so retypeText runs once over
rem every template; it used to run a second time after them, as a catch-up for these two.
rem THE DIRECTORY TEMPLATES FOLLOW THEIR PAGES (15 October 2026). BlindSkills and
rem BlindCreations are made from Jamal Mazrui's directories in MyPages, by
rem scripts\makeBlindSkills and scripts\buildBlindCreations. Run by hand, a rebuild
rem was easy to forget: two new presenters once missed a release that way. Each is
rem now rebuilt here when its pages or its builder changed since its last
rem successful rebuild, judged by the kit's fingerprints, and recorded only after
rem the template check below passes, since that check may repair it. With no
rem MyPages folder (MyPages environment variable, or MyPages at a drive's root),
rem as on any other developer's machine, the shipped databases are kept as they are.
set "sMyPages="
set "bSkillsMade=0"
set "bCreationsMade=0"
set "bKnowledgeMade=0"
set "sDirPrint=!homerDev!\scripts\fingerprint.py"
if defined MyPages if exist "%MyPages%\pages\BlindSkills\BlindSkills.md" set "sMyPages=%MyPages%"
if not defined sMyPages for %%D in (C D E F G H I J K L M N O P Q R S T U V W X Y Z) do if not defined sMyPages if exist "%%D:\MyPages\pages\BlindSkills\BlindSkills.md" set "sMyPages=%%D:\MyPages"
if not defined sMyPages echo Directory templates: no MyPages folder found, so BlindSkills and BlindCreations are kept as shipped.>> "!log!"
if defined sMyPages if not exist "!sDirPrint!" (
  echo Directory templates: the kit's fingerprint.py is missing, so BlindSkills and BlindCreations are kept as shipped.>> "!log!"
  set "sMyPages="
)
if defined sMyPages (
  set "sPages=!sMyPages!\pages"
  echo Directory templates: pages in !sPages!>> "!log!"
  rem EVERY BUILD, FOR ITS TRANSCRIPTS (20 December 2026, Jamal: "Make sure that ... BlindSkills.db, also include
  rem transcripts"). BlindSkills is now rebuilt at every build, not only when its page changes, since each build may
  rem find or hear more of its lessons' transcripts: two minutes on the web and five of speech recognition, or a quarter
  rem hour and an hour overnight. The fingerprint is still checked, so the log says whether the page changed too.
  python "!sDirPrint!" check "%CD%" "template BlindSkills" --in "!sPages!\BlindSkills\BlindSkills.md" scripts\makeBlindSkills.py scripts\makeMusicTrail.py --out templates\BlindSkills\BlindSkills.db >> "!log!" 2>&1
  if errorlevel 0 (
    echo BlindSkills: lessons and their transcripts ...
    echo BlindSkills: python scripts\makeBlindSkills.py "!sPages!\BlindSkills\BlindSkills.md" !sSkillsArgs!>> "!log!"
    python "!sHere!scripts\makeBlindSkills.py" "!sPages!\BlindSkills\BlindSkills.md" !sSkillsArgs!
    if errorlevel 1 (
      echo makeBlindSkills failed. Its log is in logs, named DbDo-makeBlindSkills with the date and time.
      popd & exit /b 1
    )
    set "bSkillsMade=1"
  )
  python "!sDirPrint!" check "%CD%" "template BlindCreations" --in "!sPages!\BlindApps\BlindApps.md" "!sPages!\BlindBooks\BlindBooks.md" "!sPages!\BlindCreators\BlindCreators.md" "!sPages!\BlindPresenters\BlindPresenters.md" scripts\buildBlindCreations.py scripts\makeMusicTrail.py --out templates\BlindCreations\BlindCreations.db >> "!log!" 2>&1
  if errorlevel 1 (
    echo Rebuilding the BlindCreations template, since its directories changed ...
    python "!sHere!scripts\buildBlindCreations.py" "!sPages!" >> "!log!" 2>&1
    if errorlevel 1 (
      echo buildBlindCreations failed. Its log is in logs, named DbDo-buildBlindCreations with the date and time.
      popd & exit /b 1
    )
    set "bCreationsMade=1"
  )
  rem OPENKNOWLEDGE, 14 December 2026, Jamal: "Also create a public, optional db file in the DbDoLibrary". Made from the
  rem Open Knowledge directory the same way, when its page or its builder changed. A MyPages folder without the page yet,
  rem as before its first post, keeps the template as shipped.
  if exist "!sPages!\OpenKnowledge\OpenKnowledge.md" (
    python "!sDirPrint!" check "%CD%" "template OpenKnowledge" --in "!sPages!\OpenKnowledge\OpenKnowledge.md" scripts\makeOpenKnowledge.py scripts\makeMusicTrail.py --out templates\OpenKnowledge\OpenKnowledge.db >> "!log!" 2>&1
    if errorlevel 1 (
      echo Rebuilding the OpenKnowledge template, since its page changed ...
      python "!sHere!scripts\makeOpenKnowledge.py" "!sPages!\OpenKnowledge\OpenKnowledge.md" >> "!log!" 2>&1
      if errorlevel 1 (
        echo makeOpenKnowledge failed. Its log is in logs, named DbDo-makeOpenKnowledge with the date and time.
        popd & exit /b 1
      )
      set "bKnowledgeMade=1"
    )
  ) else (
    echo Directory templates: no OpenKnowledge page in !sPages!, so OpenKnowledge is kept as shipped.>> "!log!"
  )
)
if exist "!sHere!scripts\watchTemplates.py" python "!sHere!scripts\watchTemplates.py" after the makers >nul 2>&1
rem ---- text field types (1 December 2026) ----
rem Browse HTML and Say What Content act at once on a record's one Markdown field with text and ask when there are several, so
rem by Jamal's guideline a short, plain multiline field is TEXTMEMO and Markdown is kept for long or structured text
rem (notes stays Markdown by his choice; empty, it is skipped). scripts\retypeText changes the listed fields' declared
rem type in every template after all the makers have run and before the templates are installed, keeping every value,
rem and warns of any other Markdown field that is short and plain. A failure is reported but does not stop the build.
rem Since 1 December 2026 (night) it also gives marked INTEGERBOOL, a date alone TEXTDATE, and RadioTrail's votes and
rem clicks INTEGER, converting their values; see lRules in the script. The shared lists, data\defs.db, are included.
echo Text field types: python scripts\retypeText.py>> "!log!"
python "!sHere!scripts\retypeText.py"
set "iRetype=!errorlevel!"
echo Text field types: exit code !iRetype!>> "!log!"
if not "!iRetype!"=="0" echo Some template text fields could not be retyped; the log named DbDo-retypeText says which. The build goes on.
rem RETIRED BRAILLEFORUM FILES (26 November 2026). Searches.md and Coverage.md sat beside the template, outside the
rem Homer doc set: the search guide is now the BrailleForum part of help\DbDo.md, and the coverage notes are
rem notes\BrailleForum_Coverage.md, beside the new notes\BrailleForum_Statistics.md. Authors.sql became Writers.sql with
rem the writers table. Each is removed from the template, its installed copy and DbDo's seeded copy, and logged.
for %%D in ("!sHere!templates\BrailleForum" "%LOCALAPPDATA%\DbDo\templates\BrailleForum" "%LOCALAPPDATA%\DbDo\data\BrailleForum") do (
  for %%F in (Searches.md Coverage.md Authors.sql) do (
    if exist "%%~D\%%F" (
      del /f /q "%%~D\%%F" >nul 2>&1
      if exist "%%~D\%%F" (echo Retired BrailleForum file could not be removed: %%~D\%%F>> "!log!") else (echo Retired BrailleForum file removed: %%~D\%%F>> "!log!")
    )
  )
)
rem BRAILLEFORUM IS INSTALLED FOR YOU, APART FROM THE PROGRAM (25 November 2026). The installer leaves it out, so the
rem installed DbDo never listed it in Template Databases (Control+Shift+O). DbDo now reads templates from two places:
rem the shipped ones beside the program and %LOCALAPPDATA%\DbDo\templates, the place a large template is installed apart
rem from the program. This puts the master copy there, only what is newer, leaving out the copy being built and any
rem stray logs; the next time DbDo lists its templates, it seeds its own copy into the data folder as it does any other.
rem robocopy's exit codes below 8 mean success.
for %%M in (AliMazrui Beatles MichaelJackson RollingStones Eagles Doors BrailleForum BrailleMonitor TalkingBookTopics DisabilityEmployment AppHelpGuides PodcastDirectories ConsumerPubs AudioVault DescribedTours AmericanCivics WritingGuides) do (
  if exist "!sHere!templates\%%M\%%M.db" (
    set "sUserTemplates=%LOCALAPPDATA%\DbDo\templates\%%M"
    robocopy "!sHere!templates\%%M" "!sUserTemplates!" /E /XO /XD logs /XF *.building *.db-journal *.db-wal *.db-shm /R:2 /W:2 /NP /NJH /NJS /NDL >> "!log!" 2>&1
    set "iCopy=!errorlevel!"
    if !iCopy! GEQ 8 (
      echo %%M could not be installed in !sUserTemplates!; robocopy said !iCopy!. The log has its words.
      echo %%M install: robocopy exit code !iCopy!, a failure>> "!log!"
      popd & exit /b 1
    ) else (
      rem Robocopy's 0 means nothing to copy and 1 means files were copied: both are success, so the log says so in words.
      if !iCopy! EQU 0 (>> "!log!" echo %%M install: !sUserTemplates! already current, robocopy 0) else (>> "!log!" echo %%M install: !sUserTemplates! updated, robocopy !iCopy! means success)
    )
  )
)
rem THE TEMPLATES AND THEIR COMPANION FILES ARE CHECKED TOGETHER (12 October 2026).
rem An audit found every database healthy and 13 of 22 shipped SQL statements
rem failing on them. scripts\checkTemplates repairs what DbDo's conventions settle
rem (edited triggers, unique prime indexes, relationship kinds, duplicate records),
rem writes RadioTrail.schema, then runs every SQL statement, setting and report on
rem the database it ships with. Any failure stops the build here.
rem WHAT EACH FIELD IS FOR (3 November 2026): templates\fieldDescriptions.inix holds one sentence per
rem field, and scripts\describeFields writes them into every template's defs table, which Shift+F1 reads
rem in the record, new-record and filter forms. A sentence someone wrote by hand is never replaced.
rem EVERY TEMPLATE SHOWS EVERY FEATURE (8 December 2026, Jamal: "at least one report, one script, one statistics
rem example, and one graphics example ... each db is a single file package that illustrates each important feature of
rem DbDo"). scripts\templateExtras writes, beside each template's database, a Statistics- and a Graphics- example script,
rem and a report.inix and a saved question when the template has none of its own; a file made by hand is never touched.
rem It runs before describeFields, which packs the files into each database, and before the template check, which makes
rem the views a generated report may read and checks every report and example. A failure is logged; the build goes on.
rem PICTURES FOR THE TABLES THAT KNOW THEIR WIKIDATA ITEMS (20 December 2026, Jamal: "Clearly distinguish ... the
rem optional, image field, and the standard, url field"). scripts\addImages gives each template table with a wikidata
rem field an image field, TEXTURL, filled with its records' free pictures from Wikimedia Commons; url stays the page about
rem the record. It runs before the field descriptions and the template check, which describe the new field, put it in
rem the table's order and have the edited trigger watch it. Up to ten minutes asking Wikidata; a failure is logged and
rem the build goes on, since a picture is never needed for a database to work.
echo Images: python scripts\addImages.py --seconds 600 >> "!log!"
python "!sHere!scripts\addImages.py" --seconds 600
echo Images: exit code !errorlevel!>> "!log!"
echo Template examples: python scripts\templateExtras.py >> "!log!"
python "!sHere!scripts\templateExtras.py"
echo Template examples: exit code !errorlevel!>> "!log!"
echo Field descriptions: python scripts\describeFields.py >> "!log!"
python "!sHere!scripts\describeFields.py"
set "iDescribed=!errorlevel!"
echo Field descriptions: exit code !iDescribed!>> "!log!"
if not "!iDescribed!"=="0" (
  echo The field descriptions could not be written. Their log is in logs, named DbDo-describeFields with the date and time.
  popd & exit /b 1
)
echo Checking the templates ...
echo Template check: python scripts\checkTemplates.py --repair --schema RadioTrail >> "!log!"
python "!sHere!scripts\checkTemplates.py" --repair --schema RadioTrail
set "iTemplates=!errorlevel!"
echo Template check: exit code !iTemplates!>> "!log!"
if not "!iTemplates!"=="0" (
  echo The template check failed. Its log is in logs, named DbDo-checkTemplates with the date and time.
  popd & exit /b 1
)
rem THE LIBRARY, CYCLE 1: MEASURE ONLY (29 November 2026, Jamal: "design a way that a DbDo user can manage public dbs
rem available as releases in the DbDo github space", plan DbDoLibrary_Claude1.md). The kit's publishLibrary measures each
rem database configs\Library.inix names -- its size, the zip that would be published, its content fingerprint and its
rem license, source and version facts -- and writes the registry it would publish to results\DbDoLibrary-preview.inix.
rem Nothing is sent to GitHub. data\library.inix keeps the fingerprints, so the next build shows whether they hold still.
rem A measure never stops the build.
if exist "!sHere!scripts\publishLibrary.py" (
  echo Library: python scripts\publishLibrary.py>> "!log!"
  python "!sHere!scripts\publishLibrary.py" "%CD%"
  echo Library: exit code !errorlevel!>> "!log!"
)
rem A DIRECTORY TEMPLATE IS RECORDED AFTER THE LIBRARY STEP (7 December 2026). It was recorded right after the template
rem check, and then publishLibrary stamped its library version into it, since a rebuilt database has none; the next build
rem found it "changed since it was made" and rebuilt it, publishLibrary stamped it again, and so on: BlindSkills was rebuilt
rem in every build, the installer was rebuilt for it, and push committed a new copy each cycle. Recorded here, the
rem stamped copy is the one remembered.
if "!bSkillsMade!"=="1" python "!sDirPrint!" record "%CD%" "template BlindSkills" --in "!sPages!\BlindSkills\BlindSkills.md" scripts\makeBlindSkills.py scripts\makeMusicTrail.py --out templates\BlindSkills\BlindSkills.db >> "!log!" 2>&1
if "!bCreationsMade!"=="1" python "!sDirPrint!" record "%CD%" "template BlindCreations" --in "!sPages!\BlindApps\BlindApps.md" "!sPages!\BlindBooks\BlindBooks.md" "!sPages!\BlindCreators\BlindCreators.md" "!sPages!\BlindPresenters\BlindPresenters.md" scripts\buildBlindCreations.py scripts\makeMusicTrail.py --out templates\BlindCreations\BlindCreations.db >> "!log!" 2>&1
if "!bKnowledgeMade!"=="1" python "!sDirPrint!" record "%CD%" "template OpenKnowledge" --in "!sPages!\OpenKnowledge\OpenKnowledge.md" scripts\makeOpenKnowledge.py scripts\makeMusicTrail.py --out templates\OpenKnowledge\OpenKnowledge.db >> "!log!" 2>&1
if exist "!sHere!scripts\watchTemplates.py" python "!sHere!scripts\watchTemplates.py" after the library measure >nul 2>&1
rem FULL-TEXT SEARCH THROUGH DbDo'S DRIVER IS TESTED EVERY BUILD (25 November 2026, Jamal: "incorporate tests, with
rem catch guards, in the build_release process, so that you can learn from the results of one cycle to improve the
rem next one"). Python's SQLite has FTS5; whether the SQLite3 ODBC Driver's does is what scripts\probeOdbcFts finds
rem out, with BrailleForum's own searches on a copy. It never stops the build: its log is the next cycle's evidence.
if exist "!sHere!scripts\probeOdbcFts.ps1" (
  echo ODBC full-text probe: powershell -File scripts\probeOdbcFts.ps1 >> "!log!"
  powershell -NoProfile -ExecutionPolicy Bypass -File "!sHere!scripts\probeOdbcFts.ps1" "!sHere:~0,-1!"
  echo ODBC full-text probe: exit code !errorlevel!, which never stops the build>> "!log!"
)

rem Tools the kit has retired or renamed, and DbDo's own near-duplicates of
rem them. Similar names are how the wrong tool gets run: makeTutorial beside
rem makeTutorials, cleanDir beside tidy, sayTutorial beside buildTutorials.
rem Since kit 1.42 the kit's scripts have plain names (checkHomerApp is check,
rem gitPush is push, gitUnpushed is unpushed, homerFinish is finish,
rem homerInstall is installCommon, homerTidy is tidy, tagRelease is release);
rem the old copies go, so an old name typed from habit fails at once rather
rem than running a stale tool. testAsk measured Ask the Table, the voice query
rem feature dropped on 23 November 2026 as not worth its narrow use.
for %%F in (checkHomerApp.cmd checkHomerApp.py cleanDir.cmd cleanDir.py gitPush.cmd gitRelease.cmd gitUnpushed.cmd gitUnpushed.py homerFinish.cmd homerInstall.cmd homerPolicy.py homerTidy.cmd homerTidy.py installTools.cmd makeTutorial.cmd makeTutorial.py sayTutorial.cmd sayTutorial.py tagRelease.cmd tagRelease.ps1 testAsk.cmd testAsk.py tidyRepo.cmd tidyRepo.py) do (
  if exist "scripts\%%F" del /q "scripts\%%F"
)
if exist "notes\DbDo_AskTable.md" del /q "notes\DbDo_AskTable.md" && echo Retired note removed: notes\DbDo_AskTable.md, Ask the Table being dropped >> "!log!"
echo Refreshed the kit's tools into scripts. >> "!log!"

rem ---- the assemblies the Homer modules need ----
rem A shared module can need an assembly reference as well as another module.
rem Inix.cs reads and writes .xlsx files, which are zip archives, so it uses
rem System.IO.Compression. csc does not resolve that from csc.rsp, and the
rem failure reads as though the type were missing rather than the reference:
rem
rem   error CS0246: The type or namespace name 'ZipArchive' could not be found
rem
rem The kit's own build template passes these, and now so does this one. Each
rem module states what it needs in an ASSEMBLIES line at the top of its file.
set "homerRefs=/reference:System.IO.Compression.dll /reference:System.IO.Compression.FileSystem.dll"
set "homerRefs=!homerRefs! /reference:System.Core.dll /reference:System.Net.Http.dll"
set "homerRefs=!homerRefs! /reference:System.Web.Extensions.dll"

rem ---- Handlebars.Net, for the report language (kit 1.450.0, 11 December 2026) ---------------------------------
rem Jamal asked for reports written as Markdown with Handlebars tags. The kit's ReportTemplate.cs is that language, and
rem Handlebars.Net (MIT) is its engine. PINNED AT 2.1.4: its .NET Framework 4.6 build needs only System.ValueTuple,
rem which exec already holds for PdfPig; 2.1.6 and later ship .NET Standard only, which on .NET Framework would bring
rem System.Text.Json and its chain of assemblies. Raise it deliberately, and change this comment when you do. Fetched
rem before PdfPig, so getPdfPig's DbDo.exe.config carries its binding redirect too.
>> "!log!" echo Handlebars.Net: !homerDev!\scripts\getNuGet.ps1 -Id Handlebars.Net -Version 2.1.4 -Dll Handlebars.dll
powershell -NoProfile -ExecutionPolicy Bypass -File "!homerDev!\scripts\getNuGet.ps1" -Id Handlebars.Net -Version 2.1.4 -Dll Handlebars.dll >> "!log!" 2>&1
>> "!log!" echo Ran: getNuGet Handlebars.Net, exit code !errorlevel!
if not exist "exec\Handlebars.dll" (
  echo Handlebars.Net could not be fetched, so reports could not be run. The log says what was tried.
  >> "!log!" echo ERROR: exec\Handlebars.dll missing after getNuGet
  goto :build_failed
)

rem ---- PdfPig, for the kit's own PdfReader (kit 1.88.0; DbDo from 22 October 2026) -------------------
rem Every converting Homer app reads a PDF with the kit's PdfReader, the one technique;
rem PdfPig (Apache 2.0) is what it reads with. The kit's getPdfPig fetches it, pinned, with
rem every assembly it needs, into exec, and writes the program's .exe.config with the binding
rem redirects they need -- HomerScribe's proven way. nuget.exe is used when present, and
rem nuget.org directly when not.
where nuget >nul 2>&1
if not errorlevel 1 (
  >> "!log!" echo Asking nuget for PdfPig and its dependencies
  nuget install PdfPig -Version 0.1.16 -OutputDirectory work\packages -ExcludeVersion -NonInteractive -DependencyVersion Highest >> "!log!" 2>&1
)
rem The kit's own copy is run, not the one refreshed into scripts: some builds refresh their
rem kit scripts after compiling, when this step has already run (2htm, FileDir, 22 October 2026).
if not exist "!homerDev!\scripts\getPdfPig.ps1" (
  echo The kit has no scripts\getPdfPig.ps1. Update HomerDev to !kitNeeded! or later.
  >> "!log!" echo ERROR: !homerDev!\scripts\getPdfPig.ps1 missing
  goto :build_failed
)
powershell -NoProfile -ExecutionPolicy Bypass -File "!homerDev!\scripts\getPdfPig.ps1" -App "DbDo" -Base "DbDo.exe.config" >> "!log!" 2>&1
>> "!log!" echo Ran: getPdfPig, exit code !errorlevel!
set "pdfDll="
if exist "exec\pdfpig.name" set /p pdfDll=<exec\pdfpig.name
if not defined pdfDll (
  echo PdfPig could not be found or fetched, so PDFs could not be read. The log says what was tried.
  >> "!log!" echo ERROR: PdfPig could not be found or fetched
  goto :build_failed
)
if not exist "exec\DbDo.exe.config" (
  echo DbDo.exe.config was not written, so PDFs would fail at run time. The log says why.
  >> "!log!" echo ERROR: exec\DbDo.exe.config missing
  goto :build_failed
)
for %%F in (exec\*PdfPig*.dll) do set "homerRefs=!homerRefs! /reference:"%%~fF""
set "homerRefs=!homerRefs! /reference:"%CD%\exec\Handlebars.dll""
rem The companions are named bare, so each is found in exec by its full path there; %%~fF
rem would resolve a bare name against the project folder (BatCon's first build, 22 October 2026).
for %%F in (Microsoft.Bcl.HashCode.dll System.Buffers.dll System.Memory.dll System.Numerics.Vectors.dll System.Runtime.CompilerServices.Unsafe.dll System.ValueTuple.dll) do if exist "exec\%%F" set "homerRefs=!homerRefs! /reference:"%CD%\exec\%%F""
>> "!log!" echo PdfPig: !pdfDll! and its companions referenced from exec
rem DbDo authors DbDo.exe.config; getPdfPig started from it, so the installer ships exec's.
echo Homer references: !homerRefs! >> "!log!"

rem ---- remove the local copies the kit has replaced ----
rem An archive unpacked over this folder adds and replaces; it never deletes.
rem So the old Inix.cs, Lbc.cs, Say.cs and Web.cs would sit here looking
rem authoritative while nothing compiled them. Each goes only when the kit has
rem its replacement, so nothing is deleted without a copy already in place.
for %%f in (Inix.cs Lbc.cs Say.cs Web.cs) do (
  if exist "%%f" if exist "!homerDev!\exec\CSharp\%%f" (
    del /f /q "%%f"
    echo REPLACED BY THE KIT: %%f >> "!log!"
  )
)

rem ---- NOTHING CHANGED, NOTHING BUILT (12 October 2026) ----
rem A cycle with nothing to change compiled DbDo.exe and DbDo.dll, took a new
rem number, built a new installer and published a new release every time. Now the
rem build asks first, after the templates are repaired, whether anything DbDo ships
rem has changed since its last success: what the program is made from (DbDo.cs,
rem DbDo.js, 2db.cs, the icon and manifest, build.cmd, version.txt and the kit
rem classes it compiles in) and what the installer packs (the .iss, the kit's
rem component table, and the folders it ships). If nothing has, the program and the
rem installer stay as they are, with their number, and release finds that version
rem already published. If anything has -- a help page, a template -- the build is
rem the full one with a new number, so the change reaches users in a new release.
rem The kit's one fingerprint store decides (scripts\fingerprint.py in the kit,
rem exec\fingerprints.json here). "build fresh" builds regardless.
set "bNothingChanged="
set "sFingerprint=!homerDev!\scripts\fingerprint.py"
set "lsProgramInputs=DbDo.cs DbDoMacros.cs DbDoLibrary.cs DbDo.js DbDo.ico DbDo.manifest 2db.cs build.cmd version.txt !homerSources!"
rem WHAT THE INSTALLER LEAVES OUT IS NOT ITS INPUT (27 November 2026, the first build of the personal databases): the
rem whole templates and data folders were inputs, so rebuilding AppHelpGuides.db (555 MB) or PodcastDirectories.db, which
rem the installer excludes, made a new installer for nothing, and push and release, which read every input again under
rem HomerVerify, read those databases too. Each folder of templates and data is an input unless it is one the installer
rem excludes, listed once here; the files at their tops still are.
set "sUnshipped= BrailleForum BrailleMonitor AppHelpGuides PodcastDirectories ConsumerPubs AudioVault DescribedTours AmericanCivics WritingGuides "
set "lsSetupInputs=DbDo_setup.iss "!homerDev!\Templates\HomerComponents.iss" version.txt exec help scripts"
if exist "configs" set "lsSetupInputs=!lsSetupInputs! configs"
for %%R in (templates data) do if exist "%%R" (
  for %%F in ("%%R\*") do set "lsSetupInputs=!lsSetupInputs! "%%R\%%~nxF""
  for /d %%D in ("%%R\*") do if "!sUnshipped: %%~nxD =!"=="!sUnshipped!" set "lsSetupInputs=!lsSetupInputs! "%%R\%%~nxD""
)
echo Installer inputs: !lsSetupInputs!>> "!log!"
for %%f in (License.md License.htm ReadMe.md ReadMe.htm DbDo.ico) do if exist "%%f" set "lsSetupInputs=!lsSetupInputs! %%f"
rem ---- the spoken tutorials, decided by fingerprint, before deciding what changed ----
rem THE TUTORIALS FIRST, AND BY FINGERPRINT (29 November 2026, Jamal: "Give me DbDo.zip with whatever you need in the
rem build_release process to complete and verify tutorials"). The step further down decided by file dates whether a walk
rem needed speaking, and an unzip sets those dates, so after walks 0, 7 and 9 changed nobody could tell from the logs
rem whether they were spoken again; the build said only "Tutorials already built and current". Now buildTutorials runs on
rem every ordinary build: it compares each walk's fingerprint (its text and the voices) with the one its recording was
rem spoken from, speaks only what differs, and writes Tutorials.md, the feed and the playlist; with nothing to speak it
rem takes seconds. It runs here, before the check of what changed, so that new audio counts as a change and gets a new
rem version and installer, rather than sitting beside an installer that ships the old recording. Then the kit's
rem verifyTutorials (1.323.0) proves each recording was spoken from its walk as it stands and that the transcript, feed
rem and playlist match, and the build stops if not: a tutorial that says other words than its transcript is a defect.
rem An acceptance build speaks nothing, as before, and verifies nothing, since it ships nothing.
set "bTutorialsChecked="
if not defined HomerAcceptance if exist "help\Tutorial_*.inix" if exist "!sHere!scripts\buildTutorials.cmd" (
  echo Checking the spoken tutorials; a walk that changed is spoken again, which can take a while...
  echo Tutorials: running buildTutorials -build; fingerprints decide what is spoken >> "!log!"
  call "!sHere!scripts\buildTutorials.cmd" -build
  set "iTut=!errorlevel!"
  echo Tutorials: buildTutorials exit code !iTut! >> "!log!"
  if not "!iTut!"=="0" (
    echo ERROR: the tutorials were not built; see logs\DbDo-tutorials-*.log >> "!log!"
    echo The tutorials were not built, so the build stops. The tutorial log in logs names why.
    popd
    exit /b 1
  )
  echo Tutorials: python scripts\verifyTutorials.py >> "!log!"
  python "!sHere!scripts\verifyTutorials.py" "%CD%"
  set "iVerify=!errorlevel!"
  echo Tutorials: verifyTutorials exit code !iVerify! >> "!log!"
  if not "!iVerify!"=="0" (
    echo ERROR: the tutorials did not pass verifyTutorials; see logs\DbDo-verifyTutorials-*.log >> "!log!"
    echo The tutorials did not pass their check, so the build stops. Its log in logs names each problem.
    popd
    exit /b 1
  )
  set "bTutorialsChecked=1"
)
if /i "%~1"=="fresh" goto :changesChecked
if not exist "!sFingerprint!" goto :changesChecked
if not exist DbDo_setup.exe goto :changesChecked
python "!sFingerprint!" check "%CD%" "program DbDo" --in !lsProgramInputs! --out exec\DbDo.exe exec\DbDo.dll >> "!log!" 2>&1
if errorlevel 1 goto :changesChecked
python "!sFingerprint!" check "%CD%" "installer DbDo" --in !lsSetupInputs! --out DbDo_setup.exe >> "!log!" 2>&1
if errorlevel 1 goto :changesChecked
set "bNothingChanged=1"
echo Nothing DbDo ships has changed since its last build, so nothing is built again.
>> "!log!" echo Unchanged: exec\DbDo.exe, exec\DbDo.dll and DbDo_setup.exe are current with every input; not compiled, version kept
:changesChecked

rem ---- version: version.txt is the SINGLE source of truth ----
rem The version lives in version.txt: one line, nothing else.  It is incremented
rem here, BEFORE anything is compiled, because both the program and the installer
rem bake the number in:
rem   * this script generates Version.cs from it, so the running program reports it
rem   * DbDo_setup.iss reads version.txt directly (see its #define AppVersion), so the
rem     installer is stamped with it
rem   * scripts\release tags the release with it
rem All three therefore always agree, which is what Elevate Version (F11) needs.
rem The .iss contains NO version number, so an old copy of it cannot rewind one.
rem
rem Pass "nobump" to recompile without taking a new number: build.cmd nobump
rem Pass "fresh" to build everything even when nothing has changed: build.cmd fresh
if not exist "version.txt" (
  echo ERROR: version.txt not found. It must hold the current version, e.g. 1.0.0
  echo ERROR: version.txt not found. >> "!log!"
  popd
  exit /b 1
)
set "ver="
set /p ver=<version.txt
rem strip stray spaces; a version number never contains one
set "ver=!ver: =!"
if "!ver!"=="" (
  echo ERROR: version.txt is empty.
  echo ERROR: version.txt is empty. >> "!log!"
  popd
  exit /b 1
)

rem THE VERSION MUST BE THIS APP'S. A kit unarchived into the app's folder put
rem the kit's version.txt in place of the app's (6 October 2026: 1.53.2 where
rem 1.0.228 belonged), and the next build would have bumped the wrong series.
rem The last published tag is the app's own number: when version.txt's first two
rem parts differ from the tag's, the tag wins, and the log says so.
set "tagVer="
for /f "usebackq delims=" %%t in (`git describe --tags --abbrev^=0 2^>nul`) do set "tagVer=%%t"
rem A NEW APP HAS NO TAG YET (1.80.3): with tagVer undefined, cmd turns !tagVer:v=!
rem into the literal "v=", which then won over version.txt and made the version
rem "v=.0.1" (the first BatCon's build, 19 October 2026). So the v is stripped only
rem from a tag that exists, and a tag of anything but digits and dots is ignored.
if defined tagVer set "tagVer=!tagVer:v=!"
if defined tagVer for /f "delims=0123456789." %%x in ("!tagVer!") do set "tagVer="
if not "!tagVer!"=="" (
  for /f "tokens=1,2 delims=." %%a in ("!ver!") do set "verSeries=%%a.%%b"
  for /f "tokens=1,2 delims=." %%a in ("!tagVer!") do set "tagSeries=%%a.%%b"
  set "kitVerNow="
  for /f "usebackq delims=" %%k in ("!homerDev!\version.txt") do if not defined kitVerNow set "kitVerNow=%%k"
  set "kitVerNow=!kitVerNow: =!"
  rem ONLY A VERSION THAT IS THE KIT'S IS PUT BACK. An intended change of series --
  rem 2.0.0 after 1.0.244 -- keeps; a version.txt that holds the kit's own number,
  rem as a HomerDev.zip unarchived here leaves it, goes back to the tag (audit of
  rem 8 October 2026, which read the earlier test as too broad; it was).
  if not "!verSeries!"=="!tagSeries!" if "!ver!"=="!kitVerNow!" (
    echo version.txt held !ver!, the kit's own number, not this app's; the last published tag is !tagVer!, so that is the version now.
    echo version.txt held !ver!, not this app's series; set to the last published tag !tagVer! >> "!log!"
    > version.txt echo !tagVer!
    set "ver=!tagVer!"
  )
)

if defined bNothingChanged (
  echo Version: !ver! ^(nothing changed: keeping the current number^)
  echo Version: !ver! ^(kept: nothing changed^) >> "!log!"
) else if /i "%~1"=="nobump" (
  echo Version: !ver! ^(nobump: keeping the current number^)
  echo Version: !ver! ^(nobump^) >> "!log!"
) else (
  call :takeNextVersion
)

rem ---- generate Version.cs from version.txt ----
rem Version.cs is generated output: do not edit it, and keep it out of git.
> Version.cs echo // Generated by build.cmd from version.txt.  Do not edit; do not commit.
>> Version.cs echo public static class BuildVersion
>> Version.cs echo {
>> Version.cs echo     public const string Version = "!ver!";
>> Version.cs echo }

rem ---- locate csc.exe ----
rem Prefer Roslyn from Visual Studio Build Tools / VS 2022/2019, fall
rem back to legacy csc bundled with the Framework runtime.
set "csc="
rem ---- the previous installer goes first (9 October 2026) --------------------
rem A build that stopped before the installer step -- a compile error, say -- left
rem the last build's DbDo_setup.exe in place, and installing it looked like
rem installing this build. It is removed before anything compiles, so a failed
rem build leaves no installer at all rather than an old one that seems new.
if not defined bNothingChanged if exist DbDo_setup.exe (
  del /f /q DbDo_setup.exe
  >> "!log!" echo Removed the previous DbDo_setup.exe before compiling
)

if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files (x86)\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\Professional\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files (x86)\Microsoft Visual Studio\2022\Professional\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files (x86)\Microsoft Visual Studio\2022\Enterprise\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files (x86)\Microsoft Visual Studio\2022\Enterprise\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe" set "csc=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\MSBuild\Current\Bin\Roslyn\csc.exe"
if not defined csc if exist "%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" set "csc=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not defined csc if exist "%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\csc.exe" set "csc=%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\csc.exe"

if defined csc goto :have_csc
echo ERROR: No csc.exe found. >> "!log!"
echo ERROR: No csc.exe found. Repair .NET Framework or install VS Build Tools.
popd
exit /b 1

:have_csc
echo C# compiler: !csc! >> "!log!"

rem ---- version note ----
rem DbDo used to bump DbDo.cs and then copy the number into DbDo_setup.iss.
rem That direction is retired: the .iss is now the single source of truth, the
rem bump happens inline above, and Version.cs carries the number into DbDo.cs
rem (BuildVersion.Version).  The old bumpVersion.ps1 and syncIssVersion.ps1 are
rem no longer used and may be deleted.

rem ---- locate UIA reference assemblies ----
rem v1.0.87 adds native UIA dispatch (NotificationHostControl /
rem AnnouncerProvider / UiaNative), which requires:
rem   UIAutomationProvider.dll  (IRawElementProviderSimple interface)
rem   UIAutomationTypes.dll     (AutomationNotificationKind / Processing)
rem
rem csc does not auto-resolve these from csc.rsp, so we pass them as
rem /reference: with full paths. Two probe locations, in priority order:
rem
rem   1. .NET Framework 4.8 Developer Pack reference assemblies (most
rem      machines that have csc also have these): C:\Program Files (x86)
rem      \Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8\.
rem      This is the recommended source -- the reference-assembly DLLs
rem      are metadata-only and what csc is designed to bind against.
rem
rem   2. GAC runtime DLLs as fallback: %WINDIR%\Microsoft.NET\assembly
rem      \GAC_MSIL\<assembly>\v4.0_4.0.0.0__31bf3856ad364e35\<assembly>.dll.
rem      Always present on Windows 10+. csc accepts them as references
rem      even though they're the actual runtime images.
rem
rem If neither source is reachable, we abort with a clear message.
set "uiaProv="
set "uiaTypes="
set "refDir=C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.8"
if exist "!refDir!\UIAutomationProvider.dll" set "uiaProv=!refDir!\UIAutomationProvider.dll"
if exist "!refDir!\UIAutomationTypes.dll"    set "uiaTypes=!refDir!\UIAutomationTypes.dll"

rem Fallback to .NET Framework 4.7.2 / 4.7.1 / 4.7 / 4.6.2 reference
rem assemblies if 4.8 isn't installed. The API surface for these two
rem assemblies has been stable since 4.5.
if not defined uiaProv (
    for %%v in (v4.7.2 v4.7.1 v4.7 v4.6.2 v4.6.1 v4.6 v4.5.2 v4.5.1 v4.5) do (
        if not defined uiaProv if exist "C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\%%v\UIAutomationProvider.dll" set "uiaProv=C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\%%v\UIAutomationProvider.dll"
        if not defined uiaTypes if exist "C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\%%v\UIAutomationTypes.dll" set "uiaTypes=C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\%%v\UIAutomationTypes.dll"
    )
)

rem Fallback to the GAC runtime DLLs. Always present on Windows 10+.
if not defined uiaProv if exist "%SystemRoot%\Microsoft.NET\assembly\GAC_MSIL\UIAutomationProvider\v4.0_4.0.0.0__31bf3856ad364e35\UIAutomationProvider.dll" set "uiaProv=%SystemRoot%\Microsoft.NET\assembly\GAC_MSIL\UIAutomationProvider\v4.0_4.0.0.0__31bf3856ad364e35\UIAutomationProvider.dll"
if not defined uiaTypes if exist "%SystemRoot%\Microsoft.NET\assembly\GAC_MSIL\UIAutomationTypes\v4.0_4.0.0.0__31bf3856ad364e35\UIAutomationTypes.dll" set "uiaTypes=%SystemRoot%\Microsoft.NET\assembly\GAC_MSIL\UIAutomationTypes\v4.0_4.0.0.0__31bf3856ad364e35\UIAutomationTypes.dll"

if not defined uiaProv (
    echo ERROR: UIAutomationProvider.dll could not be located. >> "!log!"
    echo Checked Reference Assemblies for .NET Framework 4.5 through 4.8 >> "!log!"
    echo and the .NET 4.0 GAC under %SystemRoot%\Microsoft.NET\assembly. >> "!log!"
    echo ERROR: UIAutomationProvider.dll not found. Install the .NET
    echo Framework 4.8 Developer Pack from
    echo   https://dotnet.microsoft.com/download/dotnet-framework/net48
    echo or repair .NET Framework via Settings ^> Apps.
    popd
    exit /b 1
)
if not defined uiaTypes (
    echo ERROR: UIAutomationTypes.dll could not be located. >> "!log!"
    echo Checked Reference Assemblies for .NET Framework 4.5 through 4.8 >> "!log!"
    echo and the .NET 4.0 GAC under %SystemRoot%\Microsoft.NET\assembly. >> "!log!"
    echo ERROR: UIAutomationTypes.dll not found. Install the .NET
    echo Framework 4.8 Developer Pack from
    echo   https://dotnet.microsoft.com/download/dotnet-framework/net48
    echo or repair .NET Framework via Settings ^> Apps.
    popd
    exit /b 1
)
echo UIAutomationProvider: !uiaProv! >> "!log!"
echo UIAutomationTypes:    !uiaTypes! >> "!log!"

rem ---- locate jsc.exe ----
rem jsc.exe lives only in the Framework folder; there is no Roslyn
rem JScript compiler. Prefer 64-bit, fall back to 32-bit.
set "jsc="
if exist "%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\jsc.exe" set "jsc=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\jsc.exe"
if not defined jsc if exist "%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\jsc.exe" set "jsc=%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\jsc.exe"

if defined jsc goto :have_jsc
echo ERROR: No jsc.exe found. >> "!log!"
echo ERROR: No jsc.exe found at %%SystemRoot%%\Microsoft.NET\Framework64\v4.0.30319\.
echo This file ships with the .NET Framework. Try repairing .NET Framework.
popd
exit /b 1

:have_jsc
echo JScript compiler: !jsc! >> "!log!"
echo Using compilers:
echo   C#:      !csc!
echo   JScript: !jsc!
echo. >> "!log!"

rem ---- EVERYTHING BINARY IS MADE IN exec\ ----
rem
rem The development folder mirrors the installed one: sources and build files at
rem the top, and each thing the program runs from in the folder it is installed
rem to. So the libraries are fetched into exec\, and DbDo.exe, DbDo.dll and the
rem importers are compiled into it. The sources are named by full path from
rem here, so nothing about them moves. To try a build, run exec\DbDo.exe.
if not exist "!sHere!exec" mkdir "!sHere!exec"
pushd "!sHere!exec"
echo Binaries go to: %CD% >> "!log!"

rem ---- the NVDA controller client, from the kit (kit 1.74.0) ---------
rem DbDo's direct speech to NVDA needs nvdaControllerClient.dll beside the
rem program. This build used to download it from NV Access, whose address
rem carries the NVDA release number and dies every few months; on 18 October
rem 2026 it returned 404 and the installer build stopped. The kit carries the
rem one 64-bit copy, and every Homer app's build copies it from there.
set "nvdaDll=nvdaControllerClient.dll"
if not exist "!homerDev!\exec\%nvdaDll%" (
    echo ERROR: the kit at !homerDev! has no exec\%nvdaDll%. Unzip the latest HomerDev.zip, then build again.
    echo ERROR: !homerDev!\exec\%nvdaDll% is missing.>> "!log!"
    goto :build_failed
)
rem A RUNNING DbDo HOLDS THE DLL (26 November 2026): check's build ran while a DbDo window was open, and the copy failed
rem with "being used by another process" though the copy in exec was already the kit's. When the files are the same,
rem nothing needs copying, and the build goes on.
set "bNvdaSame="
if exist "%nvdaDll%" fc /b "!homerDev!\exec\%nvdaDll%" "%nvdaDll%" >nul 2>&1 && set "bNvdaSame=1"
if defined bNvdaSame echo NVDA controller client in exec is already the kit's; not copied.>> "!log!"
if not defined bNvdaSame copy /y "!homerDev!\exec\%nvdaDll%" "%nvdaDll%" >nul
if errorlevel 1 (
    echo ERROR: could not copy %nvdaDll% from the kit.
    echo ERROR: copy of !homerDev!\exec\%nvdaDll% into exec failed.>> "!log!"
    goto :build_failed
)
echo NVDA controller client copied from the kit into exec.>> "!log!"

rem ---- the kit's conversion routes, beside the program (19 October 2026) ----
rem Conversion reads exec\conversions.inix to choose the way for each conversion;
rem without it nothing converts, so a missing table stops the build here.
if not exist "!homerDev!\exec\conversions.inix" (
    echo ERROR: the kit at !homerDev! has no exec\conversions.inix. Unzip the latest HomerDev.zip, then build again.
    echo ERROR: !homerDev!\exec\conversions.inix is missing.>> "!log!"
    goto :build_failed
)
copy /y "!homerDev!\exec\conversions.inix" "conversions.inix" >nul
if errorlevel 1 (
    echo ERROR: could not copy conversions.inix from the kit.
    echo ERROR: copy of !homerDev!\exec\conversions.inix into exec failed.>> "!log!"
    goto :build_failed
)
echo conversions.inix copied from the kit into exec.>> "!log!"

rem ---- fetch Newtonsoft.Json.dll if missing (JSON / .ipynb support) ----
rem DbDo references Newtonsoft.Json (Json.NET, MIT license) for JSON
rem import/export, and for parsing Jupyter .ipynb notebooks. The DLL is
rem pulled from nuget.org (the official NuGet flat-container URL); the
rem net45 build, which runs on .NET 4.8, is extracted next to DbDo.exe.
set "jsonDll=Newtonsoft.Json.dll"
set "jsonVer=13.0.3"
set "jsonUrl=https://api.nuget.org/v3-flatcontainer/newtonsoft.json/13.0.3/newtonsoft.json.13.0.3.nupkg"
if exist "%jsonDll%" goto :have_json_dll

echo Fetching %jsonDll% ...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$tmpZip = Join-Path $env:TEMP 'newtonsoft_json.zip';" ^
  "$tmpDir = Join-Path $env:TEMP 'newtonsoft_json';" ^
  "if (Test-Path $tmpZip) { Remove-Item -Force $tmpZip };" ^
  "if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir };" ^
  "Invoke-WebRequest -Uri '%jsonUrl%' -OutFile $tmpZip -UseBasicParsing;" ^
  "Expand-Archive -Path $tmpZip -DestinationPath $tmpDir;" ^
  "$dll = $null;" ^
  "foreach ($tf in @('net45','net46','net48','netstandard2.0')) {" ^
  "  $p = Join-Path $tmpDir ('lib\' + $tf + '\Newtonsoft.Json.dll');" ^
  "  if (Test-Path $p) { $dll = $p; break }" ^
  "}" ^
  "if ($null -eq $dll) {" ^
  "  $dll = Get-ChildItem -Path $tmpDir -Recurse -Filter 'Newtonsoft.Json.dll' | Select-Object -First 1 -ExpandProperty FullName;" ^
  "}" ^
  "if ($null -eq $dll) { throw 'Newtonsoft.Json.dll not found in package' };" ^
  "Copy-Item -Path $dll -Destination '%jsonDll%' -Force;" ^
  "Remove-Item -Force $tmpZip;" ^
  "Remove-Item -Recurse -Force $tmpDir;" >> "!log!" 2>&1
if errorlevel 1 (
    echo WARNING: Newtonsoft.Json download failed; see %log%.
    echo Manual fallback: download newtonsoft.json.%jsonVer%.nupkg from
    echo   https://www.nuget.org/packages/Newtonsoft.Json/%jsonVer%
    echo rename it to .zip, and copy lib\net45\Newtonsoft.Json.dll next to DbDo.exe.
)
:have_json_dll

rem ---- fetch NPOI + SharpZipLib + BouncyCastle (native .xlsx open/edit/save) ----
rem DbDo edits .xlsx via NPOI (Apache-2.0) + SharpZipLib (MIT) + BouncyCastle
rem (MIT). getDbDoDeps.ps1 downloads these managed DLLs (TLS 1.2, exact pinned
rem versions) into this folder and is idempotent. It runs AFTER the Newtonsoft
rem block on purpose: when Newtonsoft.Json.dll already exists, that blocks
rem guard does goto :have_json_dll, so anything placed before the label would be
rem skipped. The hard guard below stops the build with a clear message instead
rem of letting csc emit six CS0006 "Metadata file not found" errors.
if exist "NPOI.dll" if exist "NPOI.OOXML.dll" if exist "NPOI.OpenXml4Net.dll" if exist "NPOI.OpenXmlFormats.dll" if exist "ICSharpCode.SharpZipLib.dll" if exist "BouncyCastle.Crypto.dll" goto :have_npoi
echo Fetching NPOI 2.5.6, SharpZipLib 1.3.3, BouncyCastle 1.8.9 ...
powershell -NoProfile -ExecutionPolicy Bypass -File "!sHere!getDbDoDeps.ps1" >> "!log!" 2>&1
rem Wherever the fetch put them, they belong here.
for %%D in (NPOI.dll NPOI.OOXML.dll NPOI.OpenXml4Net.dll NPOI.OpenXmlFormats.dll ICSharpCode.SharpZipLib.dll BouncyCastle.Crypto.dll) do if exist "!sHere!%%D" if not exist "%%D" move /y "!sHere!%%D" . >nul
:have_npoi
set "xlsxMissing="
for %%D in (NPOI.dll NPOI.OOXML.dll NPOI.OpenXml4Net.dll NPOI.OpenXmlFormats.dll ICSharpCode.SharpZipLib.dll BouncyCastle.Crypto.dll) do if not exist "%%D" set "xlsxMissing=1"
if defined xlsxMissing (
    echo.
    echo ERROR: the NPOI .xlsx engine DLLs are missing and could not be downloaded.
    echo   getDbDoDeps.ps1 could not fetch them -- see %log% for the reason
    echo   ^(commonly no internet at build time, a proxy, or TLS/SSL blocking^).
    echo.
    echo   To fix by hand, on any PC with internet download these 3 packages,
    echo   rename each .nupkg to .zip, open it, and copy the listed DLLs into
    echo   "%CD%":
    echo     NPOI 2.5.6             lib\net45  -^> NPOI.dll, NPOI.OOXML.dll,
    echo                                         NPOI.OpenXml4Net.dll, NPOI.OpenXmlFormats.dll
    echo       https://www.nuget.org/api/v2/package/NPOI/2.5.6
    echo     SharpZipLib 1.3.3      lib\net45  -^> ICSharpCode.SharpZipLib.dll
    echo       https://www.nuget.org/api/v2/package/SharpZipLib/1.3.3
    echo     Portable.BouncyCastle  lib\net40  -^> BouncyCastle.Crypto.dll
    echo       https://www.nuget.org/api/v2/package/Portable.BouncyCastle/1.8.9
    echo   Then re-run build.cmd.
    echo ERROR: NPOI .xlsx engine DLLs missing; aborted before compile. >> "!log!"
    exit /b 1
)


rem ---- fetch SQLean: the shell (sqlean.exe) and the extension
rem bundle (sqlean.dll) ----
rem These are TWO separate upstream projects, easy to confuse:
rem   sqlean.exe  -- the SQLite command-line shell with the SQLean
rem                  extensions built in, from nalgeon/sqlite. DbDo
rem                  shells out to it for the dot-prompt pass-through
rem                  lane, exposing the full sqlite3/SQLean shell.
rem   sqlean.dll  -- the all-in-one loadable extension bundle, from
rem                  nalgeon/sqlean (inside sqlean-win-x64.zip). DbDo
rem                  auto-loads it at connect time so REGEXP, median,
rem                  percentiles, and the rest are available to DbDo's
rem                  own connection. The init symbol sqlite3_sqlean_init
rem                  is derived from the filename, so it must stay named
rem                  sqlean.dll beside the executable.
rem Both are 64-bit, matching this x64 build. (nalgeon/sqlite is
rem archived but its release assets still download via /releases/latest.)
set "sqleanExe=sqlean.exe"
set "sqleanDll=sqlean.dll"
set "sqleanExeUrl=https://github.com/nalgeon/sqlite/releases/latest/download/sqlean.exe"
set "sqleanZipUrl=https://github.com/nalgeon/sqlean/releases/latest/download/sqlean-win-x64.zip"
if exist "%sqleanExe%" if exist "%sqleanDll%" goto :have_sqlean
echo Fetching %sqleanExe% and %sqleanDll% ...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "if (-not (Test-Path '%sqleanExe%')) { Invoke-WebRequest -Uri '%sqleanExeUrl%' -OutFile '%sqleanExe%' -UseBasicParsing };" ^
  "if (-not (Test-Path '%sqleanDll%')) {" ^
  "  $tmpZip = Join-Path $env:TEMP 'sqlean_ext.zip';" ^
  "  $tmpDir = Join-Path $env:TEMP 'sqlean_ext';" ^
  "  if (Test-Path $tmpZip) { Remove-Item -Force $tmpZip };" ^
  "  if (Test-Path $tmpDir) { Remove-Item -Recurse -Force $tmpDir };" ^
  "  Invoke-WebRequest -Uri '%sqleanZipUrl%' -OutFile $tmpZip -UseBasicParsing;" ^
  "  Expand-Archive -Path $tmpZip -DestinationPath $tmpDir;" ^
  "  $dll = Get-ChildItem -Path $tmpDir -Recurse -Filter 'sqlean.dll' | Select-Object -First 1 -ExpandProperty FullName;" ^
  "  if ($null -eq $dll) { throw 'sqlean.dll not found in bundle' };" ^
  "  Copy-Item -Path $dll -Destination '%sqleanDll%' -Force;" ^
  "  Remove-Item -Force $tmpZip;" ^
  "  Remove-Item -Recurse -Force $tmpDir;" ^
  "}" >> "!log!" 2>&1
if errorlevel 1 (
    echo WARNING: SQLean download failed; see %log%.
    echo The dot-prompt shell pass-through needs sqlean.exe, and REGEXP /
    echo median / percentiles need sqlean.dll, both beside DbDo.exe. Get them at:
    echo   sqlean.exe : https://github.com/nalgeon/sqlite/releases/latest
    echo   sqlean.dll : https://github.com/nalgeon/sqlean/releases/latest  ^(sqlean-win-x64.zip^)
)
:have_sqlean

rem Nothing changed: the program, its self-test and the importers stay as they are.
if defined bNothingChanged (
  >> "!log!" echo Compiles skipped: nothing changed
  goto :skip_2db
)
rem ---- compile DbDo.js -> DbDo.dll (JScript .NET) ----
rem
rem /target:library so the result is a DLL we can load at runtime.
rem /reference: omitted -- jsc.exe auto-resolves mscorlib, System,
rem System.Windows.Forms, etc., from the framework directory.
rem /platform:anycpu so the DLL can be loaded by either x86 or x64
rem hosts (DbDo is x64 but anycpu is the convention for class libs).
rem /out: names the assembly explicitly.
rem
rem The DLL is loaded by DbDo.exe at run time via Assembly.LoadFrom,
rem not at compile time. No /reference: to DbDo.dll is passed to
rem csc.exe below, because a same-name compile-time reference would
rem create an assembly-name collision with DbDo.exe at load time.
echo. >> "!log!"
echo Compiling DbDo.js -> DbDo.dll ... >> "!log!"
echo Compiling DbDo.js -> DbDo.dll ...
rem THE SOURCE IS NAMED BY FULL PATH, because this runs with exec as the
rem working folder. A bare DbDo.js here looks for exec\DbDo.js and fails with
rem "Could not find file", which names the file and not the reason.
if not exist "!sHere!DbDo.js" (
  echo ERROR: DbDo.js is not in !sHere! -- the snippet module cannot be built. >> "!log!"
  echo DbDo.js is missing from the project folder. Unzip the delivery again.
  popd & popd & exit /b 1
)
"!jsc!" /target:library /platform:anycpu /nologo /out:DbDo.dll "!sHere!DbDo.js" >> "!log!" 2>&1
if errorlevel 1 goto :build_failed
echo DbDo.dll built.

rem ---- compile DbDo.cs -> DbDo.exe ----
rem
rem No /reference:DbDo.dll: the C# code calls DbDo.JS.runScript via
rem reflection (Assembly.LoadFrom + GetType + GetMethod), so no
rem compile-time reference is needed. Avoiding /reference: here also
rem prevents an assembly-name collision at load time, since both the
rem EXE and the snippet DLL have the simple name "DbDo".
rem
rem As of v1.0.87, csc.exe is passed explicit /reference: paths for
rem UIAutomationProvider.dll and UIAutomationTypes.dll (located above
rem and stored in !uiaProv! and !uiaTypes!). Other framework
rem references continue to auto-resolve from csc.rsp.
echo. >> "!log!"
echo Compiling DbDo.cs -> DbDo.exe ... >> "!log!"
echo Compiling DbDo.cs -> DbDo.exe ...
rem Delete any stale .exe first so a failed compile leaves no half-
rem written executable that Windows might mistake for a 16-bit binary
rem (the misleading "Unsupported 16-Bit Application" dialog appears
rem when the loader sees an empty or truncated MZ image).
if exist DbDo.exe del /f /q DbDo.exe
rem The icon is looked for where the sources are. After the build moved into
rem exec\ this check still said "if exist DbDo.ico", found nothing there, and
rem 1.0.173 was compiled without its icon.
if exist "!sHere!DbDo.ico" (
    "!csc!" /target:winexe /platform:x64 /optimize+ /nologo /win32icon:"!sHere!DbDo.ico" /win32manifest:"!sHere!DbDo.manifest" /reference:"!uiaProv!" /reference:"!uiaTypes!" /reference:"Newtonsoft.Json.dll" /reference:"Microsoft.VisualBasic.dll" /reference:"Microsoft.JScript.dll" /reference:"NPOI.dll" /reference:"NPOI.OOXML.dll" /reference:"NPOI.OpenXml4Net.dll" /reference:"NPOI.OpenXmlFormats.dll" /reference:"ICSharpCode.SharpZipLib.dll" /reference:"BouncyCastle.Crypto.dll" !homerRefs! /out:DbDo.exe "!sHere!Version.cs" "!sHere!DbDo.cs" "!sHere!DbDoMacros.cs" "!sHere!DbDoLibrary.cs" !homerSources! >> "!log!" 2>&1
) else (
    echo NOTE: DbDo.ico not found; building without embedded icon. >> "!log!"
    "!csc!" /target:winexe /platform:x64 /optimize+ /nologo /win32manifest:"!sHere!DbDo.manifest" /reference:"!uiaProv!" /reference:"!uiaTypes!" /reference:"Newtonsoft.Json.dll" /reference:"Microsoft.VisualBasic.dll" /reference:"Microsoft.JScript.dll" /reference:"NPOI.dll" /reference:"NPOI.OOXML.dll" /reference:"NPOI.OpenXml4Net.dll" /reference:"NPOI.OpenXmlFormats.dll" /reference:"ICSharpCode.SharpZipLib.dll" /reference:"BouncyCastle.Crypto.dll" !homerRefs! /out:DbDo.exe "!sHere!Version.cs" "!sHere!DbDo.cs" "!sHere!DbDoMacros.cs" "!sHere!DbDoLibrary.cs" !homerSources! >> "!log!" 2>&1
)
if errorlevel 1 goto :build_failed
echo DbDo.exe built.

rem ---- the search self-test (10 October 2026) ----
rem Any Field and Keywords both stopped finding "seahawks" in a full RadioTrail, and no build noticed. DbDo.exe
rem --selftest-search opens the catalog read-only through the same code the window uses and runs both searches for
rem each term; any term not found both ways, or records it could not read, stops the build here, before anything
rem is packaged. It runs when the full catalog is present, which only the development tree keeps.
rem ON A COPY, NEVER THE SHIPPED FILE (12 October 2026). Opening the catalog loads SQLean, which adds a table of its
rem own to the file, so every build changed RadioTrail.db; now that the catalog is pushed to GitHub, every changed
rem byte would add another 67 MB to the repository's history. The test reads a copy in the temporary folder, which it
rem deletes afterwards, and the catalog in templates is left exactly as it was.
if exist "!sHere!templates\RadioTrail\RadioTrail.db" (
  echo Searching RadioTrail with Any Field and Keywords ...
  set "sSearchCopy=%TEMP%\DbDo-selftest-RadioTrail.db"
  copy /y "!sHere!templates\RadioTrail\RadioTrail.db" "!sSearchCopy!" >nul
  echo Search self-test: DbDo.exe --selftest-search on a copy of templates\RadioTrail\RadioTrail.db, !sSearchCopy! >> "!log!"
  rem KENYA, NOT BOLIVIA (2 December 2026): the catalog now ships English-language stations only, which left no
  rem Bolivian station, so the test word is a country whose English stations the world sources added.
  "DbDo.exe" --selftest-search "!sHere!logs\DbDo-search-%sStamp%.log" "!sSearchCopy!" stations seahawks seattle kenya "santa cruz" >> "!log!" 2>&1
  set "iSearch=!errorlevel!"
  del /q "!sSearchCopy!" "!sSearchCopy!-journal" "!sSearchCopy!-wal" "!sSearchCopy!-shm" 2>nul
  if exist "!sHere!logs\DbDo-search-%sStamp%.log" type "!sHere!logs\DbDo-search-%sStamp%.log" >> "!log!"
  echo Search self-test: exit code !iSearch!>> "!log!"
  if not "!iSearch!"=="0" (
    echo The search self-test failed: a search for a station in RadioTrail found nothing, a filter lost the order, or the test could not run.
    echo Its report is logs\DbDo-search-%sStamp%.log, and the build log has the details.
    popd & popd & exit /b 1
  )
  echo Searches found every station.
) else (
  echo Search self-test: skipped, no RadioTrail catalog in templates\RadioTrail>> "!log!"
)
rem ---- the library self-test (30 November 2026) ----
rem Get Database's library work, without a person: DbDo.exe --selftest-library reads the library's registry
rem from GitHub through the dialog's own client, says each database's verb, and audits each published database in
rem templates by the strict rules a download passes. A database failing its audit stops the build; no network is a
rem warning in the report. The report is logs\DbDo-library-<time>.log.
if exist "!sHere!scripts\watchTemplates.py" python "!sHere!scripts\watchTemplates.py" after the installer >nul 2>&1
echo Checking the library: its registry, and an audit of each published database ...
"DbDo.exe" --selftest-library "!sHere!logs\DbDo-library-%sStamp%.log" "!sHere!templates" >> "!log!" 2>&1
set "iLibraryTest=!errorlevel!"
rem The self-test prints its report as well as writing it, so the build log has it once (7 December 2026).
echo Library self-test: exit code !iLibraryTest!>> "!log!"
if not "!iLibraryTest!"=="0" (
  echo The library self-test failed: a published database failed its audit, or the test could not run.
  echo Its report is logs\DbDo-library-%sStamp%.log.
  popd & popd & exit /b 1
)
echo The library's databases passed their audit.
rem ---- the posting self-test (1 December 2026) ----
rem JobTrail's Add-Job-from-Posting.js, proved without a person, by Jamal's rule of test-and-learn cycles. DbDo.exe
rem --selftest-posting runs the script on a copy of the JobTrail template with scripts\tests\jobPosting.htm, a made-up
rem job page, named in DBDO_POSTING so it asks nothing and opens no window. The first run must add the job with every
rem field the page carries, the second must update it and keep a status set by hand. A failure stops the build, since
rem a script that fills a job in wrongly is worse than none. The report is logs\DbDo-posting-<time>.log.
rem scripts\tests\jobEmail.txt, a made-up job listing forwarded by email (19 December 2026), must add its job too.
if exist "!sHere!templates\JobTrail\JobTrail.db" if exist "!sHere!scripts\tests\jobPosting.htm" (
  echo Testing Add Job from Posting on a sample page ...
  set "sPostingCopy=%TEMP%\DbDo-selftest-JobTrail.db"
  copy /y "!sHere!templates\JobTrail\JobTrail.db" "!sPostingCopy!" >nul
  echo Posting self-test: DbDo.exe --selftest-posting on a copy of templates\JobTrail\JobTrail.db, !sPostingCopy! >> "!log!"
  "DbDo.exe" --selftest-posting "!sHere!logs\DbDo-posting-%sStamp%.log" "!sPostingCopy!" "!sHere!templates\JobTrail\Add-Job-from-Posting.js" "!sHere!scripts\tests\jobPosting.htm" "!sHere!scripts\tests\jobEmail.txt" >> "!log!" 2>&1
  set "iPosting=!errorlevel!"
  del /q "!sPostingCopy!" "!sPostingCopy!-journal" "!sPostingCopy!-wal" "!sPostingCopy!-shm" 2>nul
  if exist "!sHere!logs\DbDo-posting-%sStamp%.log" type "!sHere!logs\DbDo-posting-%sStamp%.log" >> "!log!"
  echo Posting self-test: exit code !iPosting!>> "!log!"
  if not "!iPosting!"=="0" (
    echo The posting self-test failed: Add Job from Posting did not fill in the sample job as expected, or could not run.
    echo Its report is logs\DbDo-posting-%sStamp%.log.
    popd & popd & exit /b 1
  )
  echo Add Job from Posting filled in the sample job correctly.
) else (
  echo Posting self-test: skipped, no JobTrail template or sample page>> "!log!"
)
rem ---- the records self-test (1 December 2026) ----
rem Contact cards in and out of ContactTrail: DbDo.exe --selftest-records reads scripts\tests\contactCard.vcf through the
rem kit's records engine, renames its columns to the contacts table's fields, merges it into a copy of the template, and
rem writes the table back out as vCards, which must name the same person. A failure stops the build. The report is
rem logs\DbDo-records-<time>.log.
if exist "!sHere!templates\ContactTrail\ContactTrail.db" if exist "!sHere!scripts\tests\contactCard.vcf" (
  echo Testing contact cards in and out of ContactTrail ...
  set "sRecordsCopy=%TEMP%\DbDo-selftest-ContactTrail.db"
  copy /y "!sHere!templates\ContactTrail\ContactTrail.db" "!sRecordsCopy!" >nul
  "DbDo.exe" --selftest-records "!sHere!logs\DbDo-records-%sStamp%.log" "!sRecordsCopy!" "!sHere!scripts\tests\contactCard.vcf" >> "!log!" 2>&1
  set "iRecords=!errorlevel!"
  del /q "!sRecordsCopy!" "!sRecordsCopy!-journal" "!sRecordsCopy!-wal" "!sRecordsCopy!-shm" 2>nul
  if exist "!sHere!logs\DbDo-records-%sStamp%.log" type "!sHere!logs\DbDo-records-%sStamp%.log" >> "!log!"
  echo Records self-test: exit code !iRecords!>> "!log!"
  if not "!iRecords!"=="0" (
    echo The records self-test failed: a contact card did not go in or come out of ContactTrail as expected.
    echo Its report is logs\DbDo-records-%sStamp%.log.
    popd & popd & exit /b 1
  )
  echo Contact cards went in and out of ContactTrail correctly.
)
rem ---- the launch view self-test (13 December 2026) ----
rem DbDo.exe /database, /table, /filter, /order and /goto open DbDo on a chosen view. DbDo.exe --selftest-launch reads
rem sample command lines -- values quoted with spaces, lists with commas and no spaces, a value Windows split at ", ",
rem the :/= forms and any case -- and checks each part. A failure stops the build. The report is
rem logs\DbDo-launch-<time>.log.
echo Testing the launch view's command-line words ...
"DbDo.exe" --selftest-launch "!sHere!logs\DbDo-launch-%sStamp%.log" >> "!log!" 2>&1
set "iLaunch=!errorlevel!"
echo Launch view self-test: exit code !iLaunch!>> "!log!"
if not "!iLaunch!"=="0" (
  echo The launch view self-test failed: a command-line word was not read as DbDo.md says.
  echo Its report is logs\DbDo-launch-%sStamp%.log.
  popd & popd & exit /b 1
)
echo The launch view's command-line words are read correctly.
rem ---- the long-text probe (30 November 2026) ----
rem A table of whole documents loads slowly however few its records: 45 records in 44 MB took 27 seconds. DbDo.exe
rem --probe-long-text times each template table with a text of 32,000 characters or more four ways -- every column, the
rem long columns left out, the long columns read as bytes, and the longest value alone -- so the next change to how
rem DbDo opens such tables rests on measurements. It never stops the build. Its report is logs\DbDo-longText-<time>.log.
rem OVERNIGHT ONLY (21 December 2026, Jamal: "Haven't we learned enough about that already?"). Yes: twenty builds
rem gave the same answer -- leaving the long columns out opens any table in well under two seconds, which is what DbDo
rem does -- and the probe spent about three minutes of every six-minute build relearning it. It now runs only in
rem "build_release overnight", so a change in the driver or the data still shows up within a day.
if "%HomerOvernight%"=="1" (
  echo Timing the tables of large documents, which can take a few minutes ...
  "DbDo.exe" --probe-long-text "!sHere!logs\DbDo-longText-%sStamp%.log" "!sHere!templates" >> "!log!" 2>&1
  echo Long-text probe: exit code !errorlevel!>> "!log!"
  if exist "!sHere!logs\DbDo-longText-%sStamp%.log" (
    type "!sHere!logs\DbDo-longText-%sStamp%.log" >> "!log!"
  ) else (
    echo The long-text probe wrote no report; see the build log.
  )
) else (
  echo Long-text probe: skipped; it runs only overnight.>> "!log!"
)
dir DbDo.exe | findstr DbDo.exe
rem ---- the geo probe (12 December 2026) ----
rem DbDo.exe --probe-geo asks the SQLite ODBC driver, plainly and with SQLean loaded, whether the trigonometry functions
rem and the R*Tree module answer, and times a nearest-places query on AmericanPlaces.db when it is built, so a later
rem version knows what geography it may ask SQLite for. It never stops the build. Its report is logs\DbDo-geo-<time>.log.
"DbDo.exe" --probe-geo "!sHere!logs\DbDo-geo-%sStamp%.log" "!sHere!templates" >> "!log!" 2>&1
echo Geo probe: exit code !errorlevel!>> "!log!"
if exist "!sHere!logs\DbDo-geo-%sStamp%.log" (
  type "!sHere!logs\DbDo-geo-%sStamp%.log" >> "!log!"
  echo The geo probe's answers are in logs\DbDo-geo-%sStamp%.log.
) else (
  echo The geo probe wrote no report; see the build log.
)

rem ---- build the 2db importer in BOTH bitnesses ----
rem 2db.cs is a standalone console converter (a source data file -> a
rem standard DbDo .db shell). It is built x86 AND x64 so DbDo can bridge
rem the 32/64-bit Office ACE boundary out-of-process: DbDo runs whichever
rem build matches the installed Office (and falls back to the other on a
rem provider-unavailable exit code). /target:exe (console) so the importer
rem can prompt and report on stdout/stderr. Microsoft.CSharp (for the
rem dynamic COM calls) auto-resolves from csc.rsp, as it does for DbDo.cs.
if not exist "!sHere!2db.cs" goto :skip_2db
echo. >> "!log!"
echo Compiling 2db.cs -^> 2db32.exe and 2db64.exe ... >> "!log!"
echo Compiling 2db.cs -^> 2db32.exe and 2db64.exe ...
if exist 2db32.exe del /f /q 2db32.exe
if exist 2db64.exe del /f /q 2db64.exe
"!csc!" /target:exe /platform:x86 /optimize+ /nologo /out:2db32.exe "!sHere!2db.cs" >> "!log!" 2>&1
if errorlevel 1 goto :build_failed
"!csc!" /target:exe /platform:x64 /optimize+ /nologo /out:2db64.exe "!sHere!2db.cs" >> "!log!" 2>&1
if errorlevel 1 goto :build_failed
echo 2db32.exe and 2db64.exe built.
dir 2db32.exe | findstr 2db32.exe
dir 2db64.exe | findstr 2db64.exe
goto :have_2db
:skip_2db
rem 2db.cs is optional, forward-looking infrastructure (a planned
rem out-of-process importer that would bridge the 32/64-bit Office ACE
rem boundary). It is not part of the current build: DbDo uses its
rem native readers and does not invoke 2db32/64.exe. When 2db.cs is
rem absent we skip it silently; drop a 2db.cs in this folder to build it.
:have_2db
popd
echo Back to: %CD% >> "!log!"


rem ---- SAMPLES THAT WERE RENAMED OR FOLDED INTO ANOTHER ----
rem
rem A renamed sample leaves its old folder behind, because unarchiving adds and
rem replaces but never deletes. These folders hold a database, its settings and
rem its scripts, so the whole folder goes rather than a list of files. Each was
rem either renamed (media to FilmTrail, reads to BookTrail, sample to
rem SchoolTrail, NFB2026Convention to ConventionTrail) or folded into another
rem (WindowsTutorials and iOSTutorials into HowToTrail).
rem
rem Only here, in the development folder. A copy in the user's own data folder
rem is theirs, and nothing in this build removes it.
for %%f in (cellar contacts howtos iOSTutorials media music NFB2026Convention reads recipes sample WindowsTutorials) do (
  if exist "templates\%%f" (
    rd /s /q "templates\%%f"
    echo Removed the retired sample "templates\%%f" >> "!log!"
  )
)
rem ---- TEMPLATES RETIRED ON THEIR MERITS (12 October 2026) ----
rem
rem The shipped set is held to one standard: real data, a real everyday task, or a
rem recorded tutorial that teaches with it. CellarTrail (a narrow use, eight sample
rem wines), CollectionTrail (one flat table of five items), FilmTrail (twelve films
rem with no source behind them, repeating MusicTrail's pattern with a fraction of
rem its substance) and SchoolTrail (three students, a toy beside chinook and
rem northwind) met none well enough. Each folder MOVES to notes\retired\templates,
rem which git never takes, so the repository drops it and this disk keeps it.
rem ConventionTrail and HowToTrail followed the same evening: the 2026 convention
rem is past, and a convention is now built fresh for each event from the kit's
rem convention-database skill; and how-to material reads better as documents
rem than as a database.
for %%f in (CellarTrail CollectionTrail ConventionTrail FilmTrail HowToTrail SchoolTrail) do (
  if exist "templates\%%f" (
    if not exist "notes\retired\templates" mkdir "notes\retired\templates"
    if exist "notes\retired\templates\%%f" rd /s /q "notes\retired\templates\%%f"
    move "templates\%%f" "notes\retired\templates\%%f" >nul
    echo Retired the template "templates\%%f" into notes\retired\templates >> "!log!"
  )
)
rem The kit's app-build template had been copied in among the databases, and the
rem installer shipped it to every user's templates folder. It belongs to the kit.
if exist "templates\build_APP_.cmd" (
  if not exist "notes\retired\templates" mkdir "notes\retired\templates"
  move /y "templates\build_APP_.cmd" "notes\retired\templates\build_APP_.cmd" >nul
  echo Retired the stray "templates\build_APP_.cmd" into notes\retired\templates >> "!log!"
)
rem A RENAMED SCRIPT LEAVES ITS OLD NAME BEHIND when a zip is unpacked over the
rem folder, and two scripts with similar names that do nearly the same thing
rem is exactly how the wrong one gets run: fetchRadioBrowser became
rem fetchStations on 5 October 2026, and both were run, one after the other.
rem The walks took the eleven-part pattern on 5 October 2026; the nineteen old
rem scripts and their audio are retired, and the build speaks the new set.
for %%f in (help\Tutorial_00_Overview.inix help\Tutorial_01_Installing.inix help\Tutorial_02_Opening.inix help\Tutorial_03_Menus.inix help\Tutorial_04_Adding.inix help\Tutorial_05_Inspecting.inix help\Tutorial_06_Editing.inix help\Tutorial_07_Finding.inix help\Tutorial_08_Ordering.inix help\Tutorial_09_Columns.inix help\Tutorial_10_Related.inix help\Tutorial_11_Marking.inix help\Tutorial_12_LookAndPrime.inix help\Tutorial_13_Output.inix help\Tutorial_14_WorkSearch.inix help\Tutorial_15_RadioTrail_Opening.inix help\Tutorial_16_RadioTrail_Finding.inix help\Tutorial_17_RadioTrail_Playing.inix help\Tutorial_18_RadioTrail_Keeping.inix help\Tutorial_09_Conclusion.inix help\Tutorial_10_More_Information.inix) do (
  if exist "%%f" (
    del /q "%%f"
    echo Removed the retired walk "%%f" >> "!log!"
  )
)
if exist "help\tutorials\Tutorial_*.mp3" (
  del /q "help\tutorials\Tutorial_*.mp3"
  echo Removed the audio of the retired walks >> "!log!"
)
rem THE WALKS WERE REBUILT AROUND THE TEMPLATES ON 13 October 2026: RadioTrail, JobTrail, BookTrail and
rem MusicTrail each have a walk, and the other templates one between them. Six walks were renamed, so their
rem old scripts, their audio and its fingerprint go; the build speaks the new ones.
for %%f in (help\Tutorial_2_Install_and_Launch.inix help\tutorials\Tutorial_2_Install_and_Launch.mp3 help\tutorials\Tutorial_2_Install_and_Launch.sha256 help\Tutorial_3_Open_a_Database_and_Move_Through_Records.inix help\tutorials\Tutorial_3_Open_a_Database_and_Move_Through_Records.mp3 help\tutorials\Tutorial_3_Open_a_Database_and_Move_Through_Records.sha256 help\Tutorial_4_Edit_and_Add_Records.inix help\tutorials\Tutorial_4_Edit_and_Add_Records.mp3 help\tutorials\Tutorial_4_Edit_and_Add_Records.sha256 help\Tutorial_5_Mark_Filter_and_Sort.inix help\tutorials\Tutorial_5_Mark_Filter_and_Sort.mp3 help\tutorials\Tutorial_5_Mark_Filter_and_Sort.sha256 help\Tutorial_6_Follow_Related_Records.inix help\tutorials\Tutorial_6_Follow_Related_Records.mp3 help\tutorials\Tutorial_6_Follow_Related_Records.sha256 help\Tutorial_7_Statistics_and_Reports.inix help\tutorials\Tutorial_7_Statistics_and_Reports.mp3 help\tutorials\Tutorial_7_Statistics_and_Reports.sha256) do (
  if exist "%%f" (
    del /q "%%f"
    echo Removed the retired walk file "%%f" >> "!log!"
  )
)
for %%f in (templates\RadioTrail\fetchRadioBrowser.cmd templates\RadioTrail\fetchRadioBrowser.py) do (
  if exist "%%f" (
    del /q "%%f"
    echo Removed the renamed script "%%f" >> "!log!"
  )
)

rem ---- files that were renamed ----
rem
rem DbDo_hotkeys.inix is on this list because nothing reads it: not DbDo.cs, not
rem KeyMap, not the installer, not the build. It described keys from an earlier
rem age -- "Jump Record=Control+J, or Shift+J", "Window Toggle=Shift+W" -- and
rem the audit rightly refused to release a document naming keys nobody can
rem press. Hotkeys.md, generated from the menus every build, is the document.
rem
rem FILES THAT WERE RENAMED LEAVE THE OLD COPY BEHIND, because unarchiving adds
rem and replaces but never deletes. The last run found 17 tutorials where there
rem are 9: the old names and the new ones, each built into the document twice
rem over. So the build removes what it knows has moved.
echo. >> "!log!"
for %%f in (
  "help\Tutorial_03_Adding.inix" "help\Tutorial_04_Editing.inix" "help\Tutorial_05_Finding.inix"
  "help\Tutorial_06_Sorting.inix" "help\Tutorial_07_Columns.inix" "help\Tutorial_08_Output.inix"
  "help\Tutorial_09_LookAndPrime.inix" "help\Tutorial_12_Inspect.inix" "help\Tutorial_13_WorkSearch.inix"
  "help\Tutorial_14_Menus.inix"
  "help\Tutorial_1_Installing.inix" "help\Tutorial_2_Opening.inix" "help\Tutorial_3_Adding.inix"
  "help\Tutorial_4_Editing.inix" "help\Tutorial_5_Finding.inix" "help\Tutorial_6_Sorting.inix"
  "help\Tutorial_7_Columns.inix" "help\Tutorial_8_Output.inix" "help\Tutorial_9_LookAndPrime.inix"
  "help\Tutorial.inix" "help\Tutorial_2_Adding.inix" "help\Tutorial_3_Editing.inix"
  "help\Tutorial_4_Finding.inix" "help\Tutorial_5_Sorting.inix" "help\Tutorial_6_Columns.inix"
  "help\Tutorial_7_Output.inix" "help\Tutorial_8_LookAndPrime.inix"
  "help\Tutorial_1_Installing.inix.bak"
  "help\Tutorial_Adding.inix" "help\Tutorial_Columns.inix" "help\Tutorial_Editing.inix"
  "help\Tutorial_Finding.inix" "help\Tutorial_Installing.inix" "help\Tutorial_LookAndPrime.inix"
  "help\Tutorial_Output.inix" "help\Tutorial_Sorting.inix"
  "scripts\buildTutorial.cmd" "scripts\buildTutorial.ps1" "cleanDir.cmd"
  "DbDo_hotkeys.inix" "templates\reads\reads.db"
) do (
  if exist %%f (
    del /f /q %%f
    echo Removed the old %%f >> "!log!"
  )
)

rem ---- Hotkeys.md, from the menus themselves ----
rem Every key lives in one addItem call, so the hotkey document is generated
rem rather than kept by hand: a list kept by hand drifts the first time a key
rem changes, and this one would have drifted four times in a week.
echo. >> "!log!"
python "!sHere!scripts\makeHotkeys.py" >> "!log!" 2>&1
if errorlevel 1 echo WARN: makeHotkeys reported a problem; see logs\DbDo-hotkeys-*.log >> "!log!"
rem THE VIEWS IN THE USER GUIDE (8 December 2026, Jamal: "somewhere the available views must be summarized for the user").
rem templateViews --doc lists each public template's views, as its database holds them after the template check, between
rem markers in help\DbDo.md, before the .htm is made from it. Only databases configs\Library.inix names are listed, so no
rem personal database is named in the guide. A problem is logged and the build goes on.
echo Views list: python scripts\templateViews.py --doc>> "!log!"
python "!sHere!scripts\templateViews.py" --doc >> "!log!" 2>&1
if errorlevel 1 echo WARN: templateViews --doc did not write the list of views; see the build log >> "!log!"

rem ---- generate HTML documentation ----
rem Every .md ships with a matching .htm, and pandoc is FETCHED when this machine
rem has none. A Homer build script asks the web for what it needs rather than
rem asking the person.
echo. >> "!log!"
echo Generating HTML documentation ... >> "!log!"
rem THE NEWEST PANDOC, NOT THE FIRST ON THE PATH (14 October 2026, as the kit's app template has done since
rem 1.56.0): the first pandoc on the PATH was Pandoc 2.19 in C:\bin, while Pandoc 3.12.1 sat in Program Files,
rem so the help pages were made by the old one. The kit's newest.ps1 finds the newest, logging every copy with its
rem version, and its folder goes first on the PATH for this build, so every pandoc call below uses it.
set "pandocNewest="
if exist "!homerDev!\scripts\newest.ps1" for /f "usebackq delims=" %%p in (`powershell -NoProfile -ExecutionPolicy Bypass -File "!homerDev!\scripts\newest.ps1" pandoc -Log "!log!"`) do set "pandocNewest=%%p"
if defined pandocNewest for %%d in ("!pandocNewest!") do set "PATH=%%~dpd;!PATH!"
if defined pandocNewest >> "!log!" echo Pandoc: !pandocNewest!, the newest found
where pandoc >nul 2>&1
if errorlevel 1 (
  echo Installing pandoc, which writes the .htm copies of the documents...
  echo Pandoc not found; installing with winget ... >> "!log!"
  winget install --id JohnMacFarlane.Pandoc --silent --accept-source-agreements --accept-package-agreements >> "!log!" 2>&1
)
where pandoc >nul 2>&1
if errorlevel 1 goto :no_pandoc
pandoc --standalone --toc --toc-depth=3 --metadata=title:"DbDo User Guide" -o help\DbDo.htm help\DbDo.md >> "!log!" 2>&1
pandoc --standalone --toc --toc-depth=3 --metadata=title:"DbDo ReadMe" -o ReadMe.htm ReadMe.md >> "!log!" 2>&1
for %%m in (License.md) do (
  if exist "%%m" pandoc --standalone --metadata=title:"%%~nm" -o "%%~nm.htm" "%%m" >> "!log!" 2>&1
)
rem The help folder too: Tutorials.md is written by makeTutorials and the podcast
rem feed links to Tutorials.htm, so the pair has to stay together.
rem DbDo.md is converted once, above, under its own title; this loop once made it a
rem second time as plain "DbDo", over the first.
if exist "help\*.md" for %%m in (help\*.md) do (
  if /i not "%%~nm"=="DbDo" pandoc --standalone --toc --metadata=title:"%%~nm" -o "help\%%~nm.htm" "%%m" >> "!log!" 2>&1
)
echo Documentation converted with pandoc. >> "!log!"
goto :doc_done
:no_pandoc
echo NOTE: pandoc could not be installed, so the .htm files were not rebuilt.
echo Pandoc unavailable; .htm files left as they are. >> "!log!"

:doc_done

rem ---- the spoken tutorials, only when they are not already here ----
rem
rem A release carries help\Tutorials.mkv and help\Tutorials.md. Building them
rem takes minutes and fetches voices the first time, so it happens only when one
rem of them is MISSING -- which is exactly the state a fresh clone is in, and
rem never the state a working folder is in. To rebuild after editing a script,
rem run scripts\buildTutorials yourself.
rem ONLY WHAT IS MISSING IS BUILT. Speaking the tutorials takes minutes, and a
rem file's date is no guide to whether its content changed: unzipping a delivery
rem stamps every script as new. So the build makes the recording only when it is
rem not on disk. To re-record, delete help\Tutorials.mkv and the help\Tutorial*.mp3
rem files you want spoken again; each missing .mp3 is spoken, the rest are reused.
rem WHAT COUNTS AS BUILT: the transcript, and some audio in either form -- the
rem one recording with chapters, or one mp3 per walk in help\tutorials.
rem AN ACCEPTANCE BUILD SPEAKS NOTHING (kit 1.54.2). check runs build.cmd nobump
rem as an acceptance check with HomerAcceptance set; speaking twelve walks there
rem ran out its fifteen-minute clock on 7 October 2026. The audio the ordinary
rem build left is what ships; this build only proves the program compiles.
if defined HomerAcceptance (
  echo Tutorials: acceptance build, speaking left to the ordinary build >> "!log!"
  goto :tutorialsDone
)
rem Spoken and verified already, before the check of what changed (29 November 2026); what follows is for a project whose
rem walks or tools are missing, where that step could not run.
if defined bTutorialsChecked (
  echo Tutorials: spoken and verified earlier in this build >> "!log!"
  goto :tutorialsDone
)
rem THE WALK AND ITS MP3 HAVE DIFFERENT NAMES (12 October 2026, from an audit).
rem Since the pattern of ten, Tutorial_0_Overview.inix is spoken as
rem help\tutorials\0_Overview.mp3, without the Tutorial_ prefix. This step looked
rem for Tutorial_0_Overview.mp3, never found it, and called the tutorial tool on
rem every build, logging "Tutorials.mkv missing" whatever the reason. The prefix is
rem now taken off before looking, and the log says why a rebuild happens.
set "sWhy="
if not exist "help\Tutorials.md" (
  set "sWhy=help\Tutorials.md is missing"
  goto :makeTutorials
)
if exist "help\Tutorials.mkv" goto :haveAudio
if not exist "help\tutorials\*.mp3" (
  set "sWhy=help\tutorials holds no mp3"
  goto :makeTutorials
)
rem EVERY WALK MUST HAVE ITS AUDIO, AND THE AUDIO MUST BE AS NEW AS THE WALK.
rem A walk added or changed since its mp3 was spoken sends the build back to
rem the tutorial tool by itself -- four RadioTrail walks arrived on 5 October
rem 2026, and nobody should have to delete a folder by hand to hear them. The
rem tool speaks only what is missing or stale, so this costs nothing when all
rem is current.
for %%F in (help\Tutorial_*.inix) do (
  set "sWalk=%%~nF"
  set "sWalk=!sWalk:Tutorial_=!"
  if not exist "help\tutorials\!sWalk!.mp3" (
    set "sWhy=help\tutorials\!sWalk!.mp3 is missing"
    goto :makeTutorials
  )
  for /f %%N in ('powershell -NoProfile -Command "if ((Get-Item -LiteralPath '%%F').LastWriteTimeUtc -gt (Get-Item -LiteralPath 'help\tutorials\!sWalk!.mp3').LastWriteTimeUtc) { 1 } else { 0 }"') do if "%%N"=="1" (
    set "sWhy=%%~nxF is newer than its mp3"
    goto :makeTutorials
  )
)
:haveAudio
echo Tutorials already built and current. >> "!log!"
goto :tutorialsDone
:makeTutorials
if exist "help\Tutorial_*.inix" (
  echo Building the spoken tutorials. The first run fetches two voices...
  echo Tutorials: !sWhy!; running buildTutorials -build >> "!log!"
  rem TWO THINGS THIS LINE GETS RIGHT, both learned the hard way.
  rem
  rem An EXPLICIT ARGUMENT: a bare call does not reset %*, so a build run as
  rem "build nobump" hands "nobump" to the tutorial tool as though it were a
  rem script name. -build says what this call is.
  rem
  rem NO REDIRECTION: the tool names each walk as it speaks it, and speaking
  rem takes minutes. Sent to the log, the screen says nothing for twenty minutes
  rem and the build looks hung. Its own log still records the detail.
  call "!sHere!scripts\buildTutorials.cmd" -build
  if errorlevel 1 (
    rem THE BUILD STOPS HERE, because the installer needs what this makes and
    rem its own error names a missing file rather than the reason. The tutorial
    rem tool checks every walk before speaking any of them and says what is
    rem wrong; that is the message worth reading.
    echo ERROR: the tutorials were not built; see logs\DbDo-tutorials-check-*.log >> "!log!"
    echo.
    echo The tutorials were not built, so the installer cannot be made.
    echo The tutorial checker listed what is wrong with the walks:
    echo   logs\DbDo-tutorials-check-*.log
    popd
    exit /b 1
  )
) else (
  rem THE RECORDING IS MISSING AND SO ARE THE SCRIPTS THAT MAKE IT. The installer
  rem requires help\Tutorials.mkv, so this is the end of the build -- and saying so
  rem here, by name, beats the installer's error twenty lines later.
  rem
  rem How it happens: deleting "the tutorials" takes the Tutorial_*.inix scripts
  rem along with the .mkv and the .mp3 files. The scripts are the source; they are
  rem in the delivery zip and in nobody's repository, since they are listed in
  rem LocalFiles.txt.
  echo. >> "!log!"
  echo ERROR: help\Tutorials.mkv is missing, and so are the help\Tutorial_*.inix >> "!log!"
  echo scripts that would rebuild it. Unzip the delivery again to restore them. >> "!log!"
  echo.
  echo The tutorials cannot be built: help\Tutorials.mkv is missing, and so are
  echo the help\Tutorial_*.inix scripts that make it.
  echo.
  echo Unzip DbDo.zip into this folder again to restore the scripts, then build.
  echo To keep a recording you already have, put Tutorials.mkv back in help\.
  popd
  exit /b 1
)
:tutorialsDone

rem ---- the Homer encoding, after every file has been written ----
rem
rem THIS RUNS LATE, AND FROM THE PROJECT FOLDER, ON PURPOSE. It used to run
rem before the compile, guarded by "if exist scripts\fixEncoding.cmd" -- a
rem relative path tested while the working folder was exec, so the guard was
rem false and the tool never ran, silently. And pandoc, makeHotkeys and the
rem kit's refreshed scripts all write files after that point: pandoc with no
rem byte order mark, the kit's scripts with bare line feeds. Fixing encodings
rem before the files exist fixes nothing. So it runs here, at the top of the
rem project, when everything the installer will ship has been written, and it
rem is logged so its absence would be visible.
if exist "!sHere!scripts\fixEncoding.cmd" (
  echo Putting the files into the Homer encoding.
  echo Running fixEncoding >> "!log!"
  call "!sHere!scripts\fixEncoding.cmd" -build >> "!log!" 2>&1
  rem ITS EXIT CODE IS A COUNT, NOT A COMPLAINT: 1 means it found files in the
  rem wrong encoding and put them right, which happens on every build, because
  rem the kit's refreshed scripts arrive with bare line feeds. That is the tool
  rem doing its job, and it is logged as such. Only 2 or more is a failure.
  if errorlevel 2 (
    echo WARN: fixEncoding could not finish; see logs\DbDo-encoding-*.log >> "!log!"
  ) else if errorlevel 1 (
    echo fixEncoding put some files into the Homer encoding; the encoding log names them. >> "!log!"
  ) else (
    echo Every file was already in the Homer encoding. >> "!log!"
  )
) else (
  echo WARN: scripts\fixEncoding.cmd is not here, so the encodings were not checked >> "!log!"
)

rem ---- carried over to the Homer layout (September 2026) ----
rem README.md and README.htm take the standard capitals, ReadMe, through git mv
rem when git tracks the old spelling, since Windows' git treats the two as one
rem file and would otherwise keep the old name forever. The copies of
rem installOllama.cmd and installModels.cmd at the top are older than the ones
rem in scripts, which are what the installer ships; they go once scripts has
rem its own.
powershell -NoProfile -Command ^
  "$lTracked = @(git ls-files 2>$null);" ^
  "foreach ($sPair in @('README.md>ReadMe.md', 'README.htm>ReadMe.htm')) {" ^
  "  $sOld, $sNew = $sPair.Split('>');" ^
  "  if ($lTracked -ccontains $sOld) { git mv -f $sOld $sNew 2>&1 | Out-Null; 'git mv ' + $sOld + ' ' + $sNew + ', exit code ' + $LASTEXITCODE; continue }" ^
  "  $f = Get-ChildItem -LiteralPath '.' -File | Where-Object { $_.Name -ceq $sOld };" ^
  "  if (-not $f) { continue }" ^
  "  Rename-Item -LiteralPath $sOld -NewName ($sNew + '.tmp'); Rename-Item -LiteralPath ($sNew + '.tmp') -NewName $sNew;" ^
  "  'Renamed ' + $sOld + ' to ' + $sNew" ^
  "}" ^
  "'Capitals checked: ReadMe'" >> "!log!" 2>&1
rem THE PROJECT MIRRORS THE INSTALLED TREE. DbDo.inix is installed to configs
rem and defs.db to data, so that is where they live here too -- and where
rem Homer.Paths finds them when exec\DbDo.exe runs from the project, since the
rem project folder is the installed folder of that copy. git mv when git
rem tracks them, so the history follows the file.
powershell -NoProfile -Command ^
  "$lTracked = @(git ls-files 2>$null);" ^
  "foreach ($sPair in @('DbDo.inix>configs', 'defs.db>data')) {" ^
  "  $sOld, $sDir = $sPair.Split('>'); $sNew = $sDir + '/' + $sOld;" ^
  "  if (-not (Test-Path -LiteralPath $sOld) -or (Test-Path -LiteralPath $sNew)) { continue }" ^
  "  New-Item -ItemType Directory -Force -Path $sDir | Out-Null;" ^
  "  if ($lTracked -contains $sOld) { git mv -f $sOld $sNew 2>&1 | Out-Null; 'git mv ' + $sOld + ' ' + $sNew + ', exit code ' + $LASTEXITCODE }" ^
  "  else { Move-Item -LiteralPath $sOld -Destination $sNew; 'Moved ' + $sOld + ' to ' + $sNew }" ^
  "}" >> "!log!" 2>&1
for %%F in (installOllama.cmd installModels.cmd) do (
  if exist "%%F" if exist "scripts\%%F" (
    del /f /q "%%F"
    echo Removed the old top-level %%F; scripts\%%F is the one the installer ships >> "!log!"
  )
)

if defined bNothingChanged (
  >> "!log!" echo Installer: DbDo_setup.exe kept; Inno Setup not run
  goto :installerDone
)
rem ---- pack the JAWS scripts and the NVDA add-on from their sources ----
rem THE INSTALLER SHIPPED AN OLD DbDo_JAWS.zip (found 17 November 2026). DbDo_setup.iss takes
rem DbDo_JAWS.zip and DbDo.nvda-addon from the top of the project, but no step of this build made them:
rem the zip was left from an older build, so changes to scripts\jaws never reached anyone, and the
rem installer, comparing what it ships with what is installed, called the old scripts current. testSay
rem heard it: Alt+Delete still drew "unknown script call to TypeCurrentScriptKey" after DbDo.jss defined
rem that script. Now the kit's packScreenReaderSupport makes both from scripts\jaws and scripts\nvda
rem before every installer, the one way every Homer app packs them.
if not exist "!homerDev!\scripts\packScreenReaderSupport.ps1" (
  echo ERROR: the kit's packScreenReaderSupport.ps1 is missing from !homerDev!\scripts
  >> "!log!" echo ERROR: !homerDev!\scripts\packScreenReaderSupport.ps1 missing; the installer would ship old screen reader scripts
  goto :build_failed
)
>> "!log!" echo Packing the screen reader support: packScreenReaderSupport -Root "%CD%" -App DbDo -OutDir "%CD%"
powershell -NoProfile -ExecutionPolicy Bypass -File "!homerDev!\scripts\packScreenReaderSupport.ps1" -Root "%CD%" -App "DbDo" -OutDir "%CD%" -Kit "!homerDev!" >> "!log!" 2>&1
if errorlevel 1 (
  echo ERROR: the JAWS scripts or the NVDA add-on could not be packed; see !log!
  >> "!log!" echo ERROR: packScreenReaderSupport failed
  goto :build_failed
)
>> "!log!" echo Packed DbDo_JAWS.zip and DbDo.nvda-addon from scripts\jaws and scripts\nvda

rem ---- build the installer ----
rem DbDo_setup.exe is part of the build, not a separate errand: one command
rem produces everything a release needs. Inno Setup is fetched with winget when
rem it is missing, for the same reason pandoc is.
echo. >> "!log!"
set "progFiles86=%ProgramFiles(x86)%"
set "progFiles=%ProgramFiles%"
set "iscc="
if exist "!progFiles86!\Inno Setup 6\ISCC.exe" set "iscc=!progFiles86!\Inno Setup 6\ISCC.exe"
if not defined iscc if exist "!progFiles!\Inno Setup 6\ISCC.exe" set "iscc=!progFiles!\Inno Setup 6\ISCC.exe"
if not defined iscc (
  echo Installing Inno Setup, which builds DbDo_setup.exe...
  echo Inno Setup not found; installing with winget ... >> "!log!"
  winget install --id JRSoftware.InnoSetup --silent --accept-source-agreements --accept-package-agreements >> "!log!" 2>&1
  if exist "!progFiles86!\Inno Setup 6\ISCC.exe" set "iscc=!progFiles86!\Inno Setup 6\ISCC.exe"
  if not defined iscc if exist "!progFiles!\Inno Setup 6\ISCC.exe" set "iscc=!progFiles!\Inno Setup 6\ISCC.exe"
)
if not defined iscc (
  echo ERROR: Inno Setup could not be installed, so DbDo_setup.exe was not built.
  echo ERROR: Inno Setup unavailable. >> "!log!"
  goto :build_failed
)
echo Inno Setup: !iscc! >> "!log!"
echo Compiling DbDo_setup.iss -^> DbDo_setup.exe ...
rem THE INSTALLER IS WRITTEN TO THE TOP OF THE PROJECT (OutputDir=.), where
rem scripts\release looks for it, as in every Homer app; LocalFiles.txt names it,
rem so tidy leaves it where it is and git never takes it. Until 26 September
rem 2026 DbDo wrote it into exec, and the release that day stopped with
rem "DbDo_setup.exe not found". The copy an older build left in exec goes.
if exist exec\DbDo_setup.exe del /f /q exec\DbDo_setup.exe && echo Removed the old exec\DbDo_setup.exe >> "!log!"
if exist DbDo_setup.exe del /f /q DbDo_setup.exe
rem The number this build is using goes to Inno directly: version.txt is written
rem only after the build succeeds, so it still holds the previous number here.
rem The kit's folder goes in as /DHomerDev, so the installer's #include finds
rem HomerComponents.iss on any drive at any depth, not only C:\HomerDev.
"!iscc!" /DBuildVersion=!ver! "/DHomerDev=!homerDev!" "DbDo_setup.iss" >> "!log!" 2>&1
if errorlevel 1 (
  echo ERROR: the installer build failed. See !log!.
  echo ERROR: the installer build failed. >> "!log!"
  goto :build_failed
)
if not exist DbDo_setup.exe (
  echo ERROR: Inno Setup returned 0 but wrote no DbDo_setup.exe.
  echo ERROR: no DbDo_setup.exe after a successful ISCC run. >> "!log!"
  goto :build_failed
)
echo Built DbDo_setup.exe version !ver!
echo Built DbDo_setup.exe version !ver! >> "!log!"

rem The build worked, so the number it used is now the current one.
if defined verPending (
  > version.txt echo !ver!
  echo version.txt is now !ver! >> "!log!"
)
rem Recorded last, once version.txt holds the number this build used, so the next
rem build compares against exactly what this one made.
if exist "!sFingerprint!" (
  python "!sFingerprint!" record "%CD%" "program DbDo" --in !lsProgramInputs! --out exec\DbDo.exe exec\DbDo.dll >> "!log!" 2>&1
  python "!sFingerprint!" record "%CD%" "installer DbDo" --in !lsSetupInputs! --out DbDo_setup.exe >> "!log!" 2>&1
)
:installerDone

echo.
echo Build complete. Artifacts in this directory:
echo   DbDo_setup.exe -- the installer, version !ver!
echo   DbDo.exe       -- the application
echo   DbDo.dll       -- JScript .NET scripting support
echo   nvdaControllerClient.dll -- NVDA controller-client DLL
echo   Newtonsoft.Json.dll -- JSON (Json.NET) support
echo   sqlean.exe -- SQLite/SQLean shell for the dot-prompt pass-through lane
echo   sqlean.dll -- SQLean extension bundle (REGEXP, median, percentiles, ...)
if exist 2db64.exe echo   2db32.exe / 2db64.exe -- standalone importer (32- and 64-bit) for the Import command
echo.
echo To publish: scripts\push "What changed." then scripts\release.
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz'"`) do set "sIso=%%i"
if exist "!sHere!scripts\watchTemplates.py" python "!sHere!scripts\watchTemplates.py" build end >nul 2>&1
>> "!log!" echo !sIso! INFO  build end result=succeeded
popd
endlocal
exit /b 0

:build_failed
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-ddTHH:mm:ss.fffzzz'"`) do set "sIso=%%i"
>> "!log!" echo !sIso! ERROR build end result=failed
echo BUILD FAILED. See %log% for details.
type "!log!" | findstr /C:"error" /C:"Error" /C:"FAILED"
popd
endlocal
exit /b 1

:takeNextVersion
rem ---------------------------------------------------------------------------
rem Take the next version number: increment the last dotted part of !ver!.
rem
rem This makes NO network call.  An earlier version asked GitHub whether the number
rem was already taken -- but gh has no timeout, so a slow or unreachable network hung
rem the build with no message and no way to interrupt it.  A build script must never
rem wait on the network.  scripts\release does the "already released" check instead: that
rem is where a network call belongs, and where a stall is visible and interruptible.
rem
rem This runs as a subroutine rather than inside a parenthesised ( ) block, so each
rem line is parsed on its own -- avoiding the block-parsing traps batch has inside ( ).
rem ---------------------------------------------------------------------------
set "p1=" & set "p2=" & set "p3=" & set "p4="
set "new="
for /f "tokens=1-4 delims=." %%a in ("!ver!") do (
  set "p1=%%a" & set "p2=%%b" & set "p3=%%c" & set "p4=%%d"
)
if defined p4 (
  set /a p4=p4+1
  set "new=!p1!.!p2!.!p3!.!p4!"
) else if defined p3 (
  set /a p3=p3+1
  set "new=!p1!.!p2!.!p3!"
) else if defined p2 (
  set "new=!p1!.!p2!.1"
) else (
  set "new=!p1!.0.1"
)
if not defined new (
  echo ERROR: could not work out the next version from "!ver!".
  echo ERROR: could not work out the next version from "!ver!". >> "!log!"
  goto :eof
)
rem THE NUMBER IS TAKEN ONLY WHEN THE BUILD SUCCEEDS. version.txt used to be
rem written here, before the compiler had even been found, so every failed build
rem burned a release number and left version.txt ahead of the last thing that
rem actually built. The new number is used for this build; it is written to
rem version.txt at the end, after the installer is made.
echo Version: !ver! -^> !new! (not yet written to version.txt)
echo Version: !ver! -^> !new! (pending a successful build) >> "!log!"
set "ver=!new!"
set "verPending=1"
goto :eof

:considerKit
rem One kit candidate (24 October 2026, from the kit's templates): used when it is a kit -- HomerDev.cs at its
rem top, exec\CSharp\Lbc.cs inside -- and newer than the kit chosen so far, so an installed kit in Program Files
rem that lags C:\HomerDev is never the one compiled against.
set "sTry=%~1"
if not defined sTry goto :eof
if "!sTry:~-1!"=="\" set "sTry=!sTry:~0,-1!"
if not exist "!sTry!\HomerDev.cs" goto :eof
if not exist "!sTry!\exec\CSharp\Lbc.cs" goto :eof
set "sTryVersion=0.0.0"
if exist "!sTry!\version.txt" for /f "usebackq delims=" %%v in (`powershell -NoProfile -Command "(Get-Content -Raw -LiteralPath '!sTry!\version.txt').Trim([char]0xFEFF, ' ', [char]13, [char]10)"`) do set "sTryVersion=%%v"
>> "%log%" echo Kit candidate: !sTry! version !sTryVersion!
if not defined homerDev (set "homerDev=!sTry!" & set "sKitVersion=!sTryVersion!" & goto :eof)
powershell -NoProfile -Command "try { if ([version]'!sTryVersion!' -gt [version]'!sKitVersion!') { exit 0 } else { exit 1 } } catch { exit 1 }"
if not errorlevel 1 (set "homerDev=!sTry!" & set "sKitVersion=!sTryVersion!")
goto :eof
