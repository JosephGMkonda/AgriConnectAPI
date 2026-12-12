from io import BytesIO
from PIL import Image
from supabase import create_client
from storage3.exceptions import StorageApiError
from django.conf import settings

supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)

def upload_profile_avatar(file):
    """
    Uploads and compresses a user avatar image to Supabase storage.
    Returns: file_url (public URL), file_size
    """
    bucket = "user-avatars"
    folder = "avatars"
    import uuid
    original_name = (getattr(file, "name", None) or "avatar.jpg").split("/")[-1].split("\\")[-1]
    base_name = ".".join(original_name.split(".")[:-1]) or "avatar"
    safe_name = "".join(ch for ch in base_name if ch.isalnum() or ch in ("-", "_"))[:40] or "avatar"
    file_name = f"{folder}/{safe_name}-{uuid.uuid4().hex[:8]}.jpg"

    file.seek(0)
    file_content = file.read()

    img = Image.open(BytesIO(file_content))
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")
    buffer = BytesIO()
    img.save(buffer, format="JPEG", optimize=True, quality=90)
    compressed_content = buffer.getvalue()
    file_size = len(compressed_content)

    try:
        supabase.storage.from_(bucket).upload(
            file_name,
            compressed_content,
            {"upsert": "true", "content-type": "image/jpeg"},
        )
    except StorageApiError as e:
        raise Exception(f"Avatar upload failed: {getattr(e, 'message', str(e))}")

    file_url = supabase.storage.from_(bucket).get_public_url(file_name)
    if isinstance(file_url, str):
        file_url = file_url.rstrip("?")

    return file_url, file_size
