import re, html, sys

def highlight_c(code):
    return [highlight_line(line) for line in code.split('\n')]

def highlight_line(line):
    pattern = re.compile(
        r'(?P<comment>/\*.*?\*/|//.*$)'
        r'|(?P<preproc>^\s*#include\s*(<[^>]+>|"[^"]+")|^\s*#define\s+\S+)'
        r'|(?P<string>"([^"\\]|\\.)*")'
        r'|(?P<char>\'([^\'\\]|\\.)*\')'
        r'|(?P<number>\b\d+\.\d+\b|\b\d+\b)'
        r'|(?P<keyword>\b(int|float|char|double|void|if|else|while|for|return|struct|sizeof|switch|case|default|break|continue|const|unsigned)\b)'
        r'|(?P<funcname>\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\())'
        r'|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)'
    )

    result = ''
    pos = 0
    for m in pattern.finditer(line):
        if m.start() > pos:
            result += html.escape(line[pos:m.start()])
        kind = m.lastgroup
        text = html.escape(m.group())
        if kind == 'comment':
            result += f'<span class="c-comment">{text}</span>'
        elif kind == 'preproc':
            result += f'<span class="c-preproc">{text}</span>'
        elif kind in ('string', 'char'):
            result += f'<span class="c-string">{text}</span>'
        elif kind == 'number':
            result += f'<span class="c-number">{text}</span>'
        elif kind == 'keyword':
            result += f'<span class="c-keyword">{text}</span>'
        elif kind == 'funcname':
            result += f'<span class="c-func">{text}</span>'
        else:
            result += text
        pos = m.end()
    if pos < len(line):
        result += html.escape(line[pos:])
    return result

if __name__ == '__main__':
    with open(sys.argv[1]) as f:
        code = f.read()
    for l in highlight_c(code):
        print(l)
