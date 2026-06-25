import io
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import LOGO_PATH, LOGO_SVG_PATH
from ui.components import get_logo_src


def export_dataframe_excel(df: pd.DataFrame, sheet_name: str = "Report") -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return output.getvalue()


def export_dataframe_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def export_dataframe_pdf(
    df: pd.DataFrame,
    title: str = "CAP AI Report",
    subtitle: str = "",
    landscape_mode: bool = False,
) -> bytes:
    buffer = io.BytesIO()
    pagesize = landscape(A4) if landscape_mode else A4
    doc = SimpleDocTemplate(buffer, pagesize=pagesize, topMargin=0.75 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1a3a6b"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "CustomSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=12,
    )

    elements = []

    logo_path = LOGO_PATH if LOGO_PATH.exists() else (LOGO_SVG_PATH if LOGO_SVG_PATH.exists() else None)
    if logo_path and logo_path.suffix.lower() == ".png":
        try:
            elements.append(Image(str(logo_path), width=1.2 * inch, height=1.2 * inch))
            elements.append(Spacer(1, 0.1 * inch))
        except Exception:
            pass

    elements.append(Paragraph(title, title_style))
    if subtitle:
        elements.append(Paragraph(subtitle, subtitle_style))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", subtitle_style))
    elements.append(Spacer(1, 0.2 * inch))

    if df.empty:
        elements.append(Paragraph("No data available.", styles["Normal"]))
    else:
        display_df = df.head(500)
        table_data = [list(display_df.columns)] + display_df.astype(str).values.tolist()
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a6b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(table)

    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph("CAP AI — Student Management System", subtitle_style))

    doc.build(elements)
    return buffer.getvalue()


def validate_student_import(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    errors = []
    required = ["student_id", "admission_number", "full_name"]
    for col in required:
        if col not in df.columns:
            errors.append(f"Missing required column: {col}")
    if errors:
        return df, errors

    if df["student_id"].duplicated().any():
        dupes = df[df["student_id"].duplicated()]["student_id"].tolist()
        errors.append(f"Duplicate student_id values: {dupes[:5]}")

    if df["full_name"].isna().any():
        errors.append("Some rows have empty full_name values")

    return df, errors
