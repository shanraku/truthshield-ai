# TruthShield AI — Image Evidence API

This is the first backend slice for Stage 2. It validates image bytes, extracts a small allowlist of EXIF fields, redacts GPS coordinates, and returns an evidence report.

**It does not detect AI-generated images and does not decide whether an image is real or fake.**

## Requirements

- Python 3.10+
- pip

## Run on a computer

From the repository root:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload
```

Open the interactive API page at http://127.0.0.1:8000/docs.

## Test

From the repository root:

```bash
pip install -r backend/requirements.txt
pytest backend/tests -q
```

## Endpoint

`POST /api/v1/images/analyze` — multipart form field name: `file`.

Supported decoded formats: JPEG, PNG, WEBP, TIFF and BMP.

Limits: 10 MB per file and 40 megapixels. The backend checks the decoded image format instead of trusting the filename or browser MIME header. Uploaded content is held in memory for this small MVP; if the optional C2PA CLI is available, a temporary file is created and automatically deleted.

## C2PA

If the official `c2pa` command-line tool is installed and available on PATH, the API attempts `c2pa info <temporary-file>` with a timeout. Otherwise the report explicitly says that C2PA was not checked. A returned CLI output is evidence to review, not an authenticity verdict. Confirm the CLI installation and output against the official C2PA tool documentation for your operating system.

## Privacy and deployment warnings

- GPS EXIF coordinates are never returned; only their presence is indicated.
- Do not expose this development API publicly as-is. Add authentication, rate limiting, request-size enforcement at the reverse proxy, malware/resource controls, and a restrictive CORS origin list before deployment.
- The current implementation reads up to the configured limit into memory. A production service should enforce limits at the server/proxy boundary as well.
- No API keys or third-party paid services are required.
