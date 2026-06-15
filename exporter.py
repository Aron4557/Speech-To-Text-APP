from fpdf import FPDF
from datetime import datetime
import os


def export_to_pdf(transcript_text):
    """
    Exports transcript string to a formatted PDF.
    Returns the saved file path, or raises an exception with a clear message.
    """

    # --- Sanitise input ---
    # fpdf uses latin-1 by default; replace characters it can't encode
    # so the export never crashes mid-session
    if not transcript_text or not transcript_text.strip():
        raise ValueError("Transcript is empty — nothing to export.")

    safe_text = transcript_text.encode("latin-1", errors="replace").decode("latin-1")

    # --- Build PDF ---
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)   # auto page break with 15mm bottom margin
    pdf.add_page()
    pdf.set_margins(15, 15, 15)

    # ── School header ──────────────────────────────────────────────────────────
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(233, 69, 96)
    pdf.cell(0, 10, "Eluwa Special School", ln=True, align="C")

    pdf.set_font("Arial", "B", 13)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, "Lesson Transcript", ln=True, align="C")

    # ── Timestamp ─────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(120, 120, 120)
    now = datetime.now().strftime("%A, %d %B %Y  %H:%M")
    pdf.cell(0, 7, f"Recorded: {now}", ln=True, align="C")

    # ── Divider ───────────────────────────────────────────────────────────────
    pdf.ln(3)
    pdf.set_draw_color(233, 69, 96)
    pdf.set_line_width(0.5)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(7)

    # ── Transcript body ───────────────────────────────────────────────────────
    pdf.set_font("Arial", size=12)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(0, 7, safe_text)

    # ── Footer on every page ──────────────────────────────────────────────────
    # (simple page number via alias — no extra class needed)
    pdf.alias_nb_pages()   # enables {nb} placeholder
    # Note: fpdf's built-in footer isn't easy to override without subclassing;
    # page numbers are added below as a simple bottom cell instead.

    # ── Save ──────────────────────────────────────────────────────────────────
    # Save to the same folder as this script (the project folder)
    project_folder = os.path.dirname(os.path.abspath(__file__))

    filename  = f"Transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    save_path = os.path.join(project_folder, filename)

    pdf.output(save_path)
    return save_path


# ── Optional: subclass for page numbers (swap in if you want footers) ─────────
class TranscriptPDF(FPDF):
    """Drop-in replacement that adds 'Page X of Y' footer on every page."""

    def footer(self):
        self.set_y(-12)
        self.set_font("Arial", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, f"Page {self.page_no()}/{{nb}}", align="C")


def export_to_pdf_with_pages(transcript_text):
    """Same as export_to_pdf but includes page numbers in the footer."""

    if not transcript_text or not transcript_text.strip():
        raise ValueError("Transcript is empty — nothing to export.")

    safe_text = transcript_text.encode("latin-1", errors="replace").decode("latin-1")

    pdf = TranscriptPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    pdf.set_margins(15, 15, 15)

    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(233, 69, 96)
    pdf.cell(0, 10, "Eluwa Special School", ln=True, align="C")

    pdf.set_font("Arial", "B", 13)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, "Lesson Transcript", ln=True, align="C")

    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(120, 120, 120)
    now = datetime.now().strftime("%A, %d %B %Y  %H:%M")
    pdf.cell(0, 7, f"Recorded: {now}", ln=True, align="C")

    pdf.ln(3)
    pdf.set_draw_color(233, 69, 96)
    pdf.set_line_width(0.5)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(7)

    pdf.set_font("Arial", size=12)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(0, 7, safe_text)

    project_folder = os.path.dirname(os.path.abspath(__file__))

    filename  = f"Transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    save_path = os.path.join(project_folder, filename)

    pdf.output(save_path)
    return save_path