# Image Evidence MVP — Report Semantics

The Stage 2 API returns four distinct categories:

1. **Observations** — values directly read by the server, such as decoded format, byte size, dimensions and selected EXIF tags.
2. **Provenance** — C2PA tool availability and raw tool output status. Absence of credentials is not proof of manipulation.
3. **Interpretation** — cautious explanations of what the observations can and cannot imply.
4. **Confidence and limitations** — confidence in narrow technical operations, never a confidence score for image authenticity.

## Important boundaries

- EXIF fields are editable and can be stripped or copied.
- GPS coordinates are sensitive and are redacted.
- A valid image decode only means the file could be decoded by the image library.
- C2PA credentials, when present, require validation of their signatures, trust chain, manifest and claim context. A CLI output is not by itself a blanket guarantee that the depicted scene is true.
- There is no AI image detector in this MVP. The API must return `authenticity_verdict: not_assessed`.

## Supported input

JPEG, PNG, WEBP, TIFF and BMP; maximum 10 MB and 40 megapixels. The server identifies format from decoded file content rather than trusting the submitted filename or MIME header.
