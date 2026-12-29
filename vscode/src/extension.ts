/* Starts studio/studio.py and shows its page in a panel. The work is done there; keep this file thin. */
import * as vscode from "vscode";
import { ChildProcess, spawn } from "child_process";
import * as fs from "fs";
import * as net from "net";
import * as path from "path";

interface State { build: string; build_id: number; errors: { file: string; line: number; column: number; text: string }[]; bin: string }

const t = vscode.l10n.t;
let server: ChildProcess | undefined, port = 0, starting: Promise<boolean> | undefined;
let panel: vscode.WebviewPanel | undefined, timer: NodeJS.Timeout | undefined, lastBuild = -1, lastBin = "";
let problems: vscode.DiagnosticCollection, output: vscode.OutputChannel;

function root(): string | undefined {
  return vscode.workspace.workspaceFolders?.map(f => f.uri.fsPath).find(f => fs.existsSync(path.join(f, "studio", "studio.py")));
}

function freePort(): Promise<number> {
  return new Promise((ok, fail) => { const s = net.createServer(); s.on("error", fail); s.listen(0, "127.0.0.1", () => { const p = (s.address() as net.AddressInfo).port; s.close(() => ok(p)); }); });
}

async function setup() {
  const at = root(); if (!at) { vscode.window.showErrorMessage(t("Open the Remap folder first: the one that has studio/studio.py.")); return; }
  const terminal = vscode.window.createTerminal({ name: "Remap", cwd: at }); terminal.show(); terminal.sendText("bash studio/setup.sh");
}

async function start(): Promise<boolean> {
  if (server) return true;
  const at = root(); if (!at) { vscode.window.showErrorMessage(t("Open the Remap folder first: the one that has studio/studio.py.")); return false; }
  if (!fs.existsSync(path.join(at, "work", "studio", "blank.bin"))) {
    const yes = t("Set up"); if (await vscode.window.showWarningMessage(t("This computer is not set up for Remap yet."), yes) === yes) await setup();
    return false;
  }
  const own = path.join(at, ".venv", "bin", "python"), python = vscode.workspace.getConfiguration("remap").get<string>("python") || (fs.existsSync(own) ? own : "python3");
  port = await freePort();
  return new Promise(ok => {
    const p = spawn(python, ["-u", path.join(at, "studio", "studio.py"), "--no-browser", "--port", String(port)], { cwd: at }); let text = "", up = false;
    server = p; output.clear();
    const read = (d: Buffer) => { text = (text + d).slice(-4000); output.append(String(d)); if (!up && text.includes("Remap Studio:")) { up = true; lastBuild = -1; lastBin = ""; timer = setInterval(poll, 700); ok(true); } };
    p.stdout.on("data", read); p.stderr.on("data", read);
    const ended = (why: string) => {
      if (server === p) { server = undefined; if (timer) clearInterval(timer); problems.clear(); }
      if (!up) { up = true; vscode.window.showErrorMessage(t("The simulator did not start: {0}", why)); ok(false); }
    };
    p.on("error", e => ended(e.message)); p.on("exit", () => ended(text.trim().split("\n").pop() ?? ""));
  });
}
function ready(): Promise<boolean> { return starting ??= start().finally(() => { starting = undefined; }); }

async function poll() {
  let s: State; try { s = await (await fetch(`http://127.0.0.1:${port}/state`)).json() as State; } catch { return; }
  if (s.build_id !== lastBuild && s.build !== "running") {                      // Build errors, at their line
    lastBuild = s.build_id; problems.clear(); const files = new Map<string, vscode.Diagnostic[]>();
    for (const e of s.errors) {
      const d = new vscode.Diagnostic(new vscode.Range(e.line - 1, e.column - 1, e.line - 1, e.column), e.text, vscode.DiagnosticSeverity.Error); d.source = "Remap";
      files.set(e.file, [...files.get(e.file) ?? [], d]);
    }
    for (const [f, d] of files) problems.set(vscode.Uri.file(f), d);
  }
  if (s.bin && s.bin !== lastBin) {
    const show = t("Show in folder"), file = s.bin;
    vscode.window.showInformationMessage(t("The .bin is ready: {0}", path.basename(file)), show).then(a => { if (a === show) vscode.commands.executeCommand("revealFileInOS", vscode.Uri.file(file)); });
  }
  lastBin = s.bin;
}

async function open() {
  if (panel && server) { panel.reveal(undefined, true); return; }
  if (!await ready()) return;
  if (!panel) {
    panel = vscode.window.createWebviewPanel("remap.pedal", t("Pedal"), { viewColumn: vscode.ViewColumn.Beside, preserveFocus: true }, { enableScripts: true, retainContextWhenHidden: true });
    panel.onDidDispose(() => { panel = undefined; });
  }
  const kind = vscode.window.activeColorTheme.kind, dark = kind === vscode.ColorThemeKind.Dark || kind === vscode.ColorThemeKind.HighContrast, url = `http://127.0.0.1:${port}`;
  panel.webview.html = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; frame-src ${url}; style-src 'unsafe-inline'">
<style>html,body{margin:0;padding:0;height:100%}iframe{border:0;width:100%;height:100%;display:block}</style><iframe src="${url}/?theme=${dark ? "dark" : "light"}" title="Remap Studio"></iframe>`;
}

async function act(what: string) {
  await open(); if (!server) return;
  await fetch(`http://127.0.0.1:${port}/${what}`, { method: "POST", headers: { "X-Remap": "1" }, body: "{}" }).catch(() => undefined);
}

export function activate(context: vscode.ExtensionContext) {
  problems = vscode.languages.createDiagnosticCollection("remap"); output = vscode.window.createOutputChannel("Remap");
  const item = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Left); item.text = "$(device-mobile) " + t("Pedal"); item.tooltip = t("Open the simulated pedal"); item.command = "remap.open";
  if (root()) item.show();
  const command = (name: string, f: () => unknown) => vscode.commands.registerCommand("remap." + name, f);
  context.subscriptions.push(problems, output, item, command("open", open), command("build", () => act("build")), command("test", () => act("test")), command("bin", () => act("bin")), command("setup", setup),
    vscode.window.onDidChangeActiveColorTheme(() => { if (panel && server) { const p = panel; panel = undefined; p.dispose(); void open(); } }));
}

export function deactivate() { if (timer) clearInterval(timer); server?.kill("SIGINT"); server = undefined; }
