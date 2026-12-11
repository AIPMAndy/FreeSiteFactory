export const PERSONAL_SITE = "https://metaver.vip/";
export const COMPANY_SITE = "https://www.a6no1.cn/";
const CTA_ORIGINS = [new URL(PERSONAL_SITE).origin, new URL(COMPANY_SITE).origin];

export function escapeHTML(value) {
 const entities = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"};
 return String(value).replace(/[&<>"']/g, character => entities[character]);
}

export function validateEditorialContent(manifest, allowLegacyPreview = false, reviewedProjectUrl) {
 const {use_case: useCase, primary_cta: cta} = manifest;
 if (allowLegacyPreview && useCase === undefined && cta === undefined) return;
 if (typeof useCase !== "string" || !useCase.trim()) {
  throw Error("Provide a specific, original use_case for the tool");
 }
 if (!cta || typeof cta.label !== "string" || !cta.label.trim() || typeof cta.url !== "string") {
  throw Error("Provide one primary_cta with a label and a verified official service or product URL");
 }
 let url;
 try {
  url = new URL(cta.url);
 } catch {
  throw Error("Invalid primary_cta URL");
 }
 const approved = CTA_ORIGINS.includes(url.origin) || url.href === reviewedProjectUrl;
 if (!approved || url.protocol !== "https:" || url.pathname === "/" || url.username || url.password ||
     url.href !== cta.url || cta.url.includes("?") || cta.url.includes("#")) {
  throw Error("primary_cta must match an approved official HTTPS path without a query or fragment");
 }
}

export function renderBrandHeader(wechatNote) {
 const note = wechatNote
  ? '<p class="factory-wechat-note">When adding on WeChat, mention <strong>' + escapeHTML(wechatNote) + '</strong>.</p>'
  : "";
 return [
  '<nav class="factory-brand" aria-label="Contact and official websites">',
  '  <div class="factory-wechat">',
  '    <label for="factory-wechat-id">WeChat ID</label>',
  '    <input id="factory-wechat-id" value="AIPMAndy" readonly>',
  '    <button type="button" id="factory-wechat-copy">Copy WeChat ID</button>',
  '  </div>',
  '  <a href="' + PERSONAL_SITE + '" target="_blank" rel="noopener">AI Chief Andy · Personal website</a>',
  '  <a href="' + COMPANY_SITE + '" target="_blank" rel="noopener">AndyAwake (星觉科技) · Company website</a>',
  '</nav>',
  note,
  '<p id="factory-wechat-status" aria-live="polite"></p>',
 ].filter(Boolean).join("\n");
}

export function renderUseCase(manifest, panelClass) {
 if (!manifest.use_case) return "";
 const classAttribute = panelClass ? ' class="' + escapeHTML(panelClass) + '"' : "";
 return [
  '<section' + classAttribute + ' aria-label="Example workflow">',
  '  <h2>Example workflow</h2>',
  '  <p>' + escapeHTML(manifest.use_case) + '</p>',
  '  <a class="factory-primary-cta" href="' + escapeHTML(manifest.primary_cta.url) +
   '" target="_blank" rel="noopener">' + escapeHTML(manifest.primary_cta.label) + '</a>',
  '</section>',
 ].join("\n");
}

export const BRAND_SCRIPT = `(() => {
 "use strict";
 const wechatId = document.getElementById("factory-wechat-id");
 const copyStatus = document.getElementById("factory-wechat-status");
 let attempt = 0;
 document.getElementById("factory-wechat-copy").addEventListener("click", async () => {
  const current = ++attempt;
  try {
   await navigator.clipboard.writeText(wechatId.value);
   if (current === attempt) copyStatus.textContent = "WeChat ID copied.";
  } catch {
   if (current !== attempt) return;
   wechatId.focus();
   wechatId.select();
   copyStatus.textContent = "Select and copy the WeChat ID manually.";
  }
 });
})();
`;

export const BRAND_STYLE = `
.factory-brand, .factory-wechat { display:flex; flex-wrap:wrap; align-items:center; gap:6px 12px; }
.factory-brand { margin-top:12px; font-size:14px; }
.factory-wechat { gap:6px; }
.factory-wechat label, .factory-wechat button { margin:0; }
.factory-wechat input { width:7rem; max-width:100%; padding:5px 8px; border:1px solid #aaa; border-radius:6px; font:inherit; color:inherit; }
.factory-wechat button { padding:5px 8px; background:white; color:#752127; border:1px solid #ae2028; }
.factory-wechat-note, #factory-wechat-status { font-size:14px; }
#factory-wechat-status:empty { margin:0; }
`;
