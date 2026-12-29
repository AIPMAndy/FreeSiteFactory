# FreeSiteFactory — Andy Site Factory
**An open-source, zero-incremental-cash website factory for useful global web tools.** / 星觉零成本海外网站工厂。

Ship useful browser-side tools, validate real public access, collect genuine usage signals, and improve only what works. No payments, backend AI calls or paid domains required by this starter.

This standalone repository is the active project. The original factory directory remains a historical snapshot. Migration baseline: [source snapshot](https://github.com/AIPMAndy/AIPMAndy/tree/0aebfff38fa12ee6668448880544914d48529527/docs/site-factory).

## Quick start
Requirements: Node.js 20+ (no npm install or runtime dependencies).
1. From this directory run `node factory.mjs test`.
2. Copy the example directory and implement your own distinct tool.html and tool.js. Change slug, title, description, intro and **canonical to the actual intended HTTPS public URL**. The example uses example.com as a placeholder and must not be deployed unchanged.
3. Run `node factory.mjs build example/manifest.json dist`.
4. Preview locally with `python3 -m http.server 8000 --directory dist/url-codec/public` (or any free local static server).
5. Follow [DEPLOY.md](DEPLOY.md) for real deployment, then record verified results in [REGISTRY.md](REGISTRY.md).

The builder refuses to overwrite an existing output directory or accept a nonzero cash budget. It produces static HTML, local CSS/JS, sitemap and an assets-only Cloudflare configuration. It does not provision a provider, enforce account-level billing, or mark a site live. Review custom tool source for network calls, privacy and security; renderer checks are not a sandbox.

## Visual design system (v1)
[Apple-inspired original design system](design-system/README.md) is the renderer's single visual standard. New builds inherit shared CSS tokens, one tool CTA, responsive workspace, light/dark mode, reduced motion, accessible author links and local WeChat copy feedback. No additional runtime dependencies or paid assets. The visual CI creates actual before/after screenshots and tests the unchanged URL codec example. A local build is not deployment; the existing FreeJSONL/P8 release gate below remains in force.

## Existing pilot and future release gate
**FreeJSONL is LIVE at its [original GitHub Pages URL](https://aipmandy.github.io/jsonl-validator/)**, based on the dated release and anonymous browser acceptance recorded in the [current registry entry](REGISTRY.md#freejsonl-p8-current-delivery). A failed DNS lookup in an individual runner is an unavailable check, not proof of downtime or a fresh browser pass. Search indexing and traffic remain unknown.

**Factory source reconciliation and future publication remain blocked until independently verified.** Before any FreeJSONL update, new publication or primary URL change, follow [the release source gate](DEPLOY.md#release-source-gate-for-new-publication). Reconcile the exact P8 source, review and test the immutable artifact, and stop at BLOCKED if it cannot be retrieved. Older review fixtures are for regression only. Do not create a second site or migrate the existing URL simply because a runner cannot reach it.

Use the existing pilot first; the preferred new hosting path is ChatGPT Sites, followed by Cloudflare static hosting and compliant GitHub Pages, conditional on verified entitlement, available quota and authorization. No payment activation or upgrade.
- **ChatGPT Sites (preferred):** use [the Work/@Sites handoff](DEPLOY.md#chatgpt-sites-first) to inspect existing Sites, use only the reconciled and reviewed P8 artifact after the release gate passes, review a private version, deploy and verify Public access. A generated URL alone is not public verification. If the publishing capability is unavailable, stop at BLOCKED.
- **Existing public pilot:** the current FreeJSONL portal uses five files (`index.html`, `editor.js`, `editor.css`, `icon.svg`, `preview.png`). Follow the [split-page verification gate](DEPLOY.md#freejsonl-split-page-release-verification-all-hosting-paths) with `review/verify-split.py` and a manifest of the exact independently reviewed Git blob SHAs. For a read-only baseline check, use the pinned production source identities in [CHANGELOG.md](CHANGELOG.md#2026-12-13-utc--exact-split-page-remote-browser-receipt-review-only); do not substitute the review-only editor patch, derive expected hashes from public responses, or treat baseline verification as release approval. Verify the actual canonical HTTPS origin and repeat core browser functions, brand, themes and viewport checks. Do not migrate or duplicate the existing canonical URL without authorization and a verified reason.
- **New Cloudflare static deployment:** prefer Workers Static Assets. Confirm the actual assigned root URL and follow [DEPLOY.md](DEPLOY.md). For a Pages Direct Upload fallback, the official [project creation instructions](https://developers.cloudflare.com/pages/get-started/direct-upload/#create-your-project) describe creating an empty project with Wrangler before uploading assets. In a separately authorized environment with Wrangler already installed, confirm the Free account, create the distinct project, capture its actual assigned production URL, and only then use the reconciled and reviewed P8 artifact and `prepare_pages.py` to build the ZIP. Do not create or provision a project before the release gate and deduplication checks pass. The dashboard-only fallback requires the URL to be confirmed before publication; if it cannot be confirmed, stop. These are instructions, not evidence of an authorized account or completed deployment.

### Offline regression commands
From this directory, run the following with existing Node.js 20+ and Python 3.11+ installations; no paid service or dependency install is needed:
```sh
node factory.mjs test
node brand-regression.mjs shared design-system/brand.js "$(git rev-parse HEAD:design-system/brand.js)"
node preflight.mjs --self-test
python3 artifact.py test
python3 verify.py --self-test
python3 prepare_pages.py --self-test
```
These are independent local regression suites, not a public browser test. The example manifest remains a local fixture and fails the production canonical gate by design. A real standalone build must use its assigned root HTTPS URL; run preflight and artifact fingerprint checks before handoff as specified in DEPLOY.md. Keep the tested artifact and recorded hash together.

## Production loop
Demand evidence → unique useful tool → build → functional browser test → free deployment → anonymous public retest → search indexing/real usage → keep, improve or retire.
Use [PLAN.md](PLAN.md) as the operating protocol. Treat **BUILT**, **BLOCKED**, and **LIVE** as separate states. An HTTP 200 alone is not functional proof. Never count unknown traffic as zero or invented visits.

## Hard cost guardrail
Incremental cash budget: USD 0. Existing AI subscriptions are optional sunk expenses, not a guarantee of free inference. Free tiers, quotas and terms can change; stop when free capacity or permission is unavailable. Use provider subdomains, and no paid upgrade, billing activation or paid APIs. See [DEPLOY.md](DEPLOY.md).

## Project status
Starter v0.1: renderer and validation tests, example tool, free hosting decision guide; provider authentication, deployed browser testing, analytics and automatic remote deployment still need setup. The existing pilot's delivery is tracked separately from factory CI, source reconciliation and alternate hosting access. MIT license applies to the newly contributed factory starter files, not third-party resources or unrelated repository content.

## Verify anonymous delivery
For the current split FreeJSONL pilot, run `python3 review/verify-split.py --self-test`, then follow the five-file manifest procedure in [DEPLOY.md](DEPLOY.md#freejsonl-split-page-release-verification-all-hosting-paths). The HTML-only checker below is for self-contained HTML artifacts or a limited HTML identity check; it is insufficient for a split release.

Use Python 3 (standard library only): `python3 verify.py --self-test`. Then run `python3 verify.py <actual-https-url> <expected-index-html-git-blob-sha>` in a network-enabled environment. Obtain the SHA via `git hash-object path/to/index.html` or GitHub's file blob SHA, not the commit SHA. The checker sends an anonymous GET, rejects redirects/non-HTML/non-200 responses and verifies exact delivered HTML bytes. It returns HTTP_VERIFIED or UNVERIFIED (nonzero exit). A provider that transforms HTML will require comparison with the actual deployment artifact; a mismatch is not proof of downtime. Use only trusted public URLs. HTTP_VERIFIED is **not LIVE**: repeat core browser functionality, mobile, JS error and external-asset checks on the actual origin; analytics must remain unknown until measured. DNS failure is not evidence of a site outage. No dependencies or paid service.

---

微信：`AIPMAndy` · 公司官网：[www.a6no1.cn](https://www.a6no1.cn/) · 个人官网：[metaver.vip](https://metaver.vip/)
