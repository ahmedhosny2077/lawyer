import mimetypes
import os


def guess_file_type(filename: str, content_type: str | None = None) -> str:
    """يستنتج نوع الملف من الامتداد أو رأس MIME."""
    if content_type and content_type != 'application/octet-stream':
        return content_type.split(';')[0].strip().lower()
    guessed, _ = mimetypes.guess_type(filename)
    if guessed:
        return guessed
    ext = os.path.splitext(filename)[1].lower().lstrip('.')
    return ext or 'unknown'


def normalize_tags(tags) -> list:
    """يحوّل tags إلى قائمة نصوص نظيفة."""
    if tags is None:
        return []
    if isinstance(tags, dict):
        return [str(k) for k in tags.keys()]
    if isinstance(tags, (list, tuple)):
        return [str(t).strip() for t in tags if str(t).strip()]
    return []
