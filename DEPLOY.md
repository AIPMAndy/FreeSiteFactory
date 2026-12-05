# Zero-incremental-cost deployment
Verified provider references (2026-12-04):
- Cloudflare static assets: https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/ — static requests free and unlimited under current terms, dynamic Worker execution subject to quotas/pricing. Prefer assets-only configuration, no Worker script, bindings or paid features.
- Cloudflare limits: https://developers.cloudflare.com/workers/platform/limits/
- ChatGPT Sites: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites — eligible existing plans, shared hosting/storage limits, Codex usage and separate public permissions. Use Work/Sites only when eligible and permitted.
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits — eligible open-source/documentation/noncommercial uses only, not hosting an online business or commercial SaaS. No sensitive transactions.
- Search guidelines: https://developers.google.com/search/docs/essentials/spam-policies — create unique functional value, not scaled low-value pages.

## ChatGPT Sites first

Official guide: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites (reviewed 2026-12-05 UTC). Building/editing consumes Codex usage; hosting/storage/traffic have separate limits. No fixed site-count limit on eligible Plus/Pro accounts does not mean unlimited hosting or guaranteed zero charges. Confirm the actual account's existing entitlement, remaining capacity, no incremental charge and public-publishing permission before any creation or publishing. Stop at any paid prompt or unavailable permission.

### Work/@Sites handoff for FreeJSONL

1. Open [ChatGPT](https://chatgpt.com/) on web or desktop. Inspect the Sites sidebar for an existing FreeJSONL / JSONL validator; reuse its existing Site and saved version rather than creating a duplicate. If the original Pages route is already publicly functional, verify it first; do not promote two competing canonical URLs. If deduplication or account eligibility cannot be confirmed, stop.
2. In Work, mention `@Sites` and use the following handoff with the existing source. The scheduled factory cannot assume it has the Sites publishing action.

> @Sites: Inspect existing Sites for FreeJSONL before creating anything. Reuse the reviewed single-file source at https://github.com/AIPMAndy/AIPMAndy.github.io/blob/cbc54f191e9495b21f813f021619411c8c67338c/jsonl-validator/index.html (Git blob 59ec1add782061cce7631fe94f15aa3bd2f5a2e5). Build a working English browser-only JSONL validator/lossless converter, not a mockup. Preserve file upload, validation, errors, integer lexemes, JSON download, clipboard fallback and mobile layout. No login, database, connected apps, AI calls, upload of visitor files, analytics scripts, paid features or custom domain. Confirm existing quota and zero added cash. Review a private saved version before deployment. Use the actual assigned default HTTPS address, not a guessed hostname. Return the Site's real URL, source/version evidence, access state and test results; do not claim publication if unavailable.

3. Verify the assigned URL and version; if adapting HTML, record the exact exported deployment source and reviewed changes relative to the pinned Git blob. Set canonical to the actual chosen public primary URL; check metadata, robots and sitemap where supported. Before changing the live version, retain the reviewed previous version for rollback. Do not change the existing Pages deployment in this handoff.
4. After preview validation and privacy review, use Share > Link access > Public > Publish if available. Copy the actual resulting URL. A private preview, deployment without Public access, or invited viewer access is not public publishing.
5. In an unauthenticated browser, verify HTTPS, successful page delivery, no login gate, and these synthetic fixtures: two valid records including {"id":9007199254740993} preserve the exact integer text; malformed second record reports line 2 and prevents download; blank lines and BOM are rejected; null/scalar records and final newline work; invalid UTF-8 and over-5-MiB input are rejected; download contains the exact converted JSON and clipboard works or gives the documented fallback; clear resets output; mobile at 375 px has no horizontal overflow. Inspect console and network while validating (no visitor input sent to a server). Use verify.py against the exact deployed HTML artifact when available, not a source hash if the provider transforms the HTML.
6. Record Site URL, publication/access state, source commit/blob and version, actual anonymous HTTPS/browser results, SEO evidence, quota/cash evidence and measured traffic (unknown until measured) in REGISTRY.md. Mark LIVE only when anonymous access and required functions pass. If the Sites deployment action or Public option is missing, mark BLOCKED; never infer account-specific entitlement from the guide.


### Required pilot regression before public publishing

A confirmed asynchronous file-read race exists in the pinned FreeJSONL source: clicking Clear while a file is still loading can repopulate the input and re-enable download. Do not publish the uncorrected candidate as a new Site. Generate a **review-only** candidate using the existing pinned raw HTML (not a rendered GitHub page):

```sh
node freejsonl-regression.mjs index.html 59ec1add782061cce7631fe94f15aa3bd2f5a2e5
# Expected failure on the old source: in-flight file read after Clear.
python3 prepare_freejsonl_fix.py index.html candidate.html
node freejsonl-regression.mjs candidate.html e5046e5114826a111079720a1fdc4e5c1434be02
```

The adapter checks the exact old source hash and will not overwrite an existing output. The candidate uses an upload generation token to ignore stale reads after Clear, sample, input changes or a new file selection. It does not change the original production file or publish anything. The mock-DOM test executes JavaScript: only run it on locally trusted and reviewed source, never untrusted contributions (the Node VM is not a security sandbox). Retain the browser acceptance checks above, including Clear during an in-flight file read, stale file errors, a second file selection, mobile and download/clipboard tests. Update the actual canonical only after the assigned primary URL is confirmed; re-review and hash the deployed version. The candidate still has the original canonical and is not ready for a new origin without adaptation.

## Cloudflare path
1. Confirm account is on free tier and existing access is authorized. If setup requests payment, stop. Choose a free provider subdomain; no custom domain required. For a standalone assets-only Worker or Pages project, set manifest canonical to the actual authorized root HTTPS URL (for example, your assigned provider subdomain followed by `/`), not a subdirectory. The builder emits `public/index.html` at the project root. The offline preflight checks the factory's exact canonical link format, rejects missing/duplicate matching links, subpaths, non-HTTPS URLs and common placeholder domains. This is not a general HTML parser or proof that the hostname belongs to your account. For a manually mounted GitHub Pages subdirectory, set the canonical to that subpath and publish the public folder at that exact path; the standalone Cloudflare preflight is not intended for that layout. The example manifest is a local-preview fixture, not deployable unchanged.
2. Build locally. Inspect output. Build contains public/ and wrangler.json; no runtime server, database or secret required. Run `node preflight.mjs --self-test` and `node preflight.mjs dist/<slug>` from the factory directory. The offline gate permits only the factory's minimal assets-only config, rejects unexpected root files, symlinks, selected sensitive filenames and runtime options, and enforces the current Free tier 20,000-file / 25 MiB-per-file limits. A failure blocks deployment; a pass only certifies this local check, not provider account tier, quota, content privacy, or authorization. Review actual assets for embedded secrets and verify the free account in the dashboard before the next step. Do not edit the build between the check and deploy; rerun if it changes.
3. In an authorized environment with Wrangler installed, run `wrangler deploy --config dist/<slug>/wrangler.json` **only after confirming the selected account/free resources**. Alternatively upload public/ to a free static Pages project if available. Never invoke paid build services. The factory cannot certify billing or provision accounts.
4. Record actual returned URL; if different, update manifest, build into a clean directory and redeploy.
5. Open with a fresh unauthenticated browser. Test valid, invalid and edge inputs; mobile viewport, no unexpected network calls, no uncaught errors, canonical/title/description, sitemap. Only then mark LIVE. Submit sitemap and inspect index coverage through authorized Search Console when available.
6. Use free provider analytics or Search Console when accessible. Track dates and actual source. No analytics access = UNKNOWN.

## Triggers and cost controls
Existing ChatGPT hourly automation reads the project and registry, checks deployment health, selects one bottleneck and commits a tested improvement. It skips if an earlier run is active or no meaningful change is justified. Community users may use free local cron/CI within quotas; no mandatory ChatGPT subscription. No secrets in source, paid runners or usage-based billing. Remote deployment remains opt-in after free-tier access and permissions are confirmed. Never deploy from untrusted PRs.

## Reproducible deployment handoff
After a successful preflight, use Python 3.11+ (standard library only) to fingerprint the exact build:
```sh
python3 artifact.py test
python3 artifact.py snapshot dist/<slug> > release.json
python3 artifact.py check dist/<slug> release.json
```
Replace <slug> with the real directory name. Keep release.json outside the build directory and under trusted version control or transfer it with the handoff separately. Check immediately before upload in an authorized environment; a changed, missing or extra file or configuration blocks the handoff. Re-run preflight and generate a new manifest for intentional changes. The manifest covers file paths and SHA-256 bytes, not empty directories; it is neither a signature nor a security scan. Use trusted, unchanged directories with no concurrent writers. This is not an atomic upload lock, provider billing verification, or live-site verification; the anonymous browser and HTTP checks remain mandatory.

## No-CLI fallback: Pages Direct Upload for the reviewed single-file pilot
Cloudflare recommends Workers Static Assets for new projects. If the authorized Free Pages dashboard offers Direct Upload, this is a fallback when Wrangler or deployment APIs are unavailable. Official guide: https://developers.cloudflare.com/pages/get-started/direct-upload/ ; limits: https://developers.cloudflare.com/pages/platform/limits/ (checked 2026-12-04; dashboard drag-and-drop limit 1,000 files, 25 MiB per file; account project quota 100; Git builds 500/month on Free). Direct Upload projects cannot later switch to Git integration in place.
1. In an authorized Cloudflare dashboard, confirm Free tier, remaining quota, and no paid feature or billing activation. Choose a distinct project name and confirm its actual production pages.dev address (do not assume the name is available). If the address cannot be confirmed before the initial upload, do not publish an incorrectly canonicalized tool; use an authorized draft/preview workflow if available, or stop.
2. Download the reviewed self-contained FreeJSONL HTML from the pinned source commit: https://github.com/AIPMAndy/AIPMAndy.github.io/blob/cbc54f191e9495b21f813f021619411c8c67338c/jsonl-validator/index.html . Use the raw file bytes, not the GitHub rendered page; verify the source blob is 59ec1add782061cce7631fe94f15aa3bd2f5a2e5. Review all content, network calls, and secrets first. This adapter is only for reviewed self-contained HTML, not a general website packager or sanitizer.
3. From the factory directory run:
```sh
python3 prepare_pages.py --self-test
python3 prepare_pages.py /path/to/index.html 59ec1add782061cce7631fe94f15aa3bd2f5a2e5 "$APPROVED_PAGES_URL" freejsonl-upload.zip
```
Set APPROVED_PAGES_URL locally to the actual authorized production root HTTPS pages.dev URL ending in a slash. The script checks source identity, rewrites only the exact canonical link, produces index.html and sitemap.xml at ZIP root, and prints the new HTML blob SHA for verify.py. It refuses to overwrite an existing ZIP. The script does not look up ownership or billing, upload anything, or establish LIVE status. Its exact markup check is not a general HTML parser; inspect the result.
4. Use the authorized dashboard Workers & Pages > Create application > Direct Upload/drag-and-drop (if offered) to upload the ZIP. Stop on a paid prompt, quota or permission issue. Confirm the actual returned production URL matches the canonical before sharing; if different, rebuild against the verified actual address and revalidate.
5. Run verify.py with the actual URL and the printed new HTML hash. Repeat real anonymous mobile/browser tests (valid and malformed input, large integers, download, clipboard, no console errors), verify canonical and sitemap, and record evidence and actual URL. No successful browser test means no LIVE status. If existing original URL is already publicly indexed, avoid duplicate publication or arrange an authorized canonical migration before promoting the new address.
