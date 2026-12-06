# TruthShield AI

**Universal Digital Authenticity & Fake Media Detection Platform**

TruthShield AI is being developed as an evidence-first workspace to help people examine digital images, videos, audio and online claims. Its goal is to make authenticity checks more transparent by showing what was inspected, what evidence was observed, how findings should be interpreted, and what remains uncertain.

 > **Current status:** Stage 2 image-evidence API foundation added. The backend validates supported image formats, extracts selected EXIF fields and optionally calls the C2PA CLI when installed. The browser UI is still a prototype and is not yet connected to this API. No AI image detector or real/fake verdict is implemented.

## Product principles

- Evidence before conclusions.
- Observations are kept separate from interpretations.
- Confidence and limitations are disclosed.
- A detector score is never treated as proof by itself.
- Privacy and secure file handling are designed in from the beginning.
- Free and open-source tools are preferred where practical.

## Current features

- Responsive landing page and mobile navigation.
- Overview of planned image, video, audio and claim-verification capabilities.
- Prototype file picker that displays the selected filename and size (not yet connected to the API).
- FastAPI image evidence endpoint with decoded-format validation and upload limits.
- Selected EXIF extraction with GPS values redacted.
- Optional C2PA CLI inspection attempt with explicit unavailable/error states.
- API tests and image report semantics documentation.
- Staged development roadmap.

## Project structure

```text
truthshield-ai/
├── backend/\n│   ├── app/\n│   │   └── main.py\n│   ├── tests/\n│   │   └── test_images.py\n│   ├── requirements.txt\n│   └── README.md\n├── backend/
│   ├── app/
│   │   └── main.py
│   ├── tests/
│   │   └── test_images.py
│   ├── requirements.txt
│   └── README.md
├── assets/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── docs/
│   └── ROADMAP.md
├── index.html
├── .gitignore
└── LICENSE
```

## Run locally

No build tools are required for the current frontend prototype.

1. Download or clone this repository.
2. Open `index.html` in a modern browser.
3. For local development, you may also serve the folder with a simple static web server.

## Planned technology direction

- **Frontend:** HTML, CSS and JavaScript for the initial prototype.
- **API:** Python and FastAPI.
- **Image/video processing:** Pillow, OpenCV and FFmpeg where appropriate.
- **Audio analysis:** signal-processing libraries and evaluated models.
- **Provenance:** C2PA Content Credentials where supported.
- **Data:** PostgreSQL / Supabase when persistence is introduced.

Technology choices will be validated during implementation. No detection model is integrated; the API explicitly reports authenticity as not assessed.

## Development roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md) for the staged plan.

## Security and privacy

Never commit API keys, passwords, private media or personal data. The future backend must validate file contents, enforce upload limits, use safe temporary storage and clearly explain retention. The browser prototype is not connected to the API. The API accepts files only when run by a developer; do not deploy it publicly without the additional controls listed in `backend/README.md`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
