from __future__ import annotations

import hashlib
import io
import os
import shutil
import subprocess
import tempfile
import warnings
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

APP_VERSION = "0.1.0"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "TIFF", "BMP"}
FORMAT_MIME = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
    "TIFF": "image/tiff",
    "BMP": "image/bmp",
}
EXIF_LABELS = {
    271: "camera_make",
    272: "camera_model",
    274: "orientation",
    306: "date_time",
    315: "artist",
    33432: "copyright",
    305: "software",
}
# GPS coordinates and other sensitive location details are deliberately not returned.
SENSITIVE_EXIF_TAGS = {34853}

app = FastAPI(
    title="TruthShield AI Image Evidence API",
    version=APP_VERSION,
    description="Evidence-only image inspection. This API does not classify media as real or fake.",
)

# Local development only. Restrict this list before exposing the API publicly.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "truthshield-image-api", "version": APP_VERSION}


def _read_exif(image: Image.Image) -> dict[str, Any]:
    observed: dict[str, Any] = {}
    gps_present = False
    try:
        exif = image.getexif()
        for tag_id, value in exif.items():
            if tag_id in SENSITIVE_EXIF_TAGS:
                gps_present = True
                continue
            label = EXIF_LABELS.get(tag_id)
            if label is None:
                continue
            if isinstance(value, bytes):
                value = value.decode("utf-8", errors="replace")
            observed[label] = str(value)[:300]
    except (AttributeError, OSError, ValueError):
        observed["exif_read_note"] = "EXIF metadata could not be fully read."
    if gps_present:
        observed["gps_location_data"] = "present_redacted"
    return observed


def _inspect_c2pa(path: str) -> dict[str, Any]:
    """Run the optional C2PA CLI without treating its output as a truth verdict."""
    executable = shutil.which("c2pa")
    if not executable:
        return {
            "status": "not_checked",
            "tool_available": False,
            "interpretation": "C2PA Content Credentials were not inspected because the optional c2pa CLI is not installed.",
        }
    try:
        result = subprocess.run(
            [executable, "info", path],
            capture_output=True,
            text=True,
            timeout=12,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "tool_timeout", "tool_available": True}
    except OSError:
        return {"status": "tool_error", "tool_available": True}

    output = (result.stdout or result.stderr or "").strip()
    if result.returncode != 0:
        return {
            "status": "inspection_error",
            "tool_available": True,
            "exit_code": result.returncode,
            "message": output[:1200],
        }
    return {
        "status": "tool_output_returned",
        "tool_available": True,
        "exit_code": 0,
        "tool_output": output[:4000],
        "interpretation": "The C2PA tool returned information. Review its manifest and validation details; this response does not independently certify authenticity.",
    }


@app.post("/api/v1/images/analyze")
async def analyze_image(file: UploadFile = File(...)) -> dict[str, Any]:
    """Validate an uploaded image and report limited, directly observed evidence."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required.")

    content = await file.read(MAX_IMAGE_BYTES + 1)
    await file.close()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds the 10 MB upload limit.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(content))
            image_format = image.format
            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(status_code=415, detail="This image format is not supported.")
            width, height = image.size
            if width < 1 or height < 1 or width * height > 40_000_000:
                raise HTTPException(status_code=400, detail="Image dimensions are invalid or exceed the 40 megapixel limit.")
            image.verify()

        # Re-open after verify: Pillow verify() invalidates the original image object.
        image = Image.open(io.BytesIO(content))
        exif = _read_exif(image)
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(status_code=400, detail="The file is not a valid, safely readable image.")

    suffix = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "TIFF": ".tiff", "BMP": ".bmp"}[image_format]
    c2pa_result: dict[str, Any]
    with tempfile.NamedTemporaryFile(prefix="truthshield-", suffix=suffix, delete=True) as temp:
        temp.write(content)
        temp.flush()
        c2pa_result = _inspect_c2pa(temp.name)

    observations = {
        "detected_format": image_format,
        "mime_type": FORMAT_MIME[image_format],
        "file_size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
        "width_pixels": width,
        "height_pixels": height,
        "exif": exif,
    }
    return {
        "product": "TruthShield AI",
        "report_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "file": {"submitted_name": os.path.basename(file.filename), "received_content_type": file.content_type},
        "observations": observations,
        "provenance": {"c2pa": c2pa_result},
        "interpretation": [
            "The server decoded the file as an image and recorded the technical properties shown above.",
            "EXIF metadata can be missing, edited, stripped or copied; it does not prove who created an image or when it was created.",
            "SHA-256 identifies the exact uploaded bytes; matching hashes indicate byte-for-byte equality, not image authenticity.",
        ],
        "confidence": {
            "image_decode": "high",
            "exif_presence": "high",
            "authenticity_verdict": "not_assessed",
        },
        "limitations": [
            "No AI-generated-image detector is integrated.",
            "No real/fake verdict is produced.",
            "Metadata alone cannot establish authenticity.",
            "A SHA-256 hash changes if any file byte changes and does not prove who created the image.",
            "GPS EXIF values are intentionally redacted for privacy.",
            "C2PA status depends on the optional CLI; tool output is not an independent authenticity guarantee.",
        ],
    }
}