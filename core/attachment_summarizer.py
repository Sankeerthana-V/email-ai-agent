from pypdf import PdfReader


def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        text = file.read()

    return text


def extract_text_from_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def extract_attachment_text(file_path):
    if file_path.lower().endswith(".txt"):
        return extract_text_from_txt(file_path)

    elif file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)

    else:
        return ""