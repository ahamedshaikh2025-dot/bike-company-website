from pathlib import Path
from uuid import uuid4

from PIL import Image
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "gif", "mp4", "webm"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file_storage, upload_root, subfolder):
    if not file_storage or not allowed_file(file_storage.filename):
        return None

    target_dir = Path(upload_root) / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)

    original = secure_filename(file_storage.filename)
    ext = original.rsplit(".", 1)[1].lower()
    filename = f"{uuid4().hex}.{ext}"
    path = target_dir / filename
    file_storage.save(path)

    if ext in {"jpg", "jpeg", "png", "webp"}:
        optimize_image(path)

    return f"/static/uploads/{subfolder}/{filename}"


def optimize_image(path):
    with Image.open(path) as image:
        image.thumbnail((1800, 1400))
        if image.mode in ("RGBA", "P"):
            image = image.convert("RGB")
        image.save(path, optimize=True, quality=82)
