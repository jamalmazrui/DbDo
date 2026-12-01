/*
DbDo.js -- JScript .NET support module for DbDo scripting.

Modeled on Jamal Mazrui's Eval.js / jsSupport.js for EdSharp. The pattern
is the same: a tiny class with a static function whose body uses JScript's
built-in eval(code, "unsafe"), executed in a context where the host
application's namespace and the standard .NET BCL namespaces have already
been imported. User snippets can then reference any of those types
directly without writing import statements themselves.

This file is compiled at build time by jsc.exe (the JScript .NET compiler,
ships with .NET Framework v4.0.30319) into DbDo.dll. DbDo.exe references
that DLL via /reference: and calls DbDo.JS.runScript via reflection from
C# to run user scripts.

Globals exposed inside the eval scope, visible to user .js snippets:
  frm -- the DbDoForm instance (passed in from C# as frmArg).
  db  -- shortcut for frm.db (the DbDoManager).

Naming follows Camel Type conventions: lower-camelCase for functions,
methods, and variables; no "o" prefix on managed types; frm and db are
the conventional short forms for Form and database. The function is
named runScript rather than the more obvious eval because eval is a
JScript built-in -- we cannot shadow it inside our own body.

Usage from C# (via reflection so DbDo.cs takes no compile-time
dependency on the JScript assembly):
  var asm = Assembly.Load("DbDo");
  var jsType = asm.GetType("DbDo.JS");
  var mi = jsType.GetMethod("runScript",
    new Type[] { typeof(string), typeof(object), typeof(object) });
  string sResult = (string)mi.Invoke(null, new object[] { sCode, frm, db });

The returned string is whatever the script's last expression evaluated
to, converted with .ToString(). On compile or runtime error, the
returned string is "ERROR: " followed by the exception message; the
script does NOT throw out to the host so DbDo's UI stays responsive.

Notes for the build:
  We deliberately do NOT use the DbDo namespace inside DbDo.exe's
  C# code at compile time. The host DbDo.exe is built AFTER DbDo.dll,
  so a compile-time C# `using DbDo;` could be ambiguous with the C#
  namespace DbDo declared in DbDo.cs. Snippets reach DbDo types via
  the late-bound frm and db parameters which are typed as Object.
  JScript's late-bound dispatch resolves member access at runtime
  with no compile-time type information needed.

  Note also that JScript .NET's package keyword creates a CLR namespace.
  Because DbDo.cs's C# namespace is also DbDo, the type lookup from
  C# is done by string ("DbDo.JS") via Assembly.GetType, which is
  unambiguous because it queries DbDo.dll specifically rather than
  the global type table.
*/

import System;
import System.Collections;
import System.Data;
import System.IO;
import System.Reflection;
import System.Text;
import System.Text.RegularExpressions;
import System.Windows.Forms;

package DbDo {

public class JS {

  // runScript: run a JScript .NET expression or statement block.
  // frmArg and dbArg become the in-scope variables frm and db that
  // user scripts can read and call. The method is named runScript
  // rather than eval because eval is a JScript built-in we use
  // inside the body.
  // lastFailure: the whole .NET exception behind the last script error, for a log (1 December 2026).
  public static var lastFailure : String = "";

  public static function runScript(sCode : String, frmArg : Object, dbArg : Object) : String {
    lastFailure = "";
    try {
      return evalScript(sCode, frmArg, dbArg);
    }
    catch (ex) {
      // THE REAL ERROR (1 December 2026). A .NET method the script calls by reflection or late binding fails as
      // "Exception has been thrown by the target of an invocation", which names nothing; Add-Job-from-Posting.js failed
      // that way in two builds. The JScript error wraps the .NET exception, whose innermost InnerException is the cause.
      var sMessage = ex.message;
      try {
        // Found by reflection, so this file compiles whatever the JScript runtime's version: ErrorObject.ToException
        // gives the .NET exception a JScript error wraps.
        var oError = null;
        var tError = ex.GetType();
        while (tError != null && tError.Name != "ErrorObject") tError = tError.BaseType;
        if (tError != null) {
          var oConvert = tError.GetMethod("ToException", BindingFlags.Public | BindingFlags.Static);
          var aConvertArgs : Object[] = new Object[1];
          aConvertArgs[0] = ex;
          if (oConvert != null) oError = oConvert.Invoke(null, aConvertArgs);
        }
        if (oError != null) {
          lastFailure = oError.ToString();
          while (oError.InnerException != null) oError = oError.InnerException;
          sMessage = oError.GetType().Name + ": " + oError.Message;
        }
      }
      catch (exInner) { }
      return "ERROR: " + sMessage;
    }
  }

  // evalScript: the eval itself, OUTSIDE any try block (1 December 2026). JScript .NET adds a script's function
  // declarations to the scope that calls eval, which must be the function's own StackFrame; inside a try block that
  // scope is a BlockScope instead, and eval fails with "Unable to cast object of type 'Microsoft.JScript.BlockScope' to
  // type 'Microsoft.JScript.StackFrame'" before the script's first line runs. Any script that declares a function --
  // Add-Job-from-Posting.js and the Import-Outlook-Contacts scripts among them -- failed that way while eval sat in
  // runScript's try. runScript keeps the try and calls this. frm and db are the in-scope variables a script uses.
  private static function evalScript(sCode : String, frmArg : Object, dbArg : Object) : String {
    var db = dbArg, frm = frmArg, result = null;
    result = eval(sCode, "unsafe");
    if (result == null) return "";
    if (result == undefined) return "";
    return result.ToString();
  }

} // class JS

} // package DbDo
