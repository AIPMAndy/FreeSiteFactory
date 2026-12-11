# P8 recovered source — review only, not deployed

The original P8 generation subset was recovered from the archived Git bundle, not reconstructed from a substitute site. The original commit objects were recovered locally: `2f4aca6101412b7a3f577082b488802668adcad4` (parent `6d85ff289d4941a8ebd68505923f06bae4b4f0fc`). The bundle is thin with prerequisite `2ea8bba7b29424cefd036ad4baebb8c27dfbfeb4`; the entire original history has not been restored to GitHub. The public source files are isolated here; the current factory renderer and production site remain unchanged. No private archive, screenshots, or evidence records are committed.

Exact recovered adapter/manifest blobs: `4b19a01260786022a4bf9bd01492f11050d53e18` / `6c37171fca7e6fa8817c7cadb397306ff1cc8069`. Original brand module blob `e7c97552a5fc0ea2cb575547ae30ad281a951e34` is preserved in branch history at `a5c7516b42333899db60ee9eba676ceb179d579f`. The reviewed input blob is `d3637922e48c2d3ff260be1cfe623a57716eabf5`. The recovered original generator produces exactly the existing production HTML blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`. The updated brand module blob is `2ccccbb26cc9309456920cc2ff24c75e5394c0ef`; it produces `d39ee489b2fb26e31b055f49ad6500f0a66be885`, changing only the clipboard attempt guard.

## Current full-chain candidate — use this for the next review

The earlier one-stage clipboard artifact documented below is historical. The current four-stage review candidate is built from immutable commit [`a7616f80006fdfe3077d9e87885bb6cda4c5cf95`](https://github.com/AIPMAndy/FreeSiteFactory/tree/a7616f80006fdfe3077d9e87885bb6cda4c5cf95). Its final expected Git blob is `94af87746e4dbb9df9d7e2f9560d027730808e9f`. The chain includes the WeChat copy race fix, output copy race fix, bounded diagnostics and the visual/service-link adaptation. It is **review only, not an approved release**.

On an authorized network/browser-enabled machine, first check out that immutable commit in a separate detached worktree (do not reset an active worktree). From its repository root, using existing Node, Python and Playwright/Chromium installations, run:

```sh
set -eu
PIN=a7616f80006fdfe3077d9e87885bb6cda4c5cf95
P8_BLOB_SHA=94af87746e4dbb9df9d7e2f9560d027730808e9f
[ "$(git rev-parse HEAD)" = "$PIN" ]
P8_HTML="$(mktemp -d)/freejsonl-p8-final.html"
python3 review/p8-recovered/build_review.py "$P8_HTML"
[ "$(git hash-object "$P8_HTML")" = "$P8_BLOB_SHA" ]
node brand-regression.mjs pilot "$P8_HTML" "$P8_BLOB_SHA"
node freejsonl-regression.mjs "$P8_HTML" "$P8_BLOB_SHA"
python3 review/browser-acceptance.py "$P8_HTML" "$P8_BLOB_SHA"
python3 review/browser-races.py "$P8_HTML" "$P8_BLOB_SHA"
```

Stop at any failure. Do not install paid resources, bypass browser administrator policies, or substitute an intermediate artifact. The existing browser scripts alone do **not** satisfy the visual/brand gate: separately render before (actual production HTML blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`) and after at 320/360/390/1280px in both system color schemes; retain and inspect local screenshots; test keyboard, emulated touch, reduced motion, overflow, the single primary action, visible WeChat and actual clipboard success/denial/manual selection, both website links and the service link. Verify the actual clipboard bytes in a secure context, not merely the UI message. Use synthetic data; inspect network and console. Do not upload screenshots to Actions without verified zero-overage storage. This does not replace source reconciliation, public anonymous HTTPS/exact-byte and browser acceptance, or host entitlement and deduplication. Do not deploy this candidate or change its canonical merely to test it.

2026-12-11 UTC: GitHub read-back verified all seven source pins in the immutable build script, the final hash declared by the visual adapter and the four regression script paths/CLI signatures. The shell handoff passed syntax validation. No new full build, real browser tests or screenshots were executed in this check; these are handoff instructions, not a test receipt.

## Historical one-stage clipboard regression (not the current candidate)

From the repository root, with existing Node.js and an absent output path:

```sh
node review/p8-recovered/prepare_freejsonl_brand.mjs review/freejsonl-candidate.html /tmp/freejsonl-p8-race-fixed.html
git hash-object /tmp/freejsonl-p8-race-fixed.html
node brand-regression.mjs pilot /tmp/freejsonl-p8-race-fixed.html d39ee489b2fb26e31b055f49ad6500f0a66be885
node freejsonl-regression.mjs /tmp/freejsonl-p8-race-fixed.html d39ee489b2fb26e31b055f49ad6500f0a66be885
```

Actual Node 22.16.0 local results: original clipboard 3/6, fixed clipboard 6/6; core regression 5/5 groups on both, with exact test script hashes checked. These are simulated DOM/clipboard tests, not browser acceptance. Chromium 144 could start but local HTTP navigation was blocked by administrator policy. Do not bypass. No new screenshots or anonymous HTTPS acceptance. The current candidate does not establish the required current visual/dark-mode/service-link acceptance.

Next: inspect the recovered code and reconcile it with the current design system, then run the full immutable-artifact browser, file-read race, visual, brand, and public-origin gates in an authorized browser environment. Confirm zero-overage CI storage or keep evidence locally before triggering remote screenshot workflows. Do not deploy, change canonical, merge, or open a paid workflow based on these offline results alone. See [the release gate](../../DEPLOY.md#release-source-gate-for-new-publication).
