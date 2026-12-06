const menuToggle = document.querySelector("#menuToggle");
const mainNav = document.querySelector("#mainNav");
const mediaFile = document.querySelector("#mediaFile");
const fileStatus = document.querySelector("#fileStatus");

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

mediaFile?.addEventListener("change", () => {
  const file = mediaFile.files?.[0];
  if (!file) {
    fileStatus.textContent = "No file selected";
    return;
  }
  const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
  fileStatus.textContent = `Selected: ${file.name} · ${sizeMb} MB. Analysis is not available in this prototype yet.`;
});