from io import BytesIO


def generate_text_pdf(title, lines):
    buffer = BytesIO()
    body = [f"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj"]
    text = "\\n".join([title, *lines]).replace("(", "[").replace(")", "]")
    stream = f"BT /F1 14 Tf 72 740 Td ({text}) Tj ET"
    body.append("2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj")
    body.append(
        "3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 4 0 R>>>>/Contents 5 0 R>>endobj"
    )
    body.append("4 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj")
    body.append(f"5 0 obj<</Length {len(stream)}>>stream\n{stream}\nendstream endobj")
    payload = "\n".join(body).encode("latin-1", "ignore")
    buffer.write(payload + b"\ntrailer<</Root 1 0 R>>\n%%EOF")
    buffer.seek(0)
    return buffer
