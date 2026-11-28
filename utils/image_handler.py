import os
import uuid
from PIL import Image
from flask import current_app
from werkzeug.utils import secure_filename


def is_allowed_file(filename: str, allowed_set: set) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_set


def save_uploaded_image(file_storage, subfolder: str = "products", max_size=(900, 900)) -> str | None:
    """Validate, resize, and save an uploaded image inside static/uploads/<subfolder>."""
    if not file_storage or not file_storage.filename:
        return None

    allowed = current_app.config["ALLOWED_IMAGE_EXTENSIONS"]
    if not is_allowed_file(file_storage.filename, allowed):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    target_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(target_dir, exist_ok=True)
    save_path = os.path.join(target_dir, unique_name)

    img = Image.open(file_storage)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.thumbnail(max_size)
    img.save(save_path, quality=88, optimize=True)

    return f"uploads/{subfolder}/{unique_name}"


def save_private_document(file_storage) -> str | None:
    """Save seller/delivery KYC verification files in non-public uploads_private folder."""
    if not file_storage or not file_storage.filename:
        return None

    allowed = current_app.config["ALLOWED_DOC_EXTENSIONS"]
    if not is_allowed_file(file_storage.filename, allowed):
        return None

    safe_orig = secure_filename(file_storage.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_orig}"
    target_dir = current_app.config["PRIVATE_DOCUMENT_FOLDER"]
    os.makedirs(target_dir, exist_ok=True)
    save_path = os.path.join(target_dir, unique_name)
    file_storage.save(save_path)
    return unique_name
