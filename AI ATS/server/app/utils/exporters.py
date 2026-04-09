from io import StringIO, BytesIO
from typing import List, Dict
from fastapi import Response
import csv
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def export_csv(rows: List[Dict[str, str]], filename: str):
    if not rows:
        rows = []
    headers = list(rows[0].keys()) if rows else []
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=headers)
    writer.writeheader()
    for r in rows:
        writer.writerow(r)
    data = buf.getvalue().encode("utf-8")
    return Response(content=data, media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="{filename}.csv"'})

def export_xlsx(rows: List[Dict[str, str]], filename: str):
    wb = Workbook()
    ws = wb.active
    if rows:
        headers = list(rows[0].keys())
        ws.append(headers)
        for r in rows:
            ws.append([r.get(h, "") for h in headers])
    out = BytesIO()
    wb.save(out)
    return Response(content=out.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": f'attachment; filename="{filename}.xlsx"'})

def export_pdf(rows: List[Dict[str, str]], filename: str):
    out = BytesIO()
    c = canvas.Canvas(out, pagesize=A4)
    width, height = A4
    y = height - 50
    headers = list(rows[0].keys()) if rows else []
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Report")
    y -= 20
    c.setFont("Helvetica", 10)
    if headers:
        c.drawString(50, y, " | ".join(headers))
        y -= 15
    for r in rows:
        line = " | ".join(str(r.get(h, "")) for h in headers)
        c.drawString(50, y, line[:120])
        y -= 12
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()
    return Response(content=out.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{filename}.pdf"'})
