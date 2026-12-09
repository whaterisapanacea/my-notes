from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill("solid", fgColor="2F5B8F")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(size=14, bold=True, color="2F5B8F")
CENTER = Alignment(horizontal="center", vertical="center")
LEFT = Alignment(horizontal="left", vertical="center")
ZEBRA = PatternFill("solid", fgColor="F4F7FA")


def new_book(title, sheet_name):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.merge_cells(start_row=1, start_column=1,
                   end_row=1, end_column=1)
    return wb, ws


def write_title(ws, title, col_count):
    ws.cell(row=1, column=1, value=title).font = TITLE_FONT
    ws.cell(row=1, column=1).alignment = LEFT
    ws.merge_cells(start_row=1, start_column=1,
                   end_row=1, end_column=col_count)
    ws.row_dimensions[1].height = 26


def write_header(ws, headers, row=2):
    for col, name in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col, value=name)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = CENTER
        cell.border = BORDER
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def write_rows(ws, rows, start_row, aligns=None):
    for r, item in enumerate(rows):
        row = start_row + r
        for c in range(1, len(item) + 1):
            cell = ws.cell(row=row, column=c, value=item[c - 1])
            cell.border = BORDER
            cell.alignment = (aligns[c - 1] if aligns and
                              aligns[c - 1] in ("center", "left")
                              else LEFT)
            if r % 2 == 1:
                cell.fill = ZEBRA


def write_footer(ws, row, texts):
    # 表尾备注，比如数据来源、统计口径
    for c, text in enumerate(texts, start=1):
        cell = ws.cell(row=row, column=c, value=text)
        cell.font = Font(size=9, color="808080")
        cell.alignment = LEFT


def set_widths(ws, widths):
    for col, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = width


def save_bytes(wb):
    import io
    bio = io.BytesIO()
    wb.save(bio)
    return bio.getvalue()
