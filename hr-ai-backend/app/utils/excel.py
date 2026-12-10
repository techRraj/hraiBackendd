from io import BytesIO
from typing import Iterable, Sequence
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from fastapi.responses import StreamingResponse


HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(color="FFFFFF", bold=True)
HEADER_ALIGN = Alignment(horizontal="left", vertical="center")


def to_excel(
    filename: str,
    sheet_name: str,
    headers: Sequence[str],
    rows: Iterable[Sequence],
) -> StreamingResponse:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name[:31] or "Sheet1"

    ws.append(list(headers))
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = HEADER_ALIGN

    for row in rows:
        ws.append(["—" if v is None else v for v in row])

    for i, header in enumerate(headers, start=1):
        max_len = max(
            [len(str(header))] + [len(str(r[i - 1] or "")) for r in ws.iter_rows(min_row=2, values_only=True)]
        )
        ws.column_dimensions[get_column_letter(i)].width = min(max_len + 3, 40)

    ws.freeze_panes = "A2"

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )