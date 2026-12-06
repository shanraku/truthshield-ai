# TruthShield AI — Development Roadmap

## Product standard
TruthShield AI must report observable evidence separately from interpretation. It must never present a simulated result or a detector score as proof that media is real or fake. Every analysis should disclose method, confidence, uncertainty and limitations.

## Stage 1 — Frontend foundation
- [x] Responsive landing page and navigation
- [x] Multi-format file selection interface (prototype only)
- [x] Explain evidence-first product principles
- [ ] Review layout on mobile and desktop

## Stage 2 — Image evidence MVP
- [x] Validate decoded image type and enforce a 10 MB / 40 megapixel limit in the API
- [x] Extract selected EXIF metadata and redact GPS coordinates
- [x] Add optional C2PA CLI inspection attempt with explicit not-checked/error states
- [ ] Validate C2PA signatures, manifests and trust chain independently
- [ ] Add a validated detector only after selecting and evaluating a suitable model
- [x] Produce a report separating observations, interpretation, confidence and limitations

## Stage 3 — Video examination
- [ ] Safe video ingestion and duration limits
- [ ] Frame extraction with timestamps
- [ ] Frame-level and temporal evidence reporting

## Stage 4 — Audio examination
- [ ] Audio validation and metadata
- [ ] Signal-level inspection
- [ ] Evaluate synthetic-speech detection models with documented limitations

## Stage 5 — News and claim verification
- [ ] Extract claim and source references
- [ ] Cross-check against reliable, independent sources
- [ ] Distinguish factual corroboration from opinion or unresolved claims

## Stage 6 — Backend, privacy and security
- [ ] FastAPI service and database
- [ ] Upload limits, content validation and safe temporary storage
- [ ] Private scan history and retention controls
- [ ] Keep credentials server-side; never commit secrets

## Stage 7 — Evaluation and deployment
- [ ] Build a representative test set with known provenance
- [ ] Measure false positives and false negatives
- [ ] Document supported formats and model limitations
- [ ] Deploy only after security and functionality checks

## Stage 8 — Product readiness
- [ ] User feedback and accessibility review
- [ ] Cost and free-tier limits review
- [ ] Monetization only after the core product is tested and useful

## Current release notice
The website remains a visual prototype. Selecting a file in the browser does not upload it or connect to the API.

### Stage 2 implementation note
The FastAPI endpoint is available at `POST /api/v1/images/analyze`. See `backend/README.md` and `docs/IMAGE-EVIDENCE-MVP.md`. The frontend is not connected yet; there is no AI detector or authenticity verdict. Tests are included but must be run in a Python environment before deployment.
