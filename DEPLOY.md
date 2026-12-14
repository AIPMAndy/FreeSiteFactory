# Zero-incremental-cost deployment
Verified provider references (2026-12-04):
- Cloudflare static assets: https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/ — static requests free and unlimited under current terms, dynamic Worker execution subject to quotas/pricing. Prefer assets-only configuration, no Worker script, bindings or paid features.
- Cloudflare limits: https://developers.cloudflare.com/workers/platform/limits/
- ChatGPT Sites: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites — eligible existing plans, shared hosting/storage limits, Codex usage and separate public permissions. Use Work/Sites only when eligible and permitted.
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits — eligible open-source/documentation/noncommercial uses only, not hosting an online business or commercial SaaS. No sensitive transactions.
- Search guidelines: https://developers.google.com/search/docs/essentials/spam-policies — create unique functional value, not scaled low-value pages.

## Existing FreeJSONL GitHub Pages delivery

The approved P8 HTML is **LIVE** at the [original GitHub Pages URL](https://aipmandy.github.io/jsonl-validator/). The [current registry entry](REGISTRY.md#freejsonl-p8-current-delivery) records the release, dated acceptance and both sitemap entries. Use that evidence for existing delivery. A runner DNS error records a check that could not run.

<a name="release-source-gate--p8-pending"></a>

## Release source gate for new publication

**Apply this gate before any new publication, update or change of primary URL.** Reconcile the Factory source for the intended release and independently review its exact artifact, brand checks and canonical. This gate applies to all hosting paths in this document, including future Pages updates, Sites and Cloudflare. Use older pinned import instructions solely to reproduce regression fixtures.

1. On the original P8 worktree, verify the remote is `AIPMAndy/FreeSiteFactory`, inspect the exact commit/diff, and reconcile it against current main through a review branch/PR (no force-push or private evidence). See [the P8 reconciliation entry](REGISTRY.md#2026-12-06-0118-utc--p8-release-gate-and-concrete-reconciliation-handoff).
2. If the commit cannot be retrieved, or the reviewed deployable artifact cannot be identified, stop at BLOCKED. Do not substitute a fixture, regenerate P8 or create another site.
3. After review, record the full immutable source commit, exact artifact path and Git blob SHA. Run the offline browser acceptance, file-read race and clipboard feedback regression scripts against those exact bytes (see below); review any changed DOM, dependencies, privacy, SEO and branding separately. If an adaptation is required for the chosen host, record its reviewed exported bytes/hash and repeat the relevant tests. Only then proceed with host entitlement, deduplication and public acceptance.
4. Keep the current canonical URL while preparing any future release. Apply the release gate and host-specific acceptance before any authorized update or change of primary URL. A provider deployment success does not prove anonymous browser functionality.

Reproducible fixture checks (not a release authorization; existing Playwright/Chromium only):

```sh
python3 review/browser-acceptance.py review/freejsonl-candidate.html d3637922e48c2d3ff260be1cfe623a57716eabf5
python3 review/browser-races.py review/freejsonl-candidate.html d3637922e48c2d3ff260be1cfe623a57716eabf5
```

For the **reconciled FreeJSONL P8 artifact** (not the historical production file or the fixture above), set `P8_HTML` to the reviewed local HTML path and `P8_BLOB_SHA` to the expected Git blob SHA recorded from the immutable reviewed source. Use that same identity for all three gates:

```sh
node brand-regression.mjs pilot "$P8_HTML" "$P8_BLOB_SHA"
python3 review/browser-acceptance.py "$P8_HTML" "$P8_BLOB_SHA"
python3 review/browser-races.py "$P8_HTML" "$P8_BLOB_SHA"
```

Run only on trusted, reviewed source. Require all six clipboard mock cases to pass, including both stale-completion orders and stale-denial focus/selection; the mock does not replace actual browser clipboard success/denial, keyboard/touch, visual screenshots or anonymous public-origin verification. A missing script, identity mismatch, failed case or unavailable browser leaves the release BLOCKED. Repeat on any host-adapted artifact using its separately recorded hash. Before remote CI that uploads screenshots, confirm available shared artifact/Packages storage or a verified no-overage spending guard; otherwise retain local evidence and keep remote visual acceptance pending. Standard public-runner compute being free does not itself prove storage headroom (see [Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)).

For a reviewed self-contained deployment artifact, run the acceptance script with its actual local file, exact blob SHA and `--public-url` set to the actual authorized HTTPS canonical. This is an additional gate, not a substitute for normal anonymous browser, network/privacy, SEO or secure clipboard checks. No public test pass means no LIVE.

## FreeJSONL split-page release verification (all hosting paths)

The current portal layout is five files, not the historical single-file P8 fixture. A successful `verify.py` check of index.html alone cannot establish which editor.js or CSS the browser received. For a split release, the following is an additional mandatory gate, not a substitute for the original P8 reconciliation above.

1. Resolve the original P8 worktree and reconcile the approved changes with the authoritative [portal source](https://github.com/AIPMAndy/AIPMAndy.github.io/tree/main/jsonl-validator). The [2026-12-13 split-page review receipt](CHANGELOG.md#2026-12-13-utc--exact-split-page-remote-browser-receipt-review-only) covers a pinned upstream and review-only editor patch, not a release. The original short P8 commit `6d85ff2` remains unavailable (422 on 2026-12-13); do not replace it with that receipt or earlier single-file fixtures.
2. After source reconciliation, generate a reviewed manifest from the exact intended artifact: a JSON object with exactly the keys `index.html`, `editor.js`, `editor.css`, `icon.svg`, `preview.png`, each mapped to its 40-character Git **blob** SHA (not the commit SHA). Obtain each hash with `git hash-object <artifact-file>`; record the full authoritative commit separately. If hosting transforms bytes, review and fingerprint the actual adapted artifact before publication. Do not derive the expected manifest from an unverified public response. If the layout changes, update and test the verifier first.
3. Use [review/verify-split.py](review/verify-split.py) from the factory root with existing Python 3:

   ```sh
   python3 review/verify-split.py --self-test
   python3 review/verify-split.py https://aipmandy.github.io/jsonl-validator/ reviewed-manifest.json
   ```

   The second command is a read-only check of the existing canonical route, not authorization to deploy. It verifies five anonymous HTTPS responses and rechecks the entry HTML; a failure or unavailable DNS is UNVERIFIED, not proof of downtime. HTTP_VERIFIED is a sampled byte receipt, not an atomic release snapshot or LIVE.
4. Independently review actual browser screenshots at 360/390/1280px (also 320px where possible), both system themes, keyboard focus, emulated touch, reduced motion and visible brand links. Require actual differentiated colors and readable controls, not merely a matching media-query preference. The pinned [full-page regression](review/full-page.py) intentionally includes an upstream negative control; its 16/16 receipt does not certify theme differentiation or the missing service link. Apply and retest the actual reviewed release, including the applicable exact service URL and copy success/failure, file-read and clipboard races, large integer preservation, uploads, downloads, language switching, privacy and no overflow. Keep browser, device and public-origin evidence separate.
5. On the authorized actual public URL repeat anonymous core browser interaction, exact asset identity, canonical and indexability checks; document source commit, artifact manifest, screenshots, test receipt and measured traffic (unknown until measured). Preserve the original URL until an authorized, justified migration passes every release gate. No release or new LIVE designation while any required evidence is absent.

## ChatGPT Sites first

Official guide: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites (reviewed 2026-12-14 UTC). Building/editing consumes Codex usage, including when initiated from Instant in the combined Chat/Work experience; on Pro, the combined experience draws from the shared weekly allowance. Hosting/storage/traffic have separate limits. On Plus/Pro, check Settings > Usage for the reset time if a usage limit is reached; do not purchase additional capacity. No fixed site-count limit on eligible Plus/Pro accounts does not mean unlimited hosting or guaranteed zero charges. Confirm the actual account's existing entitlement, remaining capacity, no incremental charge and public-publishing permission before any creation or publishing. Stop at any paid prompt or unavailable permission.

### Sites-specific privacy and search acceptance

The [official Sites guide](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites) restricts processing sensitive data (see its Limits and unsupported uses section). Before publishing FreeJSONL on Sites, add a visible warning next to input/upload: use only non-sensitive data; never paste credentials, health records, payment-card data or confidential personal records. A warning alone does not certify compliance. Confirm that the deployed runtime performs validation locally, without sending pasted/file contents to a server, connected app, storage, analytics or logs; inspect the browser network using synthetic fixtures only. If the allowed use or actual data handling cannot be verified, stop at BLOCKED. Record the reviewed adaptation and its exact version/hash rather than treating the old review artifact as the new deployed source.

Public sharing allows anonymous visitors with the URL, but does not establish search-engine indexing. Confirm the actual public origin's robots directives, canonical, indexable content and sitemap where supported; record indexing/organic clicks as unknown until separately observed. Never claim SEO traffic based on publication alone.

### Work/@Sites handoff for FreeJSONL

1. Open [ChatGPT](https://chatgpt.com/) on web or desktop. Inspect the Sites sidebar for an existing FreeJSONL / JSONL validator; reuse its existing Site and saved version rather than creating a duplicate. If the original Pages route is already publicly functional, verify it first; do not promote two competing canonical URLs. If deduplication or account eligibility cannot be confirmed, stop.
2. On ChatGPT web or desktop, select Work if separate Chat/Work tabs are shown. If the combined experience is already available on your account, use the existing chat and mention `@Sites` to request the build. On desktop, the official guide also describes starting from Codex. Use the following handoff with the existing source; the actual account UI, entitlement, quota and Public permission must be verified first. The scheduled factory cannot assume it has the Sites publishing action.

> @Sites: Inspect existing Sites for FreeJSONL before creating anything. Follow the Release source gate above: import only the reconciled and reviewed P8 artifact, identified by its full immutable commit, exact file path and verified Git blob SHA. Use raw file bytes, not GitHub page markup. If that artifact is not available, stop at BLOCKED before creating or publishing a Site. Do not import the old production source, any defective candidate, or the older regression fixture as a substitute. Save a private version first. Preserve file upload, validation, errors, integer lexemes, JSON download, clipboard fallback and mobile layout. Add a visible warning beside the input and file upload: “Use only non-sensitive data. Do not enter credentials, health records, payment-card data or confidential personal records.” Use synthetic fixtures only. No login, database, connected apps, AI calls, upload of visitor files, analytics scripts, paid features or custom domain. Confirm account eligibility, remaining quota, Public permission and zero added cash. Inspect the actual runtime's network for any input transmission; if sensitive-data restrictions or local-only processing cannot be verified, do not publish. Set canonical to the actual chosen primary HTTPS URL, never a guessed hostname; avoid competing canonical URLs. Record the adapted source/version and test the private preview. Only then deploy, choose Public and verify anonymous access and core functions. Return the actual Site URL, exact version, access state, test evidence and cost; stop at BLOCKED if any required permission or test is unavailable.

3. Verify the assigned URL and version; if adapting HTML, record the exact exported deployment source and reviewed changes relative to the pinned Git blob. Set canonical to the actual chosen public primary URL; check metadata, robots and sitemap where supported. Before changing the live version, retain the reviewed previous version for rollback. Do not change the existing Pages deployment in this handoff.
4. After preview validation and privacy review, use Share > Link access > Public > Publish if available. Copy the actual resulting URL. A private preview, deployment without Public access, or invited viewer access is not public publishing.
5. In an unauthenticated browser, verify HTTPS, successful page delivery, no login gate, and these synthetic fixtures: two valid records including {"id":9007199254740993} preserve the exact integer text; malformed second record reports line 2 and prevents download; blank lines and BOM are rejected; null/scalar records and final newline work; invalid UTF-8 and over-5-MiB input are rejected; download contains the exact converted JSON and clipboard works or gives the documented fallback; clear resets output; mobile at 375 px has no horizontal overflow. Inspect console and network while validating (no visitor input sent to a server). Use verify.py against the exact deployed HTML artifact when available, not a source hash if the provider transforms the HTML.
6. Record Site URL, publication/access state, source commit/blob and version, actual anonymous HTTPS/browser results, SEO evidence, quota/cash evidence and measured traffic (unknown until measured) in REGISTRY.md. Mark LIVE only when anonymous access and required functions pass. If the Sites deployment action or Public option is missing, mark BLOCKED; never infer account-specific entitlement from the guide.


### Required pilot regression before public publishing

Two asynchronous file-read defects were confirmed in historical sources. The pre-P8 production source could repopulate cleared input, and the previous review candidate kept prior output downloadable while a newly selected file was still reading. The new candidate clears input/output and disables export immediately on selecting a file. Do not publish the uncorrected candidate as a new Site. The exact corrected, locally regression-tested **review-only** HTML is now checked in at [review/freejsonl-candidate.html](review/freejsonl-candidate.html) (Git blob `d3637922e48c2d3ff260be1cfe623a57716eabf5`). Use this file solely for the historical regression checks below. Any new publication requires the reconciled and reviewed release artifact. It is not a deployed website, does not establish permission or quota, and retains the old canonical until the actual primary URL is confirmed. Reproduce the artifact from the pinned raw HTML (not a rendered GitHub page) with:

```sh
node freejsonl-regression.mjs index.html 59ec1add782061cce7631fe94f15aa3bd2f5a2e5
# Expected failure on the old source: in-flight file read after Clear.
python3 prepare_freejsonl_fix.py index.html candidate.html
node freejsonl-regression.mjs candidate.html d3637922e48c2d3ff260be1cfe623a57716eabf5
```

The adapter checks the exact old source hash and will not overwrite an existing output. The candidate uses an upload generation token to ignore stale reads after Clear, sample, input changes or a new file selection. It does not change the original production file or publish anything. The mock-DOM test executes JavaScript: only run it on locally trusted and reviewed source, never untrusted contributions (the Node VM is not a security sandbox). Retain the browser acceptance checks above, including Clear during an in-flight file read, immediate export disablement during a new selection (including pressing Validate), stale file errors, a second file selection, mobile and download/clipboard tests. Update the actual canonical only after the assigned primary URL is confirmed; re-review and hash the deployed version. The candidate still has the original canonical and is not ready for a new origin without adaptation.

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

The following pinned commands reproduce the older regression fixture only. For an actual upload, the release source gate above must pass and the reviewed P8 artifact must be used with an appropriate tested packager. Do not upload the fixture ZIP as a substitute.
Cloudflare recommends Workers Static Assets for new projects. If the authorized Free Pages dashboard offers Direct Upload, this is a fallback when Wrangler or deployment APIs are unavailable. Official guide: https://developers.cloudflare.com/pages/get-started/direct-upload/ ; limits: https://developers.cloudflare.com/pages/platform/limits/ (checked 2026-12-04; dashboard drag-and-drop limit 1,000 files, 25 MiB per file; account project quota 100; Git builds 500/month on Free). Direct Upload projects cannot later switch to Git integration in place.
1. In an authorized Cloudflare dashboard, confirm Free tier, remaining quota, and no paid feature or billing activation. Choose a distinct project name and confirm its actual production pages.dev address (do not assume the name is available). If the address cannot be confirmed before the initial upload, do not publish an incorrectly canonicalized tool; use an authorized draft/preview workflow if available, or stop.
2. Download the reviewed self-contained FreeJSONL HTML from the pinned source commit: https://github.com/AIPMAndy/AIPMAndy.github.io/blob/cbc54f191e9495b21f813f021619411c8c67338c/jsonl-validator/index.html . Use the raw file bytes, not the GitHub rendered page; verify the source blob is 59ec1add782061cce7631fe94f15aa3bd2f5a2e5. Generate the fixed candidate from those exact raw bytes using the Required pilot regression section; review it and run the mock-DOM regression. Do not use the known-defective original as deployment input. Review all content, network calls, and secrets first. This adapter is only for reviewed self-contained HTML, not a general website packager or sanitizer.
3. From the factory directory run:
```sh
python3 prepare_pages.py --self-test
python3 prepare_pages.py /path/to/candidate.html d3637922e48c2d3ff260be1cfe623a57716eabf5 "$APPROVED_PAGES_URL" freejsonl-upload.zip
```
Set APPROVED_PAGES_URL locally to the actual authorized production root HTTPS pages.dev URL ending in a slash. The script checks source identity, rejects both known defective FreeJSONL blobs (an exact-hash guard, not a general vulnerability scanner), rewrites only the exact canonical link, produces index.html and sitemap.xml at ZIP root, and prints the new HTML blob SHA for verify.py. It refuses to overwrite an existing ZIP. The script does not look up ownership or billing, upload anything, or establish LIVE status. Its exact markup check is not a general HTML parser; inspect the result.
4. Use the authorized dashboard Workers & Pages > Create application > Direct Upload/drag-and-drop (if offered) to upload the ZIP. Stop on a paid prompt, quota or permission issue. Confirm the actual returned production URL matches the canonical before sharing; if different, rebuild against the verified actual address and revalidate.
5. Run verify.py with the actual URL and the printed new HTML hash. Repeat real anonymous mobile/browser tests (valid and malformed input, large integers, download, clipboard, no console errors), verify canonical and sitemap, and record evidence and actual URL. No successful browser test means no LIVE status. If existing original URL is already publicly indexed, avoid duplicate publication or arrange an authorized canonical migration before promoting the new address.
