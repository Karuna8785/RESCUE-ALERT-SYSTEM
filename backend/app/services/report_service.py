import csv
import io
from typing import List

from fpdf import FPDF

from app.models.emergency import EmergencyEvent


def export_emergencies_csv(events: List[EmergencyEvent]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "ID",
            "User",
            "Email",
            "Event Type",
            "Severity",
            "Status",
            "Confidence (%)",
            "False Positive",
            "Latitude",
            "Longitude",
            "Created At (UTC)",
            "Notes",
        ]
    )
    for ev in events:
        loc = ev.locations[-1] if ev.locations else None
        writer.writerow(
            [
                ev.id,
                ev.user.full_name if ev.user else "",
                ev.user.email if ev.user else "",
                ev.event_type,
                ev.severity,
                ev.status,
                f"{ev.confidence_score * 100:.1f}",
                "Yes" if ev.is_false_positive else "No",
                f"{loc.latitude:.5f}" if loc else "",
                f"{loc.longitude:.5f}" if loc else "",
                ev.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                ev.notes,
            ]
        )
    return buffer.getvalue()


def export_emergencies_pdf(events: List[EmergencyEvent], title: str = "AegisPulse Emergency Incident Report") -> bytes:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header bar in Burgundy (#50121F)
    pdf.set_fill_color(80, 18, 31)
    pdf.rect(0, 0, 297, 22, style="F")
    pdf.set_text_color(244, 236, 223)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_xy(10, 6)
    pdf.cell(0, 10, title, ln=True)

    pdf.set_text_color(48, 28, 32)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(10, 26)
    pdf.cell(0, 6, f"Total Matching Incidents: {len(events)}", ln=True)
    pdf.ln(2)

    headers = ["ID", "User", "Type", "Severity", "Status", "Confidence", "Coordinates", "Timestamp (UTC)"]
    widths = [14, 44, 38, 24, 38, 24, 48, 46]

    pdf.set_fill_color(189, 150, 161)
    pdf.set_text_color(48, 28, 32)
    pdf.set_font("Helvetica", "B", 9)
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1, fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 8)
    for ev in events[:200]:
        loc = ev.locations[-1] if ev.locations else None
        coords = f"{loc.latitude:.4f}, {loc.longitude:.4f}" if loc else "N/A"
        row = [
            str(ev.id),
            (ev.user.full_name if ev.user else "Unknown")[:24],
            ev.event_type.replace("_", " ").title()[:22],
            ev.severity.upper(),
            ev.status.replace("_", " ").title()[:22],
            f"{ev.confidence_score * 100:.1f}%",
            coords,
            ev.created_at.strftime("%Y-%m-%d %H:%M"),
        ]
        for val, w in zip(row, widths):
            pdf.cell(w, 7, val, border=1)
        pdf.ln()

    output = pdf.output(dest="S")
    if isinstance(output, (bytes, bytearray)):
        return bytes(output)
    return output.encode("latin-1")
