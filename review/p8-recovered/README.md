# P8 recovered source — review only, not deployed

The original P8 generation subset was recovered from the archived Git bundle, not reconstructed from a substitute site. The original commit objects were recovered locally: `2f4aca6101412b7a3f577082b488802668adcad4` (parent `6d85ff289d4941a8ebd68505923f06bae4b4f0fc`). The bundle is thin with prerequisite `2ea8bba7b29424cefd036ad4baebb8c27dfbfeb4`; the entire original history has not been restored to GitHub. The public source files are isolated here; the current factory renderer and production site remain unchanged. No private archive, screenshots, or evidence records are committed.

Exact recovered adapter/manifest blobs: `4b19a01260786022a4bf9bd01492f11050d53e18` / `6c37171fca7e6fa8817c7cadb397306ff1cc8069`. Original brand module blob `e7c97552a5fc0ea2cb575547ae30ad281a951e34` is preserved in branch history at `a5c7516b42333899db60ee9eba676ceb179d579f`. The reviewed input blob is `d3637922e48c2d3ff260be1cfe623a57716eabf5`. The recovered original generator produces exactly the existing production HTML blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`. The updated brand module blob is `2ccccbb26cc9309456920cc2ff24c75e5394c0ef`; it produces `d39ee489b2fb26e31b055f49ad6500f0a66be885`, changing only the clipboard attempt guard.

From the repository root, with existing Node.js and an absent output path:

```sh
node review/p8-recovered/prepare_freejsonl_brand.mjs review/freejsonl-candidate.html /tmp/freejsonl-p8-race-fixed.html
git hash-object /tmp/freejsonl-p8-race-fixed.html
node brand-regression.mjs pilot /tmp/freejsonl-p8-race-fixed.html d39ee489b2fb26e31b055f49ad6500f0a66be885
node freejsonl-regression.mjs /tmp/freejsonl-p8-race-fixed.html d39ee489b2fb26e31b055f49ad6500f0a66be885
```

Actual Node 22.16.0 local results: original clipboard 3/6, fixed clipboard 6/6; core regression 5/5 groups on both, with exact test script hashes checked. These are simulated DOM/clipboard tests, not browser acceptance. Chromium 144 could start but local HTTP navigation was blocked by administrator policy. Do not bypass. No new screenshots or anonymous HTTPS acceptance. The current candidate does not establish the required current visual/dark-mode/service-link acceptance.

Next: inspect the recovered code and reconcile it with the current design system, then run the full immutable-artifact browser, file-read race, visual, brand, and public-origin gates in an authorized browser environment. Confirm zero-overage CI storage or keep evidence locally before triggering remote screenshot workflows. Do not deploy, change canonical, merge, or open a paid workflow based on these offline results alone. See [the release gate](../../DEPLOY.md#release-source-gate-for-new-publication).
