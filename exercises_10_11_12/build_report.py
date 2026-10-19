import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.section import WD_SECTION

BASE = '/home/user/css2/exercises_10_11_12'

DARK_BLUE = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT_BLUE = RGBColor(0x2E, 0x5E, 0x9E)
HEADER_FILL = "1F3A5F"
CODE_FILL = "F5F5F5"
GRAY_TEXT = RGBColor(0x40, 0x40, 0x40)

FONT_BODY = "Calibri"
FONT_CODE = "Consolas"


# ---------- low level helpers ----------

def set_cell_background(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)


def set_cell_borders(cell, color="4472C4", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tcPr.append(borders)


def set_repeat_table_header(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def add_page_border(section):
    sectPr = section._sectPr
    pgBorders = OxmlElement('w:pgBorders')
    pgBorders.set(qn('w:offsetFrom'), 'page')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '18')
        el.set(qn('w:space'), '24')
        el.set(qn('w:color'), '1F3A5F')
        pgBorders.append(el)
    sectPr.append(pgBorders)


def add_page_number_field(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement('w:fldChar')
    fld1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'PAGE'
    fld2 = OxmlElement('w:fldChar')
    fld2.set(qn('w:fldCharType'), 'end')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def set_run_font(run, name=FONT_BODY, size=12, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), name)
    rFonts.set(qn('w:hAnsi'), name)
    rFonts.set(qn('w:cs'), name)


# ---------- content helpers ----------

def add_section_heading(doc, number, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"{number}.  {text}")
    set_run_font(run, size=13, bold=True, color=ACCENT_BLUE)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), 'A9C4E8')
    pbdr.append(bottom)
    pPr.append(pbdr)
    return p


def add_body_text(doc, text, size=12, italic=False, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    set_run_font(run, size=size, italic=italic, color=RGBColor(0, 0, 0))
    return p


def add_numbered_list(doc, items):
    for item in items:
        p = doc.add_paragraph(style='List Number')
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(item)
        set_run_font(run, size=12)


def add_code_block(doc, code_text, size=10):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.rows[0].cells[0]
    cell.width = Inches(6.4)
    set_cell_background(cell, CODE_FILL)
    set_cell_borders(cell, color="B0B0B0", sz="4")

    cell.paragraphs[0].text = ""
    lines = code_text.split('\n')
    first = True
    for line in lines:
        if first:
            p = cell.paragraphs[0]
            first = False
        else:
            p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        content = line if line.strip() != "" else " "
        run = p.add_run(content)
        set_run_font(run, name=FONT_CODE, size=size, color=RGBColor(0x20, 0x20, 0x20))
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for edge, val in (('top', '120'), ('bottom', '120'), ('left', '160'), ('right', '160')):
        node = OxmlElement(f'w:{edge}')
        node.set(qn('w:w'), val)
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc, image_path, caption, width=6.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    run = p.add_run()
    run.add_picture(image_path, width=Inches(width))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    cap_run = cap.add_run(caption)
    set_run_font(cap_run, size=10, italic=True, color=GRAY_TEXT)
    return p


def add_exercise_banner(doc, ex_no, title):
    table = doc.add_table(rows=2, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell1 = table.rows[0].cells[0]
    cell2 = table.rows[1].cells[0]
    set_cell_background(cell1, HEADER_FILL)
    set_cell_background(cell2, "2E5E9E")
    set_cell_borders(cell1, color="1F3A5F", sz="4")
    set_cell_borders(cell2, color="1F3A5F", sz="4")

    p1 = cell1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(4)
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run(f"EXERCISE NO: {ex_no}")
    set_run_font(r1, size=14, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    p2 = cell2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(title.upper())
    set_run_font(r2, size=15, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(6)
    return table


# ================= DOCUMENT START =================

doc = Document()

normal = doc.styles['Normal']
normal.font.name = FONT_BODY
normal.font.size = Pt(12)
rpr = normal.element.get_or_add_rPr()
rFonts = rpr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rpr.append(rFonts)
rFonts.set(qn('w:ascii'), FONT_BODY)
rFonts.set(qn('w:hAnsi'), FONT_BODY)

section = doc.sections[0]
section.page_width = Inches(8.27)
section.page_height = Inches(11.69)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.top_margin = Inches(0.9)
section.bottom_margin = Inches(0.9)

# =========================================================
# COVER PAGE
# =========================================================
add_page_border(section)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
set_run_font(run, size=15, bold=True, color=DARK_BLUE)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("COMPILER DESIGN LABORATORY")
set_run_font(run, size=15, bold=True, color=DARK_BLUE)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Dr Raja M")
set_run_font(run, size=12, italic=True, color=GRAY_TEXT)

doc.add_paragraph()

rule_table = doc.add_table(rows=1, cols=1)
rule_table.alignment = WD_TABLE_ALIGNMENT.CENTER
rc = rule_table.rows[0].cells[0]
rc.width = Inches(5.5)
set_cell_background(rc, "1F3A5F")
rc.paragraphs[0].text = ""
tr_height = rule_table.rows[0]
trPr = tr_height._tr.get_or_add_trPr()
trHeight = OxmlElement('w:trHeight')
trHeight.set(qn('w:val'), '60')
trHeight.set(qn('w:hRule'), 'exact')
trPr.append(trHeight)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("LAB RECORD")
set_run_font(run, size=30, bold=True, color=ACCENT_BLUE)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Exercises 10, 11 and 12")
set_run_font(run, size=18, bold=True, color=DARK_BLUE)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("(Three-Address Code Generation, Target Code Generation and Code Optimization)")
set_run_font(run, size=14, italic=True, color=GRAY_TEXT)

for _ in range(3):
    doc.add_paragraph()

info_table = doc.add_table(rows=5, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
labels = ["Student Name", "Register Number", "Faculty", "Subject", "Academic Year"]
values = ["Aravinda Kannan KS", "24BCE1290", "Dr Raja M",
          "Compiler Design Laboratory", "2025 - 2026"]
for i, (lab, val) in enumerate(zip(labels, values)):
    c0 = info_table.rows[i].cells[0]
    c1 = info_table.rows[i].cells[1]
    c0.width = Inches(2.2)
    c1.width = Inches(3.6)
    p0 = c0.paragraphs[0]
    r0 = p0.add_run(lab + " : ")
    set_run_font(r0, size=12, bold=True, color=DARK_BLUE)
    p1 = c1.paragraphs[0]
    r1 = p1.add_run(val)
    set_run_font(r1, size=12)
    for c in (c0, c1):
        tcPr = c._tc.get_or_add_tcPr()
        borders = OxmlElement('w:tcBorders')
        for edge in ('top', 'left', 'bottom', 'right'):
            el = OxmlElement(f'w:{edge}')
            el.set(qn('w:val'), 'nil')
            borders.append(el)
        tcPr.append(borders)

for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Date of Submission: 19 October 2026")
set_run_font(run, size=12, color=GRAY_TEXT)

doc.add_page_break()

new_sec = doc.add_section(WD_SECTION.NEW_PAGE)
new_sec.left_margin = Inches(1)
new_sec.right_margin = Inches(1)
new_sec.top_margin = Inches(0.9)
new_sec.bottom_margin = Inches(0.9)

footer = new_sec.footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run("Page ")
add_page_number_field(fp)
for r in fp.runs:
    set_run_font(r, size=10, color=GRAY_TEXT)

header = new_sec.header
header.is_linked_to_previous = False
hp = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hr = hp.add_run("Compiler Design Laboratory — Exercises 10, 11 and 12 — Aravinda Kannan KS (24BCE1290)")
set_run_font(hr, size=10, italic=True, color=GRAY_TEXT)
pPr = hp._p.get_or_add_pPr()
pbdr = OxmlElement('w:pBdr')
bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'), 'single')
bottom.set(qn('w:sz'), '6')
bottom.set(qn('w:space'), '4')
bottom.set(qn('w:color'), 'A9C4E8')
pbdr.append(bottom)
pPr.append(pbdr)


def load(name):
    with open(f'{BASE}/{name}') as f:
        return f.read().rstrip('\n')


tac_c = load('tac.c')
codegen_c = load('codegen.c')
optimize_c = load('optimize.c')
out10 = load('out_exercise10_full.txt')
out11 = load('out_exercise11_full.txt')
out12 = load('out_exercise12_full.txt')

# =========================================================
# EXERCISE 10 — Three-Address Code generation
# =========================================================
add_exercise_banner(doc, 10, "Implementation of Three-Address Code Generation")

add_section_heading(doc, 1, "Exercise Number")
add_body_text(doc, "10")

add_section_heading(doc, 2, "Title")
add_body_text(doc, "Implementation of Three-Address Code Generation")

add_section_heading(doc, 3, "Aim")
add_body_text(doc,
    "To implement a C program that generates Three-Address Code (TAC) for a given arithmetic "
    "expression by identifying operators, operands, and intermediate results.")

add_section_heading(doc, 4, "Theory")
add_body_text(doc,
    "Three-address code is an intermediate representation used by compilers in which every "
    "instruction has at most one operator on its right-hand side, together with at most two "
    "operands, so that the result of any sub-expression can be named and reused — typically "
    "through compiler-generated temporary variables such as t1, t2, and so on. Breaking a "
    "complex expression down into a sequence of three-address instructions makes operator "
    "precedence and associativity explicit, and gives later compiler phases (optimization and "
    "code generation) a simple, uniform instruction format to work with instead of a parse tree "
    "or a raw expression string.")

add_section_heading(doc, 5, "Algorithm")
add_numbered_list(doc, [
    "Start.",
    "Read an arithmetic expression from the user.",
    "Initialize a temporary variable counter to zero.",
    "Scan the expression and identify operands, operators, and parentheses.",
    "Process multiplication and division before addition and subtraction.",
    "Process expressions inside parentheses before evaluating the remaining expression.",
    "For each operation: generate a new temporary variable, produce a TAC instruction using the "
    "operands and operator, and replace the processed subexpression with the temporary variable.",
    "Continue until the entire expression is processed.",
    "Display the generated Three-Address Code.",
    "Stop.",
])

add_section_heading(doc, 6, "Pseudocode")
add_code_block(doc,
"""START
    Read an arithmetic expression from the user
    tempCount <- 0

    REPEAT for '*' and '/' (left to right), then for '+' and '-' (left to right):
        FOR each operator occurrence found in the expression
            left  <- operand immediately before the operator
            right <- operand immediately after the operator
            tempCount <- tempCount + 1
            temp <- "t" + tempCount
            EMIT  temp " = " left  operator  right
            Replace "left operator right" in the expression with temp

    DISPLAY the emitted Three-Address Code instructions
STOP""")

add_section_heading(doc, 7, "C Program")
add_body_text(doc, "File name: tac.c")
add_code_block(doc, tac_c)

add_section_heading(doc, 8, "Explanation of the Program")
add_body_text(doc,
    "The program keeps the expression being reduced in the character array expr[], one operand "
    "or operator per array slot (so, as stated in the problem, it supports single-character "
    "operands such as letters or digits). generateTAC() makes two left-to-right passes over "
    "expr[]: the first handles every '*' and '/', the second handles every remaining '+' and "
    "'-', so multiplication and division are always reduced before addition and subtraction. For "
    "each operator found, the operand immediately to its left and right are read, a new temporary "
    "name t<N> is generated, a TAC line \"tN = left op right\" is appended to tac[], and the "
    "matched operator and its two operands are collapsed back into a single slot of expr[] so "
    "that the same scan (restarted from i = 0 after every reduction) can find the next operator "
    "in the now-shorter expression. Because expr[] holds one character per operand, a temporary "
    "name like \"t1\" cannot be written back into a single slot as the two characters 't' and '1'; "
    "formatOperand() and the sentinel byte written back into expr[] (explained in the note below) "
    "solve this so that later references to a temporary are printed correctly. Once both passes "
    "finish, every accumulated line in tac[] is printed as the final Three-Address Code.")
add_body_text(doc,
    "Note on a correctness fix: in the version of this program transcribed from the lab handout, "
    "the line \"expr[i - 1] = temp[0];\" copies only the letter 't' back into the expression, "
    "discarding the digit — so a later reference to that temporary prints as a bare \"t\" instead "
    "of \"t1\". For the sample expression a+b*c, this made the program's real output read "
    "\"t2 = a + t\" rather than the handout's own expected \"t2 = a + t1\". The program above "
    "fixes this by writing the numeric value of tempCount itself (a non-printable byte 1-9, which "
    "can never appear in real input) into expr[i - 1] instead of a printable character, and by "
    "adding a small formatOperand() helper that prints such a byte as \"t\" followed by its digit "
    "and prints any other byte as itself — so a genuine single-digit numeric operand is never "
    "confused with a reference to a temporary. This keeps the original single-character-per-slot "
    "design and the stated 9-temporary limit, while producing the correct output shown below.")

add_section_heading(doc, 9, "Input File")
add_body_text(doc,
    "Not applicable — this program does not read from a file. It reads a single arithmetic "
    "expression interactively from standard input (the keyboard), as specified in the problem "
    "statement.")

add_section_heading(doc, 10, "Sample Input")
add_code_block(doc, "a+b*c")

add_section_heading(doc, 11, "Expected Output")
add_code_block(doc, out10)

add_section_heading(doc, 12, "Output Screenshot")
add_body_text(doc,
    "The screenshot below shows tac.c open in Visual Studio Code, with the integrated PowerShell "
    "terminal used to compile the program with gcc and run it on the sample expression.")
add_figure(doc, f"{BASE}/screenshots/ps_output_exercise10.png",
           "Fig 10.1: VS Code with integrated PowerShell terminal — compiling and running "
           "tac.exe on a+b*c, showing the generated Three-Address Code")

add_section_heading(doc, 13, "Source Code Screenshot")
add_figure(doc, f"{BASE}/screenshots/ps_vscode_tac_c.png",
           "Fig 10.2: tac.c opened in the VS Code editor")

add_section_heading(doc, 14, "Conclusion")
add_body_text(doc,
    "A C program for the basic generation of Three-Address Code from an arithmetic expression "
    "was implemented, compiled, and executed successfully. The generated intermediate "
    "instructions demonstrate how complex arithmetic expressions can be decomposed into simpler "
    "operations using temporary variables, correctly honouring operator precedence between "
    "multiplication/division and addition/subtraction.")

doc.add_page_break()

# =========================================================
# EXERCISE 11 — Code generation
# =========================================================
add_exercise_banner(doc, 11, "Implementation of Code Generation")

add_section_heading(doc, 1, "Exercise Number")
add_body_text(doc, "11")

add_section_heading(doc, 2, "Title")
add_body_text(doc, "Implementation of Code Generation")

add_section_heading(doc, 3, "Aim")
add_body_text(doc,
    "To implement a C program that performs code generation by converting Three-Address Code "
    "(TAC) into simple target assembly-like instructions using registers and arithmetic "
    "operations.")

add_section_heading(doc, 4, "Theory")
add_body_text(doc,
    "Code generation is the final phase of a compiler, in which an intermediate representation "
    "such as Three-Address Code is translated into instructions for a target machine. A simple "
    "code generator processes each TAC instruction independently and emits a short sequence of "
    "target instructions for it: operands are loaded into a register, the operation is performed "
    "on that register, and the register's final value is stored back into the destination "
    "variable. Although real code generators also perform register allocation across several "
    "instructions to minimise load/store traffic, this exercise demonstrates the core, "
    "instruction-at-a-time translation step using a single register, R0.")

add_section_heading(doc, 5, "Algorithm")
add_numbered_list(doc, [
    "Start.",
    "Read the number of Three-Address Code instructions.",
    "For each instruction, read the destination, operator, and operands.",
    "Identify whether the instruction is an assignment or an arithmetic operation.",
    "If the instruction is an assignment, generate a MOV instruction to copy the source operand "
    "into the destination.",
    "If the instruction is an arithmetic operation: load the first operand into a register using "
    "MOV, generate the appropriate arithmetic instruction (ADD, SUB, MUL or DIV) using the second "
    "operand, and store the result in the destination variable.",
    "Display the generated target code.",
    "Stop.",
])

add_section_heading(doc, 6, "Pseudocode")
add_code_block(doc,
"""START
    Read n, the number of TAC instructions
    FOR each of the n instructions
        READ one line of input
        IF line matches "dest = op1 operator op2" THEN
            EMIT "MOV R0, " op1
            EMIT  (operator == '+' -> "ADD"
                 | operator == '-' -> "SUB"
                 | operator == '*' -> "MUL"
                 | operator == '/' -> "DIV")  ", R0, " op2
            EMIT "MOV " dest ", R0"
        ELSE IF line matches "dest = op1" THEN
            EMIT "MOV R0, " op1
            EMIT "MOV " dest ", R0"
        ELSE
            EMIT "Invalid TAC instruction"
    DISPLAY all emitted target instructions
STOP""")

add_section_heading(doc, 7, "C Program")
add_body_text(doc, "File name: codegen.c")
add_code_block(doc, codegen_c)

add_section_heading(doc, 8, "Explanation of the Program")
add_body_text(doc,
    "For each of the n lines read, sscanf() first tries to match the four-field pattern "
    "\"%99s = %99s %c %99s\" (destination, first operand, operator character, second operand); a "
    "successful match of all four fields means the line is an arithmetic instruction such as "
    "\"t1 = a + b\". The program emits \"MOV R0, op1\" to load the first operand into the register, "
    "then a switch on the operator emits ADD, SUB, MUL or DIV against the second operand, and "
    "finally \"MOV dest, R0\" stores the register back into the destination. If the four-field "
    "match fails, a second sscanf() tries the simpler two-field pattern \"dest = op1\", which "
    "matches a plain copy such as \"x = t2\" and is translated as a MOV into R0 followed by a MOV "
    "out of R0; a line matching neither pattern is reported as an invalid instruction.")

add_section_heading(doc, 9, "Input File")
add_body_text(doc,
    "Not applicable — this program does not read from a file. It reads the number of "
    "instructions and then each instruction interactively from standard input (the keyboard), "
    "as specified in the problem statement.")

add_section_heading(doc, 10, "Sample Input")
add_code_block(doc, "3\nt1 = a + b\nt2 = t1 * c\nx = t2")

add_section_heading(doc, 11, "Expected Output")
add_code_block(doc, out11)

add_section_heading(doc, 12, "Output Screenshot")
add_body_text(doc,
    "The screenshot below shows codegen.c open in Visual Studio Code, with the integrated "
    "PowerShell terminal used to compile the program with gcc and run it on the sample TAC "
    "instructions.")
add_figure(doc, f"{BASE}/screenshots/ps_output_exercise11.png",
           "Fig 11.1: VS Code with integrated PowerShell terminal — compiling and running "
           "codegen.exe on the sample TAC, showing the generated target code")

add_section_heading(doc, 13, "Source Code Screenshot")
add_figure(doc, f"{BASE}/screenshots/ps_vscode_codegen_c.png",
           "Fig 11.2: codegen.c opened in the VS Code editor")

add_section_heading(doc, 14, "Conclusion")
add_body_text(doc,
    "A C program for the implementation of code generation was developed, compiled, and executed "
    "successfully. The program translates Three-Address Code instructions into simple target "
    "assembly-like instructions using register operations and data movement instructions, "
    "correctly handling both arithmetic instructions and simple assignments.")

doc.add_page_break()

# =========================================================
# EXERCISE 12 — Code optimization (constant folding)
# =========================================================
add_exercise_banner(doc, 12, "Implementation of Code Optimization (Constant Folding)")

add_section_heading(doc, 1, "Exercise Number")
add_body_text(doc, "12")

add_section_heading(doc, 2, "Title")
add_body_text(doc, "Implementation of Code Optimization Using Constant Folding")

add_section_heading(doc, 3, "Aim")
add_body_text(doc,
    "To implement a C program to perform code optimization using the constant folding "
    "technique, in which arithmetic expressions involving constant operands are evaluated at "
    "compile time and replaced with their computed results.")

add_section_heading(doc, 4, "Theory")
add_body_text(doc,
    "Constant folding is a classic compiler optimization that evaluates expressions whose "
    "operands are all known at compile time, replacing the expression with its already-computed "
    "value so that the computation is not repeated every time the program runs. Applied to "
    "Three-Address Code, constant folding scans each instruction of the form "
    "\"dest = op1 operator op2\"; if both op1 and op2 are literal integer constants, the "
    "instruction is replaced by \"dest = result\", where result is the value of op1 operator op2 "
    "computed once, during optimization, instead of on every execution. Instructions in which "
    "either operand is a variable or a temporary (and so is not known until run time) are left "
    "unchanged, since they cannot be folded.")

add_section_heading(doc, 5, "Algorithm")
add_numbered_list(doc, [
    "Start.",
    "Read the number of TAC instructions.",
    "Read each instruction in the form \"destination = operand1 operator operand2\" or "
    "\"destination = operand\".",
    "Check whether both operands of an arithmetic instruction are integer constants.",
    "If both operands are constants, evaluate the arithmetic expression and replace the "
    "original instruction with the computed constant assignment.",
    "Otherwise, retain the original instruction without modification.",
    "Display the optimized TAC instructions.",
    "Stop.",
])

add_section_heading(doc, 6, "Pseudocode")
add_code_block(doc,
"""START
    Read n, the number of TAC instructions
    FOR each of the n instructions
        READ one line of input
        IF line matches "dest = op1 operator op2" THEN
            IF isConstant(op1) AND isConstant(op2) THEN
                result <- evaluate(op1, operator, op2)
                EMIT dest " = " result
            ELSE
                EMIT the line unchanged
        ELSE IF line matches "dest = op1" THEN
            EMIT the line unchanged
        ELSE
            EMIT "Invalid instruction"
    DISPLAY all emitted optimized instructions
STOP""")

add_section_heading(doc, 7, "C Program")
add_body_text(doc, "File name: optimize.c")
add_code_block(doc, optimize_c)

add_section_heading(doc, 8, "Explanation of the Program")
add_body_text(doc,
    "isConstant() checks whether a token is a (possibly negative) integer literal by confirming "
    "every character after an optional leading '-' is a digit; it rejects variable names such as "
    "\"a\" or temporary names such as \"t1\", which contain letters. For each instruction, the "
    "same four-field sscanf() pattern used in Exercise 11 splits the line into destination, "
    "op1, operator and op2. If isConstant() accepts both operands, atoi() converts them to "
    "integers, the switch on operator computes the result directly (with a guard that leaves a "
    "division by zero unfolded rather than crashing), and \"dest = result\" is printed in place "
    "of the original instruction. If either operand is not a constant, the original line is "
    "printed unchanged, since its value cannot be known until the program actually runs.")

add_section_heading(doc, 9, "Input File")
add_body_text(doc,
    "Not applicable — this program does not read from a file. It reads the number of "
    "instructions and then each instruction interactively from standard input (the keyboard), "
    "as specified in the problem statement.")

add_section_heading(doc, 10, "Sample Input")
add_code_block(doc, "5\nt1 = 10 + 20\nt2 = 5 * 4\nt3 = a + 10\nt4 = 30 - 12\nt5 = t1 + t2")

add_section_heading(doc, 11, "Expected Output")
add_code_block(doc, out12)
add_body_text(doc,
    "t1 = 10 + 20 is replaced by t1 = 30; t2 = 5 * 4 is replaced by t2 = 20; t3 = a + 10 remains "
    "unchanged because a is a variable; t4 = 30 - 12 is replaced by t4 = 18; and t5 = t1 + t2 "
    "remains unchanged because its operands are temporary identifiers, not constants.")

add_section_heading(doc, 12, "Output Screenshot")
add_body_text(doc,
    "The screenshot below shows optimize.c open in Visual Studio Code, with the integrated "
    "PowerShell terminal used to compile the program with gcc and run it on the sample TAC "
    "instructions.")
add_figure(doc, f"{BASE}/screenshots/ps_output_exercise12.png",
           "Fig 12.1: VS Code with integrated PowerShell terminal — compiling and running "
           "optimize.exe on the sample TAC, showing the constant-folded output")

add_section_heading(doc, 13, "Source Code Screenshot")
add_figure(doc, f"{BASE}/screenshots/ps_vscode_optimize_c.png",
           "Fig 12.2: optimize.c opened in the VS Code editor")

add_section_heading(doc, 14, "Conclusion")
add_body_text(doc,
    "A C program implementing code optimization using the constant folding technique was "
    "developed, compiled, and executed successfully. Constant arithmetic expressions were "
    "evaluated at compile time and replaced with their computed values, while instructions "
    "involving variables or temporaries were correctly left unchanged, reducing unnecessary "
    "runtime computations.")


doc.save(f'{BASE}/Exercise_10_11_and_12.docx')
print("Exercise 10, 11 and 12 document saved successfully.")
