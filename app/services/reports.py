import csv
from io import BytesIO, StringIO

from app.services.documents import generate_text_pdf


def rows_to_csv(rows, headers):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    for row in rows:
        writer.writerow({header: row.get(header, "") for header in headers})
    return output.getvalue()


def rows_to_excel_compatible_csv(rows, headers):
    data = rows_to_csv(rows, headers).encode("utf-8-sig")
    stream = BytesIO(data)
    stream.seek(0)
    return stream


def rows_to_pdf(title, rows, headers):
    lines = [", ".join(str(row.get(header, "")) for header in headers) for row in rows]
    return generate_text_pdf(title, lines or ["No records found."])
