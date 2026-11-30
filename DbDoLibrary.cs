// DbDoLibrary.cs: DbDo's side of the database library (30 November 2026), on the kit's client in exec\CSharp\Library.cs
// (kit 1.337.0). Part of DbDoForm.
//
// ONE DIALOG FOR TEMPLATE DATABASES: GET DATABASE, CONTROL+SHIFT+G. DbDo's public databases are releases in the
// DbDoLibrary repository on GitHub, listed in its library.inix (all 16 published on 30 November 2026). Get Database's
// dialog lists them the way a Homer installer lists its components, each with its verb -- Install, Update, Reinstall,
// or Adopt for a copy DbDo shipped whose version it cannot prove -- with only Update marked, so pressing Enter does the
// usual thing, beside the path or url box Get Database always had. Remove download takes away a copy the library put
// here; Update from template is a button too. For one cycle the library had a dialog of its own on the Help menu;
// Jamal asked for one dialog, so no other key is needed (30 November 2026; and 26 November: similar choices combined).
//
// WHERE LIBRARY DATABASES LIVE. A downloaded database is a template: it goes to %LOCALAPPDATA%\DbDo\templates\<Name>\,
// one of the two folders DbDo already looks in for templates (the other is the one beside the program). When the person
// has no copy of their own yet, one is made in DbDo's data folder, where Open Template Database lists it; a copy they
// already have is never changed -- Update from Template brings the new records into it, by their choice. Which template
// a copy updates from -- the shipped one or the library's -- is the client's resolver: the higher version, the library's
// winning a tie.
//
// THE AUDIT. Get Database checks a shared database before copying it (Jamal, 30 November 2026: "after auditing it for
// conformance with DbDo specs, ensuring it is a valid db file"): this file reads it with DbDo's own driver -- its
// integrity check, its schema, each table's fields, whether each view opens -- and the kit's Library.auditSchema judges
// what was read. Damage, or no table of its own, refuses it before anything is copied; anything else is told as advice.
// The library's own downloads pass the same audit, where a view or virtual table needing an extension also refuses,
// since a published database must open in any SQLite reader.
using Homer;
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Threading;
using System.Windows.Forms;

namespace DbDo
{
    public partial class DbDoForm
    {
        private const string sLibraryRegistryUrl = "https://raw.githubusercontent.com/JamalMazrui/DbDoLibrary/main/library.inix";
        private const string sLibraryReleasePrefix = "https://github.com/JamalMazrui/DbDoLibrary/releases/download/";
        private static Homer.Library libraryClientShared;
        private static bool bLibraryRecovered;
        private static readonly Dictionary<string, string> dDatabaseVersions = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

        // libraryClient: the one client, its delegates set to DbDo's ways; recovery after a crash runs once a session.
        internal static Homer.Library libraryClient()
        {
            if (libraryClientShared == null)
            {
                Homer.Library library = new Homer.Library(Homer.Paths.userTemplates(), "DbDo");
                library.fShippedPath = delegate(string sId)
                {
                    string sPath = Path.Combine(Path.Combine(Homer.Paths.shippedTemplates(), sId), sId + ".db");
                    return File.Exists(sPath) ? sPath : "";
                };
                library.fShippedVersion = delegate(string sId)
                {
                    string sPath = Path.Combine(Path.Combine(Homer.Paths.shippedTemplates(), sId), sId + ".db");
                    return File.Exists(sPath) ? databaseVersion(sPath) : "";
                };
                library.fIsOpen = delegate(string sPath) { return isDatabaseOpen(sPath); };
                library.fCheckDatabase = delegate(string sPath, string sExpectedId) { return auditDatabaseFile(sPath, true); };
                library.fLog = delegate(string sText) { try { DbDoLog.write(sText); } catch { } };
                libraryClientShared = library;
            }
            if (!bLibraryRecovered)
            {
                bLibraryRecovered = true;
                try { libraryClientShared.recover(); } catch (Exception oError) { try { DbDoLog.write("library: recover: " + oError.Message); } catch { } }
            }
            return libraryClientShared;
        }

        // libraryTemplateFor: the template a copy named sName updates from, by the client's resolver, or null when neither
        // the shipped folder nor the library holds one. ScriptHelper.installedTemplateFor asks this.
        internal static string libraryTemplateFor(string sName)
        {
            try
            {
                string sPath = libraryClient().resolvePath(sName);
                return string.IsNullOrEmpty(sPath) ? null : sPath;
            }
            catch (Exception oError)
            {
                try { DbDoLog.write("library: resolving " + sName + ": " + oError.Message); } catch { }
                return null;
            }
        }

        // isDatabaseOpen: whether any DbDo window has the file open.
        private static bool isDatabaseOpen(string sPath)
        {
            try
            {
                string sFull = Path.GetFullPath(sPath);
                foreach (Form form in Application.OpenForms)
                {
                    DbDoForm dbDoForm = form as DbDoForm;
                    if (dbDoForm == null || dbDoForm.db == null || !dbDoForm.db.isOpen() || string.IsNullOrEmpty(dbDoForm.db.filePath)) continue;
                    if (string.Equals(Path.GetFullPath(dbDoForm.db.filePath), sFull, StringComparison.OrdinalIgnoreCase)) return true;
                }
            }
            catch { }
            return false;
        }

        // openSideConnection: a connection of its own to a database file, apart from any window's, with no extension
        // loaded, so what it reads is what any SQLite reader would.
        // NO POOLING (30 November 2026). Jamal's first library install failed: the audit closed its connection, but OLE
        // DB's resource pooling kept the ODBC connection -- and the database file -- open for reuse, so the library could
        // not hash or swap the file just audited. OLE DB Services=-2 is every service but pooling, so Close truly closes.
        private static dynamic openSideConnection(string sPath)
        {
            dynamic oConn = Activator.CreateInstance(Type.GetTypeFromProgID("ADODB.Connection"));
            oConn.Open(string.Format("Provider=MSDASQL;OLE DB Services=-2;DRIVER=SQLite3 ODBC Driver;Database={0};", sPath));
            return oConn;
        }

        // runLongTextProbe (30 November 2026): WHY A TABLE OF DOCUMENTS LOADS SLOWLY, measured in every build. Jamal's
        // personal civics database, 45 records in 44 MB, took 27 seconds to load, while RadioTrail's 52,000 records in
        // 69 MB take 2. The suspicion: the SQLite ODBC driver hands a long text to ADO in pieces and converts the whole
        // text to wide characters again for every piece, so the cost grows with the square of a value's length. For each
        // table in templates whose longest text is 32,000 characters or more, this times four ways of reading it: every
        // column as DbDo opens a table today; the long columns left out; the long columns read as bytes (CAST AS BLOB),
        // which the driver copies without converting; and the longest single value fetched alone. The next cycle's
        // report decides how DbDo opens such tables. It never fails the build; a database it cannot read is a warning.
        //   DbDo --probe-long-text <report> <templates folder>
        internal static int runLongTextProbe(string sReport, string sTemplates)
        {
            List<string> lsOut = new List<string>();
            const int iLongChars = 32000;
            try
            {
                foreach (string sFolder in Directory.GetDirectories(sTemplates))
                {
                    string sName = Path.GetFileName(sFolder);
                    string sDb = Path.Combine(sFolder, sName + ".db");
                    if (!File.Exists(sDb)) continue;
                    dynamic oConn = null;
                    try
                    {
                        oConn = openSideConnection(sDb);
                        List<string> lsTables = new List<string>();
                        dynamic oRs = oConn.Execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' AND sql NOT LIKE 'CREATE VIRTUAL%' ORDER BY name");
                        while (!(bool)oRs.EOF) { lsTables.Add(Convert.ToString(oRs.Fields[0].Value)); oRs.MoveNext(); }
                        closeQuietly(oRs);
                        foreach (string sTable in lsTables)
                        {
                            if (sTable.Contains("_fts_") || sTable.EndsWith("_data") || sTable.EndsWith("_idx") || sTable.EndsWith("_docsize") || sTable.EndsWith("_config") || sTable.EndsWith("_content")) continue;
                            string sQuoted = "\"" + sTable.Replace("\"", "\"\"") + "\"";
                            List<string> lsCols = new List<string>(), lsTypes = new List<string>();
                            oRs = oConn.Execute("SELECT name, type FROM pragma_table_info('" + sTable.Replace("'", "''") + "')");
                            while (!(bool)oRs.EOF) { lsCols.Add(Convert.ToString(oRs.Fields[0].Value)); lsTypes.Add(Convert.ToString(oRs.Fields[1].Value) ?? ""); oRs.MoveNext(); }
                            closeQuietly(oRs);
                            if (lsCols.Count == 0) continue;
                            List<string> lsMeasures = new List<string>();
                            foreach (string sCol in lsCols) lsMeasures.Add("coalesce(max(length(\"" + sCol.Replace("\"", "\"\"") + "\")), 0)");
                            oRs = oConn.Execute("SELECT count(*), " + string.Join(", ", lsMeasures.ToArray()) + " FROM " + sQuoted);
                            long iRows = Convert.ToInt64(oRs.Fields[0].Value);
                            List<string> lsLong = new List<string>();
                            long iLongest = 0;
                            string sLongest = "";
                            for (int i = 0; i < lsCols.Count; i++)
                            {
                                long iMax = Convert.ToInt64(oRs.Fields[i + 1].Value);
                                bool bText = lsTypes[i].ToUpperInvariant().Contains("TEXT") || lsTypes[i].Length == 0;
                                if (bText && iMax >= iLongChars) lsLong.Add(lsCols[i]);
                                if (bText && iMax > iLongest) { iLongest = iMax; sLongest = lsCols[i]; }
                            }
                            closeQuietly(oRs);
                            if (lsLong.Count == 0) continue;
                            List<string> lsShort = new List<string>(), lsAsBytes = new List<string>();
                            foreach (string sCol in lsCols)
                            {
                                string sQ = "\"" + sCol.Replace("\"", "\"\"") + "\"";
                                if (lsLong.Contains(sCol)) lsAsBytes.Add("CAST(" + sQ + " AS BLOB) AS " + sQ);
                                else { lsShort.Add(sQ); lsAsBytes.Add(sQ); }
                            }
                            string sAll = timeClientOpen(oConn, "SELECT * FROM " + sQuoted);
                            string sWithout = lsShort.Count == 0 ? "no short columns" : timeClientOpen(oConn, "SELECT " + string.Join(", ", lsShort.ToArray()) + " FROM " + sQuoted);
                            string sBytes = timeClientOpen(oConn, "SELECT " + string.Join(", ", lsAsBytes.ToArray()) + " FROM " + sQuoted);
                            string sQL = "\"" + sLongest.Replace("\"", "\"\"") + "\"";
                            string sOne = timeClientOpen(oConn, "SELECT " + sQL + " FROM " + sQuoted + " ORDER BY length(" + sQL + ") DESC LIMIT 1");
                            lsOut.Add(string.Format(CultureInfo.InvariantCulture,
                                "PROBE {0}.{1}: {2} records; long columns {3}; longest {4} characters in {5}; every column {6}; long columns left out {7}; long columns as bytes {8}; the longest value alone {9}",
                                sName, sTable, iRows, string.Join(", ", lsLong.ToArray()), iLongest, sLongest, sAll, sWithout, sBytes, sOne));
                        }
                    }
                    catch (Exception oError) { lsOut.Add("WARN " + sName + " could not be probed: " + oError.Message); }
                    finally { closeQuietly(oConn); }
                }
                if (lsOut.Count == 0) lsOut.Add("INFO no template table holds a text of " + iLongChars + " characters or more");
            }
            catch (Exception oError) { lsOut.Add("WARN the probe could not run: " + oError.Message); }
            try { File.WriteAllLines(sReport, lsOut.ToArray()); } catch { }
            foreach (string s in lsOut) Console.WriteLine(s);
            return 0;
        }

        // timeClientOpen: opens a query as DbDo opens a table -- client cursor, static, read-only -- and touches every
        // value of every record, as the grid's cache does; answers the milliseconds, or the error.
        private static string timeClientOpen(dynamic oConn, string sSql)
        {
            const int adUseClient = 3, adOpenStatic = 3, adLockReadOnly = 1, adCmdText = 1;
            dynamic oRs = null;
            System.Diagnostics.Stopwatch sw = System.Diagnostics.Stopwatch.StartNew();
            try
            {
                oRs = Activator.CreateInstance(Type.GetTypeFromProgID("ADODB.Recordset"));
                oRs.CursorLocation = adUseClient;
                oRs.Open(sSql, oConn, adOpenStatic, adLockReadOnly, adCmdText);
                long iOpen = sw.ElapsedMilliseconds;
                int iFields = (int)oRs.Fields.Count;
                long iChars = 0;
                while (!(bool)oRs.EOF)
                {
                    for (int i = 0; i < iFields; i++)
                    {
                        object oValue = oRs.Fields[i].Value;
                        if (oValue is string) iChars += ((string)oValue).Length;
                        else if (oValue is byte[]) iChars += ((byte[])oValue).Length;
                    }
                    oRs.MoveNext();
                }
                return string.Format(CultureInfo.InvariantCulture, "{0} ms to open, {1} ms in all, {2} characters or bytes read", iOpen, sw.ElapsedMilliseconds, iChars);
            }
            catch (Exception oError) { return "failed after " + sw.ElapsedMilliseconds + " ms: " + oError.Message; }
            finally { closeQuietly(oRs); }
        }

        // closeQuietly: Close, then let go of the COM object at once rather than when .NET next collects it.
        private static void closeQuietly(dynamic oComObject)
        {
            if (oComObject == null) return;
            try { oComObject.Close(); } catch { }
            try { System.Runtime.InteropServices.Marshal.FinalReleaseComObject((object)oComObject); } catch { }
        }

        // databaseVersion: the version fact in a database's defs table, or "" -- read once per file and time.
        internal static string databaseVersion(string sPath)
        {
            string sKey = sPath + "|" + File.GetLastWriteTimeUtc(sPath).Ticks;
            string sKnown;
            lock (dDatabaseVersions) { if (dDatabaseVersions.TryGetValue(sKey, out sKnown)) return sKnown; }
            string sVersion = "";
            dynamic oConn = null, oRs = null;
            try
            {
                oConn = openSideConnection(sPath);
                oRs = oConn.Execute("SELECT val FROM defs WHERE coalesce(tbl, '') IN ('', '*') AND fld = 'version' AND coalesce(val, '') <> '' LIMIT 1");
                if (!(bool)oRs.EOF)
                {
                    object oValue = oRs.Fields[0].Value;
                    sVersion = oValue == null || oValue is DBNull ? "" : Convert.ToString(oValue, CultureInfo.InvariantCulture);
                }
            }
            catch (Exception oError) { try { DbDoLog.write("library: no version read from " + sPath + ": " + oError.Message); } catch { } }
            finally { closeQuietly(oRs); closeQuietly(oConn); }
            lock (dDatabaseVersions) { dDatabaseVersions[sKey] = sVersion; }
            return sVersion;
        }

        // auditDatabaseFile: what DbDo's driver reads of a database, judged by the kit's Library.auditSchema. bStrict is
        // the library's rule: a view or virtual table that only an extension makes work refuses it. Without bStrict, as
        // for Get Database, those become advice, since the database may still work in DbDo.
        internal static LibraryAudit auditDatabaseFile(string sPath, bool bStrict)
        {
            string sQuickCheck = "ok";
            List<string> lsCheckNotes = new List<string>();
            List<string[]> lsMaster = new List<string[]>();
            Dictionary<string, List<string>> dColumns = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
            Dictionary<string, string> dViewErrors = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            dynamic oConn = null;
            try
            {
                oConn = openSideConnection(sPath);
                dynamic oRs = null;
                try
                {
                    oRs = oConn.Execute("PRAGMA quick_check");
                    List<string> lsLines = new List<string>();
                    while (!(bool)oRs.EOF && lsLines.Count < 5) { lsLines.Add(Convert.ToString(oRs.Fields[0].Value, CultureInfo.InvariantCulture)); oRs.MoveNext(); }
                    sQuickCheck = string.Join("; ", lsLines.ToArray());
                }
                catch (Exception oError)
                {
                    // A virtual table whose module is missing can stop the check itself; that is reported by the schema
                    // rules, so the check is noted rather than counted as damage.
                    lsCheckNotes.Add("its integrity could not be fully checked: " + oError.Message);
                }
                finally { closeQuietly(oRs); }
                oRs = oConn.Execute("SELECT type, name, coalesce(sql, '') FROM sqlite_master WHERE type IN ('table', 'view')");
                while (!(bool)oRs.EOF)
                {
                    lsMaster.Add(new string[] { Convert.ToString(oRs.Fields[0].Value), Convert.ToString(oRs.Fields[1].Value), Convert.ToString(oRs.Fields[2].Value) });
                    oRs.MoveNext();
                }
                closeQuietly(oRs);
                foreach (string[] aRow in lsMaster)
                {
                    if (aRow[1].StartsWith("sqlite_", StringComparison.OrdinalIgnoreCase)) continue;
                    dynamic oProbe = null;
                    try
                    {
                        oProbe = oConn.Execute("SELECT * FROM \"" + aRow[1].Replace("\"", "\"\"") + "\" LIMIT 0");
                        List<string> lsFields = new List<string>();
                        int iCount = (int)oProbe.Fields.Count;
                        for (int i = 0; i < iCount; i++) lsFields.Add((string)oProbe.Fields[i].Name);
                        if (aRow[0] == "table") dColumns[aRow[1]] = lsFields;
                    }
                    catch (Exception oError)
                    {
                        if (aRow[0] == "view") dViewErrors[aRow[1]] = oError.Message;
                    }
                    finally { closeQuietly(oProbe); }
                }
            }
            catch (Exception oError)
            {
                LibraryAudit failed = new LibraryAudit();
                failed.lsProblems.Add("DbDo could not read it as an SQLite database: " + oError.Message);
                return failed;
            }
            finally { closeQuietly(oConn); }
            LibraryAudit audit = Homer.Library.auditSchema(sQuickCheck, lsMaster, dColumns, dViewErrors);
            audit.lsAdvice.InsertRange(0, lsCheckNotes);
            if (!bStrict)
            {
                List<string> lsKept = new List<string>();
                foreach (string sProblem in audit.lsProblems)
                {
                    if (sProblem.StartsWith("it is damaged") || sProblem.StartsWith("it holds no table")) lsKept.Add(sProblem);
                    else audit.lsAdvice.Insert(0, sProblem + "; DbDo may still open it, but other programs may not");
                }
                audit.lsProblems = lsKept;
            }
            try { DbDoLog.write("Audit of " + sPath + ": problems " + (audit.lsProblems.Count == 0 ? "none" : string.Join("; ", audit.lsProblems.ToArray()))
                + "; advice " + (audit.lsAdvice.Count == 0 ? "none" : string.Join("; ", audit.lsAdvice.ToArray()))); } catch { }
            return audit;
        }

        // libraryVerbWords: what the list says for each verb.
        private static string libraryVerbWords(string sVerb)
        {
            switch (sVerb)
            {
                case "Newer": return "newer here than the library's";
                case "Withdrawn": return "withdrawn";
                case "Needs": return "needs a newer DbDo";
                default: return sVerb;
            }
        }

        // libraryLabel: one line per database -- its name, what OK would do, the download's size, then the one sentence
        // that says what it is (30 November 2026, Jamal: "a phrase or single sentence description to help a user decide
        // whether to install it based on more than the name"). The name is the database's own, as Open Template Database
        // lists it, not a longer title, so the two lists never seem to hold two databases where there is one. The
        // deciding words come first, so arrowing through the list and stopping early still tells enough.
        // librarySize: a download's size in words a listener can use. A small zip said as "0.0 MB" sounded empty (BlindSkills'
        // zip is 36 KB), so under a megabyte the size is said in kilobytes, never less than 1.
        private static string librarySize(long iBytes)
        {
            if (iBytes >= 1000000) return string.Format(CultureInfo.InvariantCulture, "{0:0.0} MB", iBytes / 1e6);
            return string.Format(CultureInfo.InvariantCulture, "{0:0} KB", Math.Max(1.0, Math.Round(iBytes / 1e3)));
        }

        private static string libraryLabel(LibraryEntry entry, string sVerb)
        {
            string sSummary = (entry.sSummary ?? "").Trim();
            return entry.sId + ", " + libraryVerbWords(sVerb)
                + (sVerb == "Install" || sVerb == "Update" || sVerb == "Reinstall" || sVerb == "Adopt"
                    ? ", " + librarySize(entry.iSize) : "")
                + (sSummary.Length > 0 ? ": " + sSummary : "");
        }

        // fileGetDatabaseClicked: File > Get Database, Control+Shift+G -- the one dialog that manages template databases
        // (Jamal, 30 November 2026: "a single dialog for managing template databases, so another hotkey is not needed
        // besides Control+Shift+G"). From top to bottom, in focus order:
        //   Source path or url, and Browse local file: a database someone shared, as Get Database always took.
        //   Library databases: DbDo's public databases from GitHub, each with what OK would do -- Install, Update,
        //     Reinstall or Adopt -- with only updates marked, so Enter does the usual thing.
        //   Remove download, and Update from template.
        // OK gets what was typed and installs what was marked; either may be empty. If the library's list cannot be read,
        // the last list read is shown and nothing downloads from it; if there is none, the dialog still takes a path.
        private void fileGetDatabaseClicked(object sender, EventArgs evArgs)
        {
            const string sTitle = "Get Database";
            string sStart = "";
            try
            {
                string sClip = Clipboard.ContainsText() ? Clipboard.GetText().Trim() : "";
                if (sClip.IndexOf('\n') < 0 && (System.Text.RegularExpressions.Regex.IsMatch(sClip, @"^https?://\S+\.(db|zip)(\?\S*)?$", System.Text.RegularExpressions.RegexOptions.IgnoreCase)
                    || (System.Text.RegularExpressions.Regex.IsMatch(sClip, @"\.(db|zip)$", System.Text.RegularExpressions.RegexOptions.IgnoreCase) && File.Exists(sClip)))) sStart = sClip;
            }
            catch { }
            Homer.Library library = libraryClient();
            string sProblem = "";
            LibraryRegistry registry = null;
            Say.say("Reading the library");
            Cursor = Cursors.WaitCursor;
            try { registry = library.readRegistry(new LibraryWebTransport(), sLibraryRegistryUrl, sLibraryReleasePrefix, out sProblem); }
            catch (Exception oError) { sProblem = oError.Message; }
            finally { Cursor = Cursors.Default; }
            List<LibraryEntry> lEntries = registry != null ? registry.lEntries : new List<LibraryEntry>();
            List<string> lsLabels = new List<string>();
            List<int> lsChecked = new List<int>();
            for (int i = 0; i < lEntries.Count; i++)
            {
                string sVerb = library.verbFor(lEntries[i]);
                lsLabels.Add(libraryLabel(lEntries[i], sVerb));
                if (registry.bFresh && sVerb == "Update") lsChecked.Add(i);
            }
            string sSource = "", sAfter = "";
            bool bOk;
            List<int> lsChosen = new List<int>();
            using (LbcDialog dlg = new LbcDialog(sTitle, this))
            {
                string sAbout = "Type or paste the path or web address of a database someone shared";
                if (registry == null) sAbout += ". The library's list could not be read (" + sProblem + "), so its databases are not shown.";
                else if (!registry.bFresh) sAbout += ", or look over the library's databases. The library's list could not be read just now, so this is the list from " + registry.sReadAt + ", and nothing can be downloaded from it.";
                else sAbout += ", or mark the library's databases to install, update or reinstall. Only updates are marked to begin with.";
                dlg.addLabel(sAbout);
                dlg.addBand();
                TextBox txtSource = dlg.addInputBox("&Source path or url:", sStart, "A database to copy into DbDo's own folder: a .db file, or a .zip holding one, on this computer or at a web address.");
                Button btnBrowse = dlg.addButton("&Browse local file", "Pick the .db or .zip file on this computer.");
                dlg.endBand();
                CheckedListBox clbDatabases = null;
                if (lEntries.Count > 0)
                    clbDatabases = dlg.addCheckListBox("&Library databases:", lsLabels, lsChecked,
                        "Each of DbDo's public databases with what OK would do: Install, Update, Reinstall, or Adopt a copy DbDo shipped. Space marks or unmarks one.");
                dlg.addBand();
                Button btnRemove = clbDatabases == null ? null : dlg.addButton("&Remove download", "Take away the copy of the focused library database that the library put here; your own copy of it is kept.");
                Button btnUpdate = dlg.addButton("&Update from template", "Bring your copy of a template up to date from the newest template, as Update from Template does.");
                dlg.endBand();
                btnBrowse.Click += delegate(object o, EventArgs e)
                {
                    using (OpenFileDialog dlgFile = new OpenFileDialog())
                    {
                        dlgFile.Title = sTitle;
                        prepareFileDialog(dlgFile);
                        dlgFile.Filter = "DbDo database or zip (*.db;*.zip)|*.db;*.zip|All Files (*.*)|*.*";
                        dlgFile.InitialDirectory = IniFolders.bestDirectory(IniFolders.openFolder, null);
                        if (dlgFile.ShowDialog(dlg.form) == DialogResult.OK) { txtSource.Text = dlgFile.FileName; txtSource.Focus(); txtSource.SelectAll(); }
                    }
                };
                if (btnRemove != null) btnRemove.Click += delegate(object o, EventArgs e)
                {
                    int iAt = clbDatabases.SelectedIndex;
                    if (iAt < 0) { Say.sayForced("No library database is focused."); return; }
                    LibraryResult result = library.remove(lEntries[iAt].sId);
                    if (result.bDone)
                    {
                        clbDatabases.Items[iAt] = libraryLabel(lEntries[iAt], library.verbFor(lEntries[iAt]));
                        Say.sayForced(lEntries[iAt].sId + " removed; " + (result.lsLog.Count > 0 ? result.lsLog[0] : ""));
                    }
                    else Say.sayForced(lEntries[iAt].sId + ": " + result.sProblem);
                    clbDatabases.Focus();
                };
                btnUpdate.Click += delegate(object o, EventArgs e) { sAfter = "update"; dlg.form.DialogResult = DialogResult.Cancel; dlg.form.Close(); };
                bOk = dlg.runOkCancel();
                if (bOk)
                {
                    sSource = txtSource.Text.Trim().Trim('"');
                    if (clbDatabases != null) foreach (int i in clbDatabases.CheckedIndices) lsChosen.Add(i);
                }
            }
            if (sAfter == "update") { helpUpdateFromTemplateClicked(sender, evArgs); return; }
            if (!bOk) return;
            DbDoLog.write(sTitle + ": source \"" + sSource + "\"; library databases marked: " + lsChosen.Count);
            if (sSource.Length > 0) getDatabaseFromSource(sSource);
            if (lsChosen.Count == 0) return;
            if (registry == null || !registry.bFresh) { ErrorDialog.show(this, sTitle, "No library database was downloaded, since the library's list could not be read just now."); return; }
            installLibraryDatabases(sTitle, library, registry, lEntries, lsChosen);
        }

        // installLibraryDatabases: each marked library database by its verb, with progress, then one results message.
        // bShowResults: Get Database shows what was done; Open Template Database, which opens the database at once, shows only a
        // failure. Answers how many were done.
        private int installLibraryDatabases(string sTitle, Homer.Library library, LibraryRegistry registry, List<LibraryEntry> lEntries, List<int> lsChosen, bool bShowResults = true)
        {
            List<string> lsReport = new List<string>();
            int iDone = 0;
            foreach (int i in lsChosen)
            {
                LibraryEntry entry = lEntries[i];
                string sVerb = library.verbFor(entry);
                DateTime dtLastSaid = DateTime.Now;
                DateTime dtStart = DateTime.Now;
                Say.say(sVerb + " " + entry.sId);
                LibraryResult result;
                Cursor = Cursors.WaitCursor;
                try
                {
                    result = library.install(registry, entry, new LibraryWebTransport(), delegate(long iGot, long iTotal)
                    {
                        // Progress every ten seconds or so, as percent and time left, without stealing focus.
                        if ((DateTime.Now - dtLastSaid).TotalSeconds >= 10 && iTotal > 0 && iGot > 0)
                        {
                            dtLastSaid = DateTime.Now;
                            double nShare = (double)iGot / iTotal;
                            double nLeft = (DateTime.Now - dtStart).TotalSeconds * (1 - nShare) / nShare;
                            Say.say(entry.sId + ", " + (int)(nShare * 100) + "%" + (nLeft >= 60 ? ", " + (int)Math.Round(nLeft / 60) + " min left" : ""));
                        }
                        Application.DoEvents();
                    }, CancellationToken.None);
                }
                finally { Cursor = Cursors.Default; }
                if (!result.bDone) { lsReport.Add(entry.sId + ": " + result.sOutcome + ", " + result.sProblem); continue; }
                iDone++;
                // A COPY OF ITS OWN for a person who has none, where Open Template Database lists it; one they have is theirs.
                string sCopy = Path.Combine(Path.Combine(ScriptHelper.getTemplateDir(), entry.sId), entry.sId + ".db");
                string sNote;
                if (!File.Exists(sCopy))
                {
                    try
                    {
                        Directory.CreateDirectory(Path.GetDirectoryName(sCopy));
                        File.Copy(library.databasePath(entry.sId), sCopy, false);
                        File.SetAttributes(sCopy, FileAttributes.Normal);
                        sNote = "Open Template Database lists it";
                    }
                    catch (Exception oError) { sNote = "but a copy of your own could not be made: " + oError.Message; }
                }
                else sNote = "your own copy is unchanged; Update from Template brings the new records into it";
                lsReport.Add(entry.sId + " " + result.sOutcome + ", version " + result.sVersion + "; " + sNote + "."
                    + (result.lsAdvice.Count > 0 ? " Advice: " + string.Join("; ", result.lsAdvice.ToArray()) + "." : ""));
            }
            DbDoLog.write(sTitle + ": " + string.Join(" | ", lsReport.ToArray()));
            if (bShowResults || iDone < lsChosen.Count)
                LbcMessage.show(this, (iDone == lsChosen.Count ? "Done. " : iDone + " of " + lsChosen.Count + " done. ") + string.Join("\n\n", lsReport.ToArray()),
                    sTitle, MessageBoxButtons.OK, iDone == lsChosen.Count ? MessageBoxIcon.Information : MessageBoxIcon.Warning);
            return iDone;
        }
    }
}
