import hashlib
import io

from fastapi.testclient import TestClient
from PIL import Image

from backend.app.main import app

client = TestClient(app)


def make_image(image_format="PNG", exif=None):
    image = Image.new("RGB", (24, 16), color=(30, 90, 140))
    output = io.BytesIO()
    image.save(output, format=image_format, exif=exif or b"")
    return output.getvalue()


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_valid_png_returns_observations_not_verdict():
    image_bytes = make_image()
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("sample.png", image_bytes, "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["observations"]["detected_format"] == "PNG"
    assert body["observations"]["width_pixels"] == 24
    assert body["observations"]["height_pixels"] == 16
    assert body["observations"]["sha256"] == hashlib.sha256(image_bytes).hexdigest()
    assert body["confidence"]["authenticity_verdict"] == "not_assessed"
    assert any("No AI-generated-image detector" in item for item in body["limitations"])
    assert any("SHA-256" in item for item in body["limitations"])


def test_sha256_is_reproducible_for_identical_uploaded_bytes():
    image_bytes = make_image()
    first = client.post(
        "/api/v1/images/analyze",
        files={"file": ("first.png", image_bytes, "image/png")},
    )
    second = client.post(
        "/api/v1/images/analyze",
        files={"file": ("second.png", image_bytes, "image/png")},
    )
    assert first.status_code == second.status_code == 200
    assert first.json()["observations"]["sha256"] == second.json()["observations"]["sha256"]


def test_frontend_origin_can_call_image_api():
    response = client.options(
        "/api/v1/images/analyze",
        headers={
            "Origin": "http://localhost:5500",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5500"


def test_mime_header_does_not_override_real_file_type():
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("not-really.jpg", make_image("PNG"), "image/jpeg")},
    )
    assert response.status_code == 200
    assert response.json()["observations"]["detected_format"] == "PNG"


def test_rejects_non_image_payload():
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("notes.txt", b"this is not an image", "text/plain")},
    )
    assert response.status_code == 400


def test_rejects_unsupported_image_format():
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("sample.gif", make_image("GIF"), "image/gif")},
    )
    assert response.status_code == 415


def test_rejects_empty_file():
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert response.status_code == 400


def test_rejects_file_over_limit():
    oversized = b"x" * (10 * 1024 * 1024 + 1)
    response = client.post(
        "/api/v1/images/analyze",
        files={"file": ("large.png", oversized, "image/png")},
    )
    assert response.status_code == 413
