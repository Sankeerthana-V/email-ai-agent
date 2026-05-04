from fpdf import FPDF


def limit_words(text, max_words=500):
    words = text.split()

    if len(words) > max_words:
        return " ".join(words[:max_words])

    return text


def generate_pdf_report(summary, output_path="email_report.pdf"):
    summary = limit_words(summary, 500)

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Email and Attachment Report", ln=True)

    pdf.ln(5)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 8, summary)

    pdf.output(output_path)

    return output_path