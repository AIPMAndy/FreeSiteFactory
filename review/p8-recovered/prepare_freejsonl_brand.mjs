import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { BRAND_SCRIPT, BRAND_STYLE, renderBrandHeader, renderUseCase, validateEditorialContent } from "./brand.mjs";

const REVIEWED_BLOB = "d3637922e48c2d3ff260be1cfe623a57716eabf5";
const REVIEWED_PROJECT_URL = "https://github.com/AIPMAndy/FreeAPI/blob/main/categories/test-data.md";

function gitBlob(bytes) {
  return createHash("sha1").update("blob " + bytes.length + "\0").update(bytes).digest("hex");
}

function replaceUnique(html, before, after) {
  const index = html.indexOf(before);
  if (index === -1 || index !== html.lastIndexOf(before)) {
    throw Error("Expected unique FreeJSONL markup for " + before);
  }
  return html.slice(0, index) + after + html.slice(index + before.length);
}

async function main() {
  const [candidate, output, extra] = process.argv.slice(2);
  if (!candidate || !output || extra !== undefined) {
    throw Error("Usage: node prepare_freejsonl_brand.mjs <reviewed-candidate.html> <new-output.html>");
  }
  const bytes = await readFile(candidate);
  if (gitBlob(bytes) !== REVIEWED_BLOB) throw Error("The input differs from the reviewed FreeJSONL candidate");

  const manifest = JSON.parse(await readFile(new URL("./review/freejsonl-brand.json", import.meta.url), "utf8"));
  validateEditorialContent(manifest, false, REVIEWED_PROJECT_URL);
  const toolSection = '<section class="panel"><div class="cols">';
  let html = bytes.toString("utf8");
  html = replaceUnique(html, "</style>", BRAND_STYLE + "</style>");
  html = replaceUnique(html, "</header>", "\n" + renderBrandHeader(manifest.wechat_note) + "\n</header>");
  html = replaceUnique(html, toolSection, '<section class="panel" aria-label="Tool"><div class="cols">');
  html = replaceUnique(html, "<footer>", "\n" + renderUseCase(manifest, "panel") + "\n<footer>");
  html = replaceUnique(html, "</body>", '<script id="factory-brand-script">\n' + BRAND_SCRIPT + '</script>\n</body>');
  const result = Buffer.from(html, "utf8");
  await writeFile(output, result, { flag: "wx" });
  console.log("REVIEW ONLY, NOT DEPLOYED. FreeJSONL brand candidate Git blob: " + gitBlob(result));
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
