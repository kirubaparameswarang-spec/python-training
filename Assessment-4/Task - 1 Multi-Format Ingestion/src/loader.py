from pathlib import Path
import io

import pymupdf
import pytesseract
from PIL import Image
from docx import Document
from openpyxl import load_workbook
from bs4 import BeautifulSoup


# Configure Tesseract OCR on Windows
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def load_document(path):
    """
    Load PDF, DOCX, Excel or HTML documents.

    Returns a list of dictionaries containing:
    text, source, page_or_section.
    """

    path = Path(path)
    extension = path.suffix.lower()
    source = path.name
    documents = []

    # PDF processing with OCR fallback
    if extension == ".pdf":
        pdf = pymupdf.open(path)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text().strip()

            # OCR fallback for scanned pages
            if not text:
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
                image_bytes = pixmap.tobytes("png")
                image = Image.open(io.BytesIO(image_bytes))

                text = pytesseract.image_to_string(image).strip()

                if text:
                    print(f"OCR applied: {source}, page {page_number}")

            if text:
                documents.append(
                    {
                        "text": text,
                        "source": source,
                        "page_or_section": f"Page {page_number}",
                    }
                )

        pdf.close()

    # DOCX processing
    elif extension == ".docx":
        document = Document(path)

        current_section = "General"

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                current_section = text
            else:
                documents.append(
                    {"text": text, "source": source, "page_or_section": current_section}
                )

        # Extract Word tables
        for table_number, table in enumerate(document.tables, start=1):
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)

                if row_text.strip():
                    documents.append(
                        {
                            "text": row_text,
                            "source": source,
                            "page_or_section": f"Table {table_number}",
                        }
                    )

    # Excel processing
    elif extension in [".xlsx", ".xlsm"]:
        workbook = load_workbook(path, data_only=True, read_only=True)

        for sheet in workbook.worksheets:
            rows = list(sheet.iter_rows(values_only=True))

            if not rows:
                continue

            headers = [str(value) if value is not None else "" for value in rows[0]]

            for row_number, row in enumerate(rows[1:], start=2):
                values = []

                for header, value in zip(headers, row):
                    if value is not None:
                        values.append(f"{header}: {value}")

                if values:
                    documents.append(
                        {
                            "text": " | ".join(values),
                            "source": source,
                            "page_or_section": (
                                f"Sheet {sheet.title}, Row {row_number}"
                            ),
                        }
                    )

        workbook.close()

    # HTML processing
    elif extension in [".html", ".htm"]:
        html_content = path.read_text(encoding="utf-8", errors="ignore")

        soup = BeautifulSoup(html_content, "html.parser")

        for element in soup.find_all(["h1", "h2", "h3", "p", "li"]):
            text = element.get_text(" ", strip=True)

            if text:
                documents.append(
                    {"text": text, "source": source, "page_or_section": element.name}
                )

    else:
        raise ValueError(f"Unsupported document format: {extension}")

    return documents


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent.parent / "data"

    for filename in [
        "hr_policy.pdf",
        "safety_policy.pdf",
        "employee_handbook.docx",
        "leave_records.xlsx",
    ]:
        file_path = data_dir / filename

        print(f"\nProcessing: {filename}")

        items = load_document(file_path)

        print("Extracted items:", len(items))

        for item in items[:2]:
            print(item)
