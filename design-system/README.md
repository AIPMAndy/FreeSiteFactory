# Andy Site Factory · Apple-inspired design system v1

Sole visual reference: [Apple homepage](https://www.apple.com/), checked 2026-12-07. This is an original implementation, not Apple code, imagery, typography assets, trademarks or a claim of Apple affiliation.

## Design contract
- System fonts, neutral surfaces, one blue action, responsive large product title, readable text, one clear primary CTA, one real task workspace. Use typography and whitespace rather than decoration. No ornamental gradients or fake product screenshots.
- The primary CTA starts the actual tool, not a commercial funnel. Author attribution and optional service links appear after the utility; preserve platform terms, project purpose and no forced sign-up.
- Tokens in [apple.css](apple.css): semantic surfaces, ink, muted text, control borders, action/focus colors, spacing, radii, 180ms ease. Dark mode follows the system; reduced motion disables animations/transitions.
- Components: header, centered hero, `data-asf-primary` CTA, `asf-workspace`, semantic labels and focus rings, status, author footer, [brand.js](brand.js) local clipboard feedback. No extra runtime dependencies, tracking, fonts or external assets.
- For existing projects adapt the tokens/components at the real source layer instead of replacing app markup, IDs, data or state. Preserve URL/canonical, content, tests, licences, dependencies and rollback SHA. Do not force an identical landing page on dense tools or reading products.
- Use real copy, actual screenshots or original licensed visuals only where useful; avoid manufactured scores, clients, income, and unsupported results. One dominant action per user task; secondary tools/links must be visually subordinate.
- Test 320/360/390/1280px, light/dark, keyboard, reduced motion, no overflow, original input/output tasks and copy failure. Capture real before/after screenshots. Inspect screenshots manually; a machine pass is not a visual sign-off. Do not call a build LIVE until actual HTTP/hash and browser interaction on its real deployment pass. No new paid resources. 
- Generated output inherits this design automatically. Existing FreeJSONL pilot/P8 release gate is unchanged; no deployment or release authorized by this design-system commit alone.

## Adoption
Run `node factory.mjs test` and build the example. Use the browser CI for screenshots and regression evidence. Record the exact tested revision and unresolved issues in the project registry and the [global plan](https://github.com/AIPMAndy/AIPMAndy/blob/main/docs/site-upgrade/PLAN.md).
