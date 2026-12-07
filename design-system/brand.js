/* Original, local-only brand interaction; no network calls. */
"use strict";
(() => {
  const button = document.querySelector("[data-asf-copy]");
  const status = document.querySelector("[data-asf-status]");
  if (!button || !status) return;
  let attempt = 0;
  button.addEventListener("click", async () => {
    const current = ++attempt;
    try {
      await navigator.clipboard.writeText("AIPMAndy");
      if (current === attempt) status.textContent = "WeChat ID copied.";
    } catch {
      if (current === attempt) status.textContent = "Copy unavailable. Select and copy AIPMAndy manually.";
    }
  });
})();
