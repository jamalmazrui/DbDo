// Add-Job-from-Posting.js -- adds a job to this database from its posting on the web, or from an email about it, so you
// need not type it in.
//
// Run it with Invoke Script, Alt+V, with JobTrail open. It reads the posting from one of three places, first found first:
//   1. a web address you copied, such as an employer's job page;
//   2. the path of a page or email you saved, copied as text;
//   3. otherwise, a file you choose in an Open dialog: a page you saved in your browser with Control+S, as HTML or as a
//      single file (.mht or .mhtml), or a job email you saved from Outlook as a web page or as text (.htm or .txt).
//
// FROM AN EMAIL (19 December 2026, Jamal: three leads came as emails -- an Indeed match, a LinkedIn notice and a listing
// forwarded from a mailing list -- and none could be added). A page with no JobPosting data is read as an email by the
// kit's JobPostingReader.fromEmail: the title and employer from its subject, its labeled facts (job number, REQ#, date
// posted, place, pay), the job's own address behind its View job or Original Source link, and its description. An email
// that is about no one job, such as LinkedIn's "hired near you", adds nothing and says so. With no address, the source
// is "board" when the email came from a job board and "network" otherwise, such as a friend forwarding a listing.
// Most job pages carry their facts for search engines in a standard form, schema.org's JobPosting, and that is what is
// read: the employer, the title, the place, the pay, the closing date, the reference and the description. The job is
// added as a lead, and Edit Record opens on it so you can check it by ear and add what a page cannot know, such as how
// you would get there. If the job is here already -- the same employer and title -- its posting fields are brought up to
// date instead, and its status, notes and everything else you typed are left as they were.
//
// LinkedIn and Indeed usually refuse a program that asks for a page, so for them save the page in your browser and
// choose the saved file. A page with no JobPosting data adds nothing and says so.
//
// WHERE EACH FIELD COMES FROM (1 December 2026, cycle 2 of the posting reader; Jamal approved the plan on 30 November):
//   employer, title, pay, reference   the posting's own, through the kit's JobPostingReader
//   location        its places as "Tacoma, WA, US"; "remote" for a remote job, or "Remote, or" before the places
//   closing_date    validThrough, the date part
//   url             the posting's own address, else the address it was read from
//   source          "board" for a job board such as LinkedIn or Indeed, else "employer site"
//   ats             the hiring system the address belongs to, such as Greenhouse, Lever or Workday, when it is one
//   tags            "remote" for a remote job
//   posting         "Posted <date>. <kind of employment>." and then the description, as Markdown
// The mapping is written here, in one place, rather than in JobTrail.inix: this script is its only reader, and a
// second copy of the rule in another file would drift. Pages without JobPosting data -- text you copied -- wait for
// cycle 3, which reads them with a local AI model.
//
// DBDO_POSTING, an environment variable, names the page or address instead and opens no window. The build sets it to
// prove this script on a sample page in every build (DbDo --selftest-posting).
//
// Camel Type JScript .NET, run by DbDo with db (the open database) and frm (its window) in scope; frm is null in the
// build's test.

const sBoards = "linkedin.com indeed.com glassdoor.com ziprecruiter.com monster.com dice.com simplyhired.com careerbuilder.com usajobs.gov idealist.org handshake.com wellfound.com";
const sSystems = "ashbyhq.com=Ashby brassring.com=BrassRing greenhouse.io=Greenhouse icims.com=iCIMS lever.co=Lever taleo.net=Taleo usajobs.gov=USAJOBS myworkdayjobs.com=Workday workday.com=Workday";
var bTest, dFields, iRows, oAssembly, sHtml, sId, sResult, sSource, sStep, sTitle, sUrlRead;

function failureText(e) {
  // What went wrong, in words. A .NET method called by reflection throws "Exception has been thrown by the target of
  // an invocation", which names nothing (the first build's test, 1 December 2026); the real error is its innermost
  // InnerException, reached through the .NET exception the JScript error wraps.
  var oError = null, sText = String(e.message);
  try {
    var tError = e.GetType();
    while (tError != null && tError.Name != "ErrorObject") tError = tError.BaseType;
    if (tError != null) oError = tError.GetMethod("ToException").Invoke(null, homerArgs([e]));
  }
  catch (eConvert) { oError = null; }
  try {
    while (oError != null && oError.InnerException != null) oError = oError.InnerException;
    if (oError != null && oError.Message != "") sText = oError.GetType().Name + ": " + oError.Message;
  }
  catch (eInner) { }
  return sText;
}

function text(vValue) {
  return (vValue == null) ? "" : String(vValue).replace(/^\s+|\s+$/g, "");
}

function sqlText(vValue) {
  // A value as a SQL literal: NULL when empty, otherwise quoted with each quote doubled.
  var sValue = text(vValue);
  if (sValue == "") return "NULL";
  return "'" + sValue.replace(/'/g, "''") + "'";
}

function homerArgs(aValues) {
  // A script array as the Object[] reflection wants.
  var aArgs = new System.Object[aValues.length];
  for (var iArg = 0; iArg < aValues.length; iArg++) aArgs[iArg] = aValues[iArg];
  return aArgs;
}

function homerCall(sType, sMethod, aValues) {
  // A Homer kit method compiled into DbDo, called by reflection. aValues becomes the argument array, so an out
  // argument comes back in it.
  var tHomer = oAssembly.GetType("Homer." + sType);
  if (tHomer == null) throw new Error("DbDo has no Homer." + sType + "; it may need a newer HomerDev.");
  var oMethod = tHomer.GetMethod(sMethod);
  if (oMethod == null) throw new Error("DbDo has no Homer." + sType + "." + sMethod + "; it may need a newer HomerDev.");
  var aArgs = new System.Object[aValues.length];
  for (var iArg = 0; iArg < aValues.length; iArg++) aArgs[iArg] = aValues[iArg];
  var vResult = null;
  try { vResult = oMethod.Invoke(null, aArgs); }
  catch (e) { throw new Error("Homer." + sType + "." + sMethod + " failed: " + failureText(e)); }
  for (var iBack = 0; iBack < aValues.length; iBack++) aValues[iBack] = aArgs[iBack];
  return vResult;
}

function hostOf(sUrl) {
  var aMatch = /^https?:\/\/([^\/:?#]+)/i.exec(text(sUrl));
  return aMatch ? aMatch[1].toLowerCase().replace(/^www\./, "") : "";
}

function hostIn(sHost, sList) {
  // True when sHost is one of the list's domains or below one, so jobs.lever.co matches lever.co.
  var aDomains = sList.split(" ");
  for (var iDomain = 0; iDomain < aDomains.length; iDomain++) {
    var sDomain = aDomains[iDomain].split("=")[0];
    if (sHost == sDomain || sHost.slice(-(sDomain.length + 1)) == "." + sDomain) return aDomains[iDomain];
  }
  return "";
}

function scalar(sSql) {
  // The first value a query gives, as text, read the way the Outlook script reads its columns.
  var oWriter = new System.IO.StringWriter();
  db.invokeSql("SELECT '|' || coalesce((" + sSql + "), '') || '|' AS col", oWriter);
  var aMatch = /\|([^|]*)\|/.exec(oWriter.ToString());
  return aMatch ? aMatch[1] : "";
}

function readSource(sFrom) {
  // The page's HTML, from an address or a saved file, and the address it was read from.
  if (/^https?:\/\//i.test(sFrom)) {
    var oWait = null;
    // NO OVERLOADED CALL WITH A LITERAL ARRAY (1 December 2026): JScript .NET picks an overload while compiling, and
    // Activator.CreateInstance(type, ["Fetching"]) matched two of them, so the whole script failed to compile ("More
    // than one method or property matches this argument list"). The constructor is found by its one string argument.
    try {
      var aWaitTypes = new System.Type[1];
      aWaitTypes[0] = "".GetType();
      oWait = oAssembly.GetType("Homer.SpokenWait").GetConstructor(aWaitTypes).Invoke(homerArgs(["Fetching"]));
    }
    catch (e) { oWait = null; }
    try {
      var aValues = [sFrom, ""];
      var sPage = text(homerCall("Web", "getPage", aValues));
      sUrlRead = text(aValues[1]) || sFrom;
      return sPage;
    }
    finally { if (oWait != null) oWait.Dispose(); }
  }
  sUrlRead = "";
  return String(homerCall("StructuredData", "pageText", [sFrom]));
}

function chooseSource() {
  // The address or path copied, else a saved page chosen in an Open dialog; "" when the dialog is cancelled.
  var sCopied = "";
  try { if (Clipboard.ContainsText()) sCopied = text(Clipboard.GetText()); } catch (e) { sCopied = ""; }
  if (sCopied.indexOf("\n") < 0 && /^https?:\/\/\S+$/i.test(sCopied)) return sCopied;
  if (sCopied.indexOf("\n") < 0 && /\.(html?|mht|mhtml|txt|eml)$/i.test(sCopied.replace(/^"|"$/g, "")) && System.IO.File.Exists(sCopied.replace(/^"|"$/g, ""))) return sCopied.replace(/^"|"$/g, "");
  var oDialog = new OpenFileDialog();
  oDialog.Title = "Add Job from Posting: choose a saved job page or job email";
  oDialog.Filter = "Saved pages and emails (*.htm, *.html, *.mht, *.mhtml, *.txt, *.eml)|*.htm;*.html;*.mht;*.mhtml;*.txt;*.eml|All files (*.*)|*.*";
  oDialog.InitialDirectory = String(System.Environment.GetEnvironmentVariable("USERPROFILE")) + "\\Downloads"; // not Path.Combine, which is overloaded
  if (oDialog.ShowDialog(frm) != DialogResult.OK) return "";
  return oDialog.FileName;
}

function markdownOf(sDescription) {
  // The description as Markdown, through the kit's Pandoc conversion; plain text when Pandoc cannot be used.
  var sValue = text(sDescription);
  if (sValue.indexOf("<") < 0) return sValue;
  try {
    var aValues = [sValue, ""];
    var sMarkdown = text(homerCall("Conversion", "htmlToMarkdown", aValues));
    if (sMarkdown != "" && text(aValues[1]) == "") return sMarkdown;
  }
  catch (e) { }
  var sPlain = sValue.replace(/<\s*(br|\/p|\/li|\/h\d)\s*\/?>/gi, "\n").replace(/<li[^>]*>/gi, "- ").replace(/<[^>]+>/g, "");
  return text(String(System.Net.WebUtility.HtmlDecode(sPlain)).replace(/\n{3,}/g, "\n\n"));
}

function locationOf(sPlaces) {
  if (sPlaces == "Remote") return "remote";
  return sPlaces;
}

function postingOf() {
  var sHead = "";
  if (dFields["datePosted"] != "") sHead += "Posted " + dFields["datePosted"] + ". ";
  if (dFields["employmentType"] != "") sHead += dFields["employmentType"].charAt(0).toUpperCase() + dFields["employmentType"].slice(1) + ". ";
  var sBody = markdownOf(dFields["description"]);
  return text(text(sHead) + (sHead != "" && sBody != "" ? "\n\n" : "") + sBody);
}

sStep = "starting";
try {
  oAssembly = db.GetType().Assembly;
  bTest = text(System.Environment.GetEnvironmentVariable("DBDO_POSTING")) != "";
  sSource = bTest ? text(System.Environment.GetEnvironmentVariable("DBDO_POSTING")) : chooseSource();
  if (sSource == "") {
    sResult = "No page was chosen, so no job was added.";
  }
  else if ((sStep = "checking the jobs table") && scalar("SELECT count(*) FROM pragma_table_info('jobs') WHERE name IN ('employer', 'title', 'posting')") != "3") {
    sResult = "This database has no jobs table like JobTrail's, so no job was added.";
  }
  else {
    sStep = "reading " + sSource;
    sHtml = readSource(sSource);
    sStep = "finding the posting in the page";
    var aPairs = homerCall("JobPostingReader", "fromHtml", [sHtml]);
    var bEmail = false;
    if (aPairs.Length == 0 && sHtml != "") {
      sStep = "reading it as an email about a job";
      aPairs = homerCall("JobPostingReader", "fromEmail", [sHtml]);
      bEmail = aPairs.Length > 0;
    }
    dFields = {};
    for (var iPair = 0; iPair + 1 < aPairs.Length; iPair += 2) dFields[String(aPairs[iPair])] = text(aPairs[iPair + 1]);
    if (sHtml == "") {
      sResult = "The page could not be read from " + sSource + ". If it is on LinkedIn or Indeed, save it in your browser with Control+S and choose the saved file.";
    }
    else if (aPairs.Length == 0 || dFields["title"] == "") {
      sResult = "That page has no job posting data, and it is not an email about one job, so no job was added. If it is on LinkedIn or Indeed, save the page in your browser with Control+S and choose the saved file; a page saved from the job's own site usually has it.";
    }
    else {
      sStep = "preparing the fields";
      var sUrl = dFields["url"] || sUrlRead;
      var sHost = hostOf(sUrl);
      var sSystem = hostIn(sHost, sSystems);
      var bRemote = /^remote/i.test(dFields["location"]);
      sTitle = dFields["title"];
      // In the table's order. status and tags are set only when the job is new; the others come from the posting.
      var sFrom = sHost != "" ? (hostIn(sHost, sBoards) != "" ? "board" : "employer site")
        : (/(indeed|linkedin|glassdoor|ziprecruiter|monster|dice|simplyhired|careerbuilder|usajobs)\.(com|gov)/i.test(sHtml) ? "board" : "network");
      var aPosting = [["employer", dFields["employer"]], ["title", sTitle], ["source", sFrom],
        ["location", locationOf(dFields["location"])], ["pay", dFields["pay"]], ["ats", sSystem == "" ? "" : sSystem.split("=")[1]],
        ["reference", dFields["reference"]], ["closing_date", dFields["validThrough"]], ["posting", postingOf()], ["url", sUrl]];
      var lNames = [], lValues = [], lSets = [];
      for (var iField = 0; iField < aPosting.length; iField++) {
        if (text(aPosting[iField][1]) == "") continue;
        lNames.push(aPosting[iField][0]);
        lValues.push(sqlText(aPosting[iField][1]));
        if (aPosting[iField][0] != "employer" && aPosting[iField][0] != "title") lSets.push(aPosting[iField][0] + " = " + sqlText(aPosting[iField][1]));
      }
      var sWhere = " WHERE coalesce(employer, '') = " + sqlText(dFields["employer"]).replace(/^NULL$/, "''") + " AND coalesce(title, '') = " + sqlText(sTitle);
      // THE TABLE DECIDES WHETHER THE JOB IS HERE: its prime is the employer and the title, under a unique index, so an
      // insert of a job already here is ignored and the job is updated instead.
      sStep = "adding the job";
      iRows = db.invokeSql("INSERT OR IGNORE INTO jobs (" + lNames.join(", ") + ", status" + (bRemote ? ", tags" : "") + ") VALUES ("
        + lValues.join(", ") + ", 'lead'" + (bRemote ? ", 'remote'" : "") + ")", null);
      var sAt = dFields["employer"] != "" ? " at " + dFields["employer"] : "";
      if (iRows > 0) {
        sResult = "Added the job " + sTitle + sAt + (bEmail ? ", from its email," : ",") + " as a lead.";
      }
      else {
        sStep = "updating the job";
        if (lSets.length > 0) db.invokeSql("UPDATE jobs SET " + lSets.join(", ") + sWhere, null);
        sResult = "Updated the job " + sTitle + sAt + " from its posting; its status, notes and the rest are as you left them.";
      }
      sStep = "finding the job's id";
      sId = scalar("SELECT job_id FROM jobs" + sWhere);
      sStep = "opening Edit Record";
      if (!bTest && frm != null && sId != "") {
        if (!frm.invokeEditRecordAt("jobs", "job_id", sId)) sResult += " Press F5 to see it.";
      }
    }
  }
}
catch (e) {
  sResult = "ERROR while " + sStep + ": " + failureText(e);
}
sResult;
