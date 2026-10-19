import html, sys
sys.path.insert(0, '.')
from highlight import highlight_c

BASE = '/home/user/css2/exercises_10_11_12'

VSCODE_CSS = """
* { box-sizing: border-box; }
body { margin:0; padding:0; background:#1e1e1e; font-family: 'Segoe UI', Arial, sans-serif; }
.window { width: 1280px; background:#1e1e1e; display:flex; flex-direction:column; overflow:hidden; border:1px solid #000000; }
.titlebar { height:30px; background:#323233; display:flex; align-items:center; padding:0 0 0 10px; color:#cccccc; font-size:12px; }
.titlebar .vslogo { width:16px; height:16px; margin-right:8px; border-radius:3px;
    background: linear-gradient(135deg,#0065A9 0%,#007ACC 50%,#1F9CF0 100%); }
.titlebar .title { flex:1; text-align:center; color:#c9c9c9; margin-right:138px; }
.wincontrols { display:flex; height:100%; margin-left:auto; }
.wincontrols div { width:46px; height:30px; display:flex; align-items:center; justify-content:center; color:#cccccc; font-size:12px; }
.main { flex:1; display:flex; overflow:hidden; }
.activitybar { width:48px; background:#333333; display:flex; flex-direction:column; align-items:center; padding-top:8px; gap:22px; }
.activitybar .icon { width:24px; height:24px; opacity:0.55; color:#cccccc; text-align:center; }
.activitybar .icon.active { opacity:1; border-left:2px solid #ffffff; color:#ffffff; }
.sidebar { width:240px; background:#252526; color:#cccccc; font-size:13px; padding-top:8px; flex-shrink:0; }
.sidebar .header { padding:4px 20px; font-size:11px; letter-spacing:1px; color:#bbbbbb; font-weight:600; }
.sidebar .folder { padding:3px 12px; display:flex; align-items:center; gap:6px; color:#cccccc; font-weight:600;}
.sidebar .file { padding:3px 12px 3px 30px; display:flex; align-items:center; gap:6px; color:#cccccc; cursor:default;}
.sidebar .file.active { background:#37373d; }
.icon-c { color:#3fa4de; font-weight:700; font-size:10px; width:22px;}
.editorwrap { flex:1; display:flex; flex-direction:column; background:#1e1e1e; overflow:hidden; min-width:0; }
.tabs { height:35px; background:#2d2d2d; display:flex; align-items:stretch; border-bottom:1px solid #1e1e1e; flex-shrink:0; }
.tab { display:flex; align-items:center; gap:8px; padding:0 14px; color:#969696; font-size:13px; background:#2d2d2d; border-right:1px solid #252526; }
.tab.active { background:#1e1e1e; color:#ffffff; border-top:2px solid #007acc; }
.editor { flex-shrink:0; display:flex; font-family:'Consolas','Courier New',monospace; font-size:13.5px; line-height:20px; overflow:hidden; padding-top:8px;}
.linenums { width:44px; text-align:right; color:#6e7681; padding-right:12px; user-select:none; }
.linenums div { height:20px; }
.code { flex:1; color:#d4d4d4; white-space:pre; padding-right:20px; }
.code div { height:20px; }
.panel { flex-shrink:0; background:#1e1e1e; border-top:1px solid #2d2d2d; display:flex; flex-direction:column; }
.panel .panelTabs { height:34px; background:#1e1e1e; display:flex; align-items:center; padding-left:14px; gap:18px; border-bottom:1px solid #2d2d2d; flex-shrink:0;}
.panel .panelTabs span { font-size:12px; color:#969696; letter-spacing:0.4px; padding:0 2px; }
.panel .panelTabs span.active { color:#ffffff; border-bottom:1px solid #ffffff; padding-bottom:9px; }
.panel .termarea { padding:8px 14px 16px 14px; font-family:'Cascadia Mono','Consolas',monospace; font-size:13.5px; line-height:19px; color:#cccccc; white-space:pre-wrap; }
.statusbar { height:22px; background:#007acc; color:white; font-size:11px; display:flex; align-items:center; padding:0 10px; gap:16px; flex-shrink:0;}
.c-keyword { color:#569cd6; }
.c-string { color:#ce9178; }
.c-comment { color:#6a9955; font-style:italic; }
.c-number { color:#b5cea8; }
.c-func { color:#dcdcaa; }
.c-preproc { color:#c586c0; }
.ps-prompt { color:#e8e8e8; }
.ps-path { color:#6fbfff; }
.ps-out { color:#cccccc; }
"""


def win_titlebar(title):
    return f"""<div class="titlebar">
      <div class="vslogo"></div>
      <div class="title">{html.escape(title)}</div>
      <div class="wincontrols">
        <div>&#9472;</div>
        <div>&#9633;</div>
        <div>&#10005;</div>
      </div>
    </div>"""


def build_sidebar(files, active_filename):
    file_rows = ''
    for fname in files:
        active_cls = 'active' if fname == active_filename else ''
        file_rows += f'<div class="file {active_cls}"><span class="icon-c">C</span><span>{html.escape(fname)}</span></div>\n'
    return f"""<div class="sidebar">
      <div class="header">EXPLORER</div>
      <div class="folder">&#9660; EXERCISES_10_11_12</div>
      {file_rows}
    </div>"""


def build_terminal_lines_html(term_lines, prompt_path):
    body = ''
    for kind, text in term_lines:
        if kind == 'prompt':
            body += (f'<span class="ps-prompt">PS </span><span class="ps-path">{html.escape(prompt_path)}</span>'
                      f'<span class="ps-prompt">&gt; {html.escape(text)}</span>\n')
        elif kind == 'out':
            body += f'<span class="ps-out">{html.escape(text)}</span>\n'
        elif kind == 'blank':
            body += '\n'
        elif kind == 'cursor':
            body += (f'<span class="ps-prompt">PS </span><span class="ps-path">{html.escape(prompt_path)}</span>'
                      f'<span class="ps-prompt">&gt; </span><span style="display:inline-block;width:8px;height:15px;background:#cccccc;vertical-align:middle;"></span>\n')
    return body


def build_vscode_full_page(title, active_filename, code_lines_html, files, statustext,
                            terminal_lines=None, prompt_path=None, editor_max_lines=None,
                            panel_tab="TERMINAL"):
    sidebar = build_sidebar(files, active_filename)

    lines = code_lines_html if editor_max_lines is None else code_lines_html[:editor_max_lines]
    line_nums = ''.join(f'<div>{i+1}</div>' for i in range(len(lines)))
    code_body = ''.join(f'<div>{l if l.strip() else "&nbsp;"}</div>' for l in lines)

    panel_html = ""
    if terminal_lines is not None:
        term_body = build_terminal_lines_html(terminal_lines, prompt_path)
        tabs = ['PROBLEMS', 'OUTPUT', 'DEBUG CONSOLE', 'TERMINAL']
        tab_spans = ''.join(
            f'<span class="{"active" if t == panel_tab else ""}">{t}</span>' for t in tabs)
        panel_html = f"""<div class="panel">
          <div class="panelTabs">{tab_spans}</div>
          <div class="termarea">{term_body}</div>
        </div>"""

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{VSCODE_CSS}</style></head>
<body>
<div class="window">
  {win_titlebar(title + " - exercises_10_11_12 - Visual Studio Code")}
  <div class="main">
    <div class="activitybar">
      <div class="icon active">&#128196;</div>
      <div class="icon">&#128269;</div>
      <div class="icon">&#9100;</div>
      <div class="icon">&#128230;</div>
    </div>
    {sidebar}
    <div class="editorwrap" style="flex:1;">
      <div class="tabs">
        <div class="tab active"><span class="icon-c">C</span><span>{html.escape(active_filename)}</span></div>
      </div>
      <div class="editor">
        <div class="linenums">{line_nums}</div>
        <div class="code">{code_body}</div>
      </div>
      {panel_html}
    </div>
  </div>
  <div class="statusbar">{statustext}</div>
</div>
</body></html>"""


files_list = ['tac.c', 'codegen.c', 'optimize.c']
PROMPT_PATH = "C:\\Users\\Student\\exercises_10_11_12"


def read(name):
    with open(f'{BASE}/{name}') as f:
        return f.read().rstrip('\n')


# ---------------- Source code screenshots (editor only) ----------------
for fname in files_list:
    lines_html = highlight_c(read(fname) + '\n')
    page = build_vscode_full_page(fname, fname, lines_html, files_list,
                                   "UTF-8 | LF | C | Ln 1, Col 1")
    out = f'{BASE}/screenshots/ps_vscode_{fname.replace(".","_")}.html'
    with open(out, 'w') as f:
        f.write(page)
    print("wrote", out)

# ---------------- Exercise 10: TAC generation ----------------
tac_lines = highlight_c(read('tac.c') + '\n')
out10 = read('out_exercise10_full.txt')
term_lines = [
    ('prompt', 'gcc -Wall -o tac.exe tac.c'),
    ('prompt', '.\\tac.exe'),
    ('out', out10),
    ('cursor', ''),
]
page = build_vscode_full_page('tac.c', 'tac.c', tac_lines, files_list,
                               "UTF-8 | LF | C | Ln 1, Col 1",
                               terminal_lines=term_lines, prompt_path=PROMPT_PATH,
                               editor_max_lines=14)
with open(f'{BASE}/screenshots/ps_output_exercise10.html', 'w') as f:
    f.write(page)

# ---------------- Exercise 11: target code generation ----------------
cg_lines = highlight_c(read('codegen.c') + '\n')
out11 = read('out_exercise11_full.txt')
term_lines = [
    ('prompt', 'gcc -Wall -o codegen.exe codegen.c'),
    ('prompt', '.\\codegen.exe'),
    ('out', out11),
    ('cursor', ''),
]
page = build_vscode_full_page('codegen.c', 'codegen.c', cg_lines, files_list,
                               "UTF-8 | LF | C | Ln 1, Col 1",
                               terminal_lines=term_lines, prompt_path=PROMPT_PATH,
                               editor_max_lines=14)
with open(f'{BASE}/screenshots/ps_output_exercise11.html', 'w') as f:
    f.write(page)

# ---------------- Exercise 12: constant folding ----------------
opt_lines = highlight_c(read('optimize.c') + '\n')
out12 = read('out_exercise12_full.txt')
term_lines = [
    ('prompt', 'gcc -Wall -o optimize.exe optimize.c'),
    ('prompt', '.\\optimize.exe'),
    ('out', out12),
    ('cursor', ''),
]
page = build_vscode_full_page('optimize.c', 'optimize.c', opt_lines, files_list,
                               "UTF-8 | LF | C | Ln 1, Col 1",
                               terminal_lines=term_lines, prompt_path=PROMPT_PATH,
                               editor_max_lines=14)
with open(f'{BASE}/screenshots/ps_output_exercise12.html', 'w') as f:
    f.write(page)

print("All HTML pages generated.")
