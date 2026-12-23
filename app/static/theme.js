// Runs before the page is drawn, so a visitor who chose dark never sees a white flash.
try {
  if (localStorage.getItem("manba-theme") === "dark") document.documentElement.dataset.theme = "dark";
} catch {
  // Storage is blocked: stay light.
}
