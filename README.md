# TruthShield AI

**Universal Digital Authenticity & Fake Media Detection Platform**

TruthShield AI is an evidence-first workspace for examining digital media. It separates observed technical evidence from interpretation, confidence and limitations.

> **Current status:** The browser image picker now calls the Stage 2 image-evidence API and renders its report. The API validates supported image formats, extracts selected EXIF fields and optionally calls the C2PA CLI when installed. No AI image detector or real/fake verdict is implemented.

## Product principles

- Evidence before conclusions.
- Observations are kept separate from interpretations.
- Confidence and limitations are disclosed.
- A detector score is never treated as proof by itself.
- Privacy and secure file handling are designed in from the beginning.
- Free and open-source tools are preferred where practical.

## Current features

- Responsive landing page and mobile navigation.
- Image-only file picker with a 10 MB client-side size check.
- Browser-to-FastAPI upload using multipart form data.
- Structured report for image properties, selected EXIF, C2PA status, interpretation, confidence and limitations.
- FastAPI image validation, upload limits and GPS EXIF redaction.
- Optional C2PA CLI inspection attempt with explicit unavailable/error states.
- Python API tests and JavaScript syntax check in GitHub Actions.

## Project structure

```text
truthshield-ai/
├── backend/
│   ├── app/main.py
│   ├── tests/test_images.py
│   ├── requirements.txt
│   └── README.md
├── assets/
│   ├── css/style.css
│   └── js/app.js
├── docs/ROADMAP.md
├── index.html
└── .github/workflows/python-tests.yml
```

## Run locally

Use two terminals from the repository root.

**Terminal 1 — start the API:**

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload
```

**Terminal 2 — serve the frontend:**

```bash
python -m http.server 5500
```

Open http://localhost:5500. The frontend sends images to http://127.0.0.1:8000 by default. Change the `truthshield-api-base` meta tag in `index.html` if your local API uses a different address.

The API allows the two local frontend origins on port 5500 for development. Do not expose this configuration publicly without replacing it with your exact trusted frontend origin and adding authentication, rate limiting and deployment-level upload controls.

## Report interpretation

The report contains technical observations only. EXIF can be missing, altered or copied. C2PA information is shown only when the optional CLI returns data; missing credentials do not prove manipulation, and a manifest does not by itself prove the depicted scene is true. The API explicitly reports authenticity as not assessed.

## Development roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md).

## Security and privacy

Never commit API keys, passwords, private media or personal data. The API validates decoded image content, enforces a 10 MB upload limit and redacts GPS values from returned EXIF. The current API is a development prototype; do not deploy it publicly without additional security controls. Uploaded bytes are processed in memory and a temporary file is used only for the optional C2PA CLI attempt.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
