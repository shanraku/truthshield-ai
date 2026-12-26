const menuToggle = document.querySelector("#menuToggle");
const mainNav = document.querySelector("#mainNav");
const mediaFile = document.querySelector("#mediaFile");
const fileStatus = document.querySelector("#fileStatus");
const evidenceReport = document.querySelector("#evidenceReport");
const reportContent = document.querySelector("#reportContent");
const { filterEvidenceEntries } = window.TruthShieldReportUtils;
const API_BASE_URL = document.querySelector('meta[name="truthshield-api-base"]')?.content || "http://127.0.0.1:8000";
const MAX_IMAGE_BYTES = 10 * 1024 * 1024;

menuToggle?.addEventListener("click", () => {
  const isOpen = mainNav.classList.toggle("open");
  menuToggle.setAttribute("aria-expanded", String(isOpen));
});

mainNav?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    mainNav.classList.remove("open");
    menuToggle?.setAttribute("aria-expanded", "false");
  });
});

function addReportSection(title, entries) {
  const filteredEntries = filterEvidenceEntries(entries);
  if (!filteredEntries) return;

  const section = document.createElement("section");
  section.className = "report-section";
  const heading = document.createElement("h4");
  heading.textContent = title;
  section.append(heading);
  const list = document.createElement("dl");
  if (Array.isArray(filteredEntries)) {
    filteredEntries.forEach((entry) => {
      const item = document.createElement("dd");
      item.textContent = String(entry);
      list.append(item);
    });
  } else {
    Object.entries(filteredEntries).forEach(([key, value]) => {
      const term = document.createElement("dt");
      term.textContent = key.replaceAll("_", " ");
      const description = document.createElement("dd");
      description.textContent = typeof value === "object" && value !== null
        ? JSON.stringify(value)
        : String(value);
      list.append(term, description);
    });
  }
  section.append(list);
  reportContent.append(section);
}

function renderEvidenceReport(report) {
  reportContent.replaceChildren();
  const observations = report.observations || {};
  addReportSection("Observed image properties", {
    detected_format: observations.detected_format,
    mime_type: observations.mime_type,
    file_size_bytes: observations.file_size_bytes,
    width_pixels: observations.width_pixels,
    height_pixels: observations.height_pixels,
  });
  addReportSection("Selected EXIF metadata", observations.exif);
  addReportSection("C2PA provenance check", report.provenance?.c2pa || { status: "not_reported" });
  addReportSection("Interpretation", report.interpretation);
  addReportSection("Confidence", report.confidence);
  addReportSection("Limitations", report.limitations);
  evidenceReport.hidden = false;
}

mediaFile?.addEventListener("change", async () => {
  const file = mediaFile.files?.[0];
  reportContent.replaceChildren();
  evidenceReport.hidden = true;

  if (!file) {
    fileStatus.textContent = "No file selected";
    return;
  }
  if (!file.type.startsWith("image/")) {
    fileStatus.textContent = "Please choose an image file.";
    return;
  }
  if (file.size > MAX_IMAGE_BYTES) {
    fileStatus.textContent = "This image exceeds the 10 MB upload limit.";
    return;
  }
  if (file.size === 0) {
    fileStatus.textContent = "The selected file is empty.";
    return;
  }

  const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
  fileStatus.textContent = `Uploading ${file.name} · ${sizeMb} MB…`;
  mediaFile.disabled = true;
  try {
    const formData = new FormData();
    formData.append("file", file, file.name);
    const response = await fetch(`${API_BASE_URL.replace(/\/$/, "")}/api/v1/images/analyze`, {
      method: "POST",
      body: formData,
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = typeof payload.detail === "string" ? payload.detail : `Analysis request failed (HTTP ${response.status}).`;
      throw new Error(message);
    }
    renderEvidenceReport(payload);
    fileStatus.textContent = `Evidence report ready for ${file.name} · ${sizeMb} MB. No authenticity verdict was produced.`;
  } catch (error) {
    fileStatus.textContent = error instanceof TypeError
      ? "Could not reach the image API. Start the backend and check the API address and CORS settings."
      : `Could not analyze this image: ${error.message}`;
  } finally {
    mediaFile.disabled = false;
  }
});
