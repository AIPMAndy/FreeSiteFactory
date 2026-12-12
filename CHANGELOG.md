# Factory maintenance changelog

Release and historical LIVE receipts remain in [REGISTRY.md](REGISTRY.md); [PLAN.md](PLAN.md) and [DEPLOY.md](DEPLOY.md) retain all release gates. [Global plan](https://github.com/AIPMAndy/AIPMAndy/blob/main/docs/site-upgrade/PLAN.md).

## 2026-12-12 UTC — exact split-release HTTP gate

- New bottleneck: the current FreeJSONL editor is split across HTML, JS, CSS and image files. The existing verify.py checks HTML only; a matching index cannot prove that the browser received the intended editor.js or stylesheet. Added [review/verify-split.py](review/verify-split.py), a dependency-free read-only checker for the reviewed five-file layout. It rejects a stale/missing asset, MIME mismatch, redirect, non-200, oversized response or network failure; re-reads entry HTML after assets to detect sampled release skew. HTTP_VERIFIED is not LIVE, an atomic snapshot, privacy review or actual browser proof. It does not replace any P8 release gate.
- Local `python3 review/verify-split.py --self-test`: 18 cases passed with controlled HTTP response fixtures; exact tested script Git blob `582361ddf28feee3646b12154de64dad4c052c0c`. No network or paid dependency used in the regression. The following exact source snapshot is for diagnosis only, **not a release candidate or approved manifest**: [portal commit 23f9774](https://github.com/AIPMAndy/AIPMAndy.github.io/commit/23f977404753589f69016f0797112869ff4f161b), canonical https://aipmandy.github.io/jsonl-validator/. All five blobs fetched from that immutable commit. Generate a fresh manifest from the actual reviewed candidate after integrating fixes; never promote this known-defective snapshot.

```json
{
  "index.html": "e1d2dc675cceb070d93169ed7a42a3f87550386a",
  "editor.js": "7089c2e64151b322db3afbfd5863a0ee7a84ae5e",
  "editor.css": "76fe4660ca23891f2892e465cb53452ef7c20c89",
  "icon.svg": "0aa1d7f6aba3dc039e6813775e691ea7b340590d",
  "preview.png": "8ac6f647c439919bd9a7e26d11cf4f632bf44952"
}
```

- Once a reviewed manifest is available, run `python3 review/verify-split.py https://aipmandy.github.io/jsonl-validator/ reviewed-manifest.json` in an authorized network-enabled environment. Then check actual browser requests/bytes, core and race regressions, visible brand links, keyboard/clipboard/touch, 360/390/1280px light/dark and visual screenshots. A mismatch is not evidence of an outage. The tool is specific to this fixed asset layout; update and re-test it if the release changes asset names or adds dependencies.
- Parallel factory/global work completed before this run; global plan v2.30. No production edits; split HTML and editor.js unchanged from prior inspection, combined review patch a56213a5 remains unintegrated. [FreeLocalAI](https://aipmandy.github.io/FreeLocalAI/) source unchanged at 7b424f25c8bcc073725197bf12e765e0bffec7f5, blob 87c982b6141fe2efa977474f06e530bbce0fdba7. Prior known brand and Pages-purpose review retained. Latest successful public evidence remains 2026-12-12 03:25 Asia/Shanghai; direct DNS and independent web retrieval unavailable this round. PR #3 old queue still 0 jobs; no rerun. No fresh browser or visual receipt (non-UI checker only). Sites publishing/inventory action unavailable; permission inherits Always ask; quota/public permission unverified, BLOCKED ([handoff](DEPLOY.md#chatgpt-sites-first)). Rechecked [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions). Public standard runner workflow has guarded artifact upload; no manual dispatch or storage upload authorized. No new site, production deployment or paid purchase; incremental cash purchase USD 0, actual account billing not independently read, traffic unknown.

## 2026-12-12 UTC — split-editor clipboard race regression and repeatable gate

- Portal main advanced to [a872834](https://github.com/AIPMAndy/AIPMAndy.github.io/commit/a872834fb46acd20fa570fb8c51ad17b925f8f1d), changing the separate ice game. FreeJSONL HTML remains blob e1d2dc675cceb070d93169ed7a42a3f87550386a and editor.js remains 7089c2e64151b322db3afbfd5863a0ee7a84ae5e. Previous factory/global-upgrade runs completed; no overlapping open product PR found. Do not treat the portal commit as deployment of the editor. FreeLocalAI advanced to [7b424f2](https://github.com/AIPMAndy/FreeLocalAI/commit/7b424f25c8bcc073725197bf12e765e0bffec7f5), HTML blob 87c982b6141fe2efa977474f06e530bbce0fdba7, with starter recommendation, shared fit filter and optional consultation draft. Source has WeChat and both home links but exact https://metaver.vip/services is absent. New consultation links point to company /contact; rendering, target availability and policy eligibility remain unverified. Preserve noncommercial Pages purpose; review whether new commercial CTAs shift the site's primary purpose before deployment. New local CustomEvents do not prove collected traffic.
- **New regression beyond stale file export:** a delayed JSON copy success can overwrite Clear/new-validation status; an older denial can steal focus and select output after Clear or replace a newer success. The reverse ordering also corrupts feedback. Independently verified source Git blob identity and executed pinned editor.js in Node 22 with synthetic DOM and controlled clipboard promises. Expanded gate: original 6/15, previous file-read patch d5361fa4590541b9c54d2b6c2d32faade4e4af18 10/15, combined review-only patch a56213a549a32e3e145923d0fd7cd1d9935496c1 15/15. All passed Node syntax; deliberately wrong hash returned nonzero. Tests cover callback feedback/selection, not actual OS clipboard ordering or real DOM. No promotion or production edit.
- Apply the previous entry's exact file-read patch first, then the following incremental change. Capture revision and copy attempt to prevent stale completions changing current UI. Actual browser copy success/denial, copied bytes, input focus, keyboard/touch, bilingual behavior, light/dark at required widths, before/after screenshots and anonymous public HTTPS remain mandatory.

```diff
@@ before JSON copy handler
+let copyAttempt=0;
 $('copy').onclick=async()=>{
-  try{await navigator.clipboard.writeText(output.value);tell('已复制 JSON。','JSON copied.','good');}
-  catch{output.focus();output.select();tell('请手动复制选中的 JSON。','Copy the selected JSON manually.');}
+  if($('copy').disabled)return;
+  const attempt=++copyAttempt, generation=revision;
+  const current=()=>attempt===copyAttempt&&generation===revision;
+  try{await navigator.clipboard.writeText(output.value);if(current())tell('已复制 JSON。','JSON copied.','good');}
+  catch{if(current()){output.focus();output.select();tell('请手动复制选中的 JSON。','Copy the selected JSON manually.');}}
 };
```

Repeatable offline review harness (save next JavaScript block as split-editor-races.mjs with LF and final newline; expected Git blob 34e4b1c97c424e57abe9b2bc97caf2e51e308407; run with local reviewed editor.js and its full expected blob SHA). No dependency installation or network. Keep as changelog-only review artifact to avoid unrelated CI before authoritative source reconciliation.

```javascript
// Offline source-level review only; no network, real DOM, or clipboard receipt.
// Usage: node split-editor-races.mjs /path/to/editor.js expected-git-blob-sha
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const [path, expected] = process.argv.slice(2);
if (!path || !/^[a-f0-9]{40}$/.test(expected ?? '')) throw Error('Specify source path and full Git blob SHA');
const raw = readFileSync(path);
const sha = createHash('sha1').update(`blob ${raw.length}\0`).update(raw).digest('hex');
assert.equal(sha, expected, 'Source identity mismatch');
const script = new vm.Script(raw.toString('utf8'), {filename:path});
function deferred(){let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject};}
function fixture(){
  const nodes=new Map(), writes=[];let focused=null;
  class Element {
    constructor(){this.value='';this.textContent='';this.dataset={};this.style={};this.hidden=false;this.disabled=false;this.scrollTop=0;this.clientHeight=104;this.children=[];this.attrs=new Map();this.events={};this.classList={remove(){},toggle(){}};this.selections=0;}
    append(...els){this.children.push(...els)} replaceChildren(...els){this.children=els}
    get firstElementChild(){return this.children[0]}
    querySelector(){return this.span??=new Element()}
    setAttribute(k,v){this.attrs.set(k,v)} getAttribute(k){return this.attrs.get(k)??null} removeAttribute(k){this.attrs.delete(k)}
    addEventListener(k,f){this.events[k]=f} focus(){focused=this} select(){this.selections++} setSelectionRange(){} scrollIntoView(){}
  }
  const $=id=>{if(!nodes.has(id))nodes.set(id,new Element());return nodes.get(id)};
  const context=vm.createContext({document:{getElementById:$,createElement:()=>new Element(),querySelector:$},window:{addEventListener(){}},navigator:{platform:'Linux',clipboard:{writeText(text){const d=deferred();writes.push({...d,text});return d.promise}}},TextEncoder,TextDecoder,getComputedStyle:()=>({paddingTop:'0'}),t:(_zh,en)=>en,copyLink(){},Blob,URL,setTimeout});
  script.runInContext(context,{timeout:2000});
  const load=(file)=>{context.testFile=file;return vm.runInContext('load(testFile)',context,{timeout:2000})};
  const click=id=>$(id).onclick();
  const edit=value=>{$('input').value=value;$('input').events.input()};
  return {$,load,click,edit,writes,focus:()=>focused};
}
const data=s=>new TextEncoder().encode(s).buffer;
const delayed=()=>{const d=deferred();return {...d,file:{size:9,arrayBuffer:()=>d.promise}}};
const tests=[
  ['large integer preserved',async f=>{f.click('sample');assert.match(f.$('output').value,/9007199254740993/)}],
  ['invalid disables export',async f=>{f.click('broken');assert.equal(f.$('download').disabled,true);assert.equal(f.$('copy').disabled,true)}],
  ['pending validate cannot re-export old data',async f=>{f.click('sample');const d=delayed();const p=f.load(d.file);f.click('validate');const blocked=f.$('download').disabled;d.resolve(data('{"new":1}'));await p;assert.equal(blocked,true);assert.match(f.$('output').value,/"new":1/)}],
  ['keyboard validate cannot cancel pending read',async f=>{f.click('sample');const d=delayed();const p=f.load(d.file);f.$('input').events.keydown({ctrlKey:true,key:'Enter',preventDefault(){}});d.resolve(data('{"new":2}'));await p;assert.match(f.$('output').value,/"new":2/)}],
  ['oversize cannot re-export old data',async f=>{f.click('sample');await f.load({size:5*1024*1024+1});f.click('validate');assert.equal(f.$('download').disabled,true)}],
  ['bad UTF-8 cannot re-export old data',async f=>{f.click('sample');await f.load({size:1,arrayBuffer:async()=>Uint8Array.of(255).buffer});f.click('validate');assert.equal(f.$('download').disabled,true)}],
  ['clear cancels pending file',async f=>{const d=delayed();const p=f.load(d.file);f.click('clear');d.resolve(data('null'));await p;assert.equal(f.$('input').value,'');assert.equal(f.$('download').disabled,true)}],
  ['latest selected file wins',async f=>{const a=delayed(),b=delayed();const p=f.load(a.file),q=f.load(b.file);b.resolve(data('2'));await q;a.resolve(data('1'));await p;assert.equal(f.$('output').value,'[\n2\n]\n')}],
  ['current copy success acknowledges exact output',async f=>{f.click('sample');const p=f.click('copy');assert.equal(f.writes[0].text,f.$('output').value);f.writes[0].resolve();await p;assert.equal(f.$('status').textContent,'JSON copied.')}],
  ['current copy denial selects current output',async f=>{f.click('sample');const p=f.click('copy');f.writes[0].reject(Error('denied'));await p;assert.equal(f.focus(),f.$('output'));assert.equal(f.$('output').selections,1)}],
  ['stale copy success cannot overwrite Clear status',async f=>{f.click('sample');const p=f.click('copy');f.click('clear');const status=f.$('status').textContent;f.writes[0].resolve();await p;assert.equal(f.$('status').textContent,status)}],
  ['stale copy rejection cannot steal focus or select stale output',async f=>{f.click('sample');const p=f.click('copy');f.click('clear');const status=f.$('status').textContent;f.writes[0].reject(Error('denied'));await p;assert.equal(f.$('status').textContent,status);assert.equal(f.focus(),f.$('input'));assert.equal(f.$('output').selections,0)}],
  ['stale copy after edit cannot overwrite validation status',async f=>{f.click('sample');const p=f.click('copy');f.edit('true');f.click('validate');const status=f.$('status').textContent;f.writes[0].resolve();await p;assert.equal(f.$('status').textContent,status)}],
  ['older same-revision denial cannot replace newer success',async f=>{f.click('sample');const a=f.click('copy'),b=f.click('copy');f.writes[1].resolve();await b;f.writes[0].reject(Error('denied'));await a;assert.equal(f.$('status').textContent,'JSON copied.');assert.equal(f.$('output').selections,0)}],
  ['older same-revision success cannot replace newer denial',async f=>{f.click('sample');const a=f.click('copy'),b=f.click('copy');f.writes[1].reject(Error('denied'));await b;const status=f.$('status').textContent;f.writes[0].resolve();await a;assert.equal(f.$('status').textContent,status)}],
];
let failures=0;
for(const [name,test] of tests){try{await test(fixture());console.log('PASS',name)}catch(e){failures++;console.log('FAIL',name,'—',e.message.split('\n')[0])}}
console.log(`${sha}: ${tests.length-failures}/${tests.length} passed (mock DOM; not a browser receipt)`);
process.exitCode=failures?1:0;
```

- Availability: anonymous curl failed DNS (exit 6 / HTTP 000) for both canonical sites; independent public retrieval attempted once per site and failed. Retain last supplied anonymous success 2026-12-12 03:25 Asia/Shanghai; no new live status, screenshots, browser-function evidence or traffic data (unknown). Historical P8 422 is separate and was not retriggered. [PR #3](https://github.com/AIPMAndy/FreeSiteFactory/pull/3) old diagnostic run 47900370244 still queued with zero jobs; no duplicate diagnostic. Global plan v2.30. [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) and [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) official terms rechecked. Sites inherits Always ask; no inventory/publication action exposed and account entitlement/quota/Public permission unverified. BLOCKED; [Work/@Sites handoff](DEPLOY.md#chatgpt-sites-first).
- Incremental cash for this operation USD 0; account bill not independently read. No paid purchase, new website, production deployment or intentional CI dispatch. Factory main before log fa94631496388688b0ff6a5f2d22916a3c1318e3; Apple workflow ignores changelog-only pushes. Next: reconcile combined patch with authoritative split editor source owner, verify real browser copy/read races and public byte identity. Keep all original gates and existing URLs; do not substitute Air or old fixture for new editor.

## 2026-12-12 UTC — new upstream source versions; reproduce stale-export regression in FreeJSONL editor

- New independent source changes appeared after the preceding factory pass (not deployed proof): portal [8888e6e](https://github.com/AIPMAndy/AIPMAndy.github.io/commit/8888e6e68e56454f83343206de36b7f02d0c923c) at 16:17:39 UTC changes FreeJSONL to a bilingual split-file editor; pinned HTML blob `e1d2dc675cceb070d93169ed7a42a3f87550386a`, editor.js `7089c2e64151b322db3afbfd5863a0ee7a84ae5e`, editor.css `76fe4660ca23891f2892e465cb53452ef7c20c89`. FreeLocalAI [b6a72ef](https://github.com/AIPMAndy/FreeLocalAI/commit/b6a72ef9ecb6ccc198038800e0d494e1421101a2) at 16:18:43 UTC has HTML blob `4c3b70bd5f0183a9618068416e897af97cce6a95`. Both pinned HTML sources contain visible-markup WeChat/personal/company controls and correct source canonicals, but still omit exact https://metaver.vip/services; actual rendering/copy/links not tested. The old production receipt (FreeJSONL `3a1c1c66`, FreeLocalAI `c5ef4c53`), reproducible old fixture `94af8774`, Air exports `b3d9251d` / `e93da055` and these new source versions are distinct. The new split editor is not the Air export.
- **P0 regression: stale download after a replacement file begins reading.** Independently copied the exact pinned editor.js, verified local Git blob `7089c2e64151b322db3afbfd5863a0ee7a84ae5e` and Node 22 syntax, then ran its actual JS in a local mock DOM with synthetic data. 4/9 assertions passed, 5 failed: while a new file is pending, Validate exports previous data and invalidates the pending generation; oversize or invalid UTF-8 replacement followed by Validate also re-exports the previous records. Large integer preservation, invalid input disabling export, initial export disabling and Clear cancelling a pending read passed. This is a source-level executable regression, not a public-browser or physical-device result. New releases must not use this unfixed source.
- Tested minimal **review-only** patch below against that exact editor.js: clear previous input at file selection; ignore Validate/keyboard validation while a file is reading without blocking the internal run on successful completion or intentional sample/Clear actions. Candidate Git blob `d5361fa4590541b9c54d2b6c2d32faade4e4af18`, Node syntax and all 9 focused assertions passed. No production patch, merge or deployment authorized by this evidence. Browser, broader regression, privacy/network, visual and release gates remain outstanding.

```diff
@@ async function load(file)
   const generation=++revision;
+  input.value='';
   reset();
@@ before input keydown handler
+function requestValidate(){
+  if($('open').getAttribute('aria-busy')==='true')return;
+  run();
+}
 input.addEventListener('keydown',e=>{
-  if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();run();}
+  if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();requestValidate();}
 });
@@ Validate handler
-$('validate').onclick=run;
+$('validate').onclick=requestValidate;
```

Reproduction checklist for the pinned original and patched candidate (synthetic inputs only):
1. Select Sample, verify exact integer 9007199254740993; Broken must disable Copy and Download.
2. Select Sample, start a replacement file with delayed arrayBuffer resolving to {"new":1}. Download must disable immediately. Click Validate while pending: Download must stay disabled, previous integer must not appear in output, and resolution must eventually produce the new record.
3. Select Sample then an over-5-MiB file; click Validate: Download must remain disabled. Repeat using invalid UTF-8 byte FF.
4. Select Sample, begin delayed read, Clear, resolve read: input must remain empty and Download disabled. The same nine assertions pass on the review patch. Re-run with the real DOM and both languages, keyboard shortcut, repeated selection, download bytes and clipboard, plus the original viewport/theme/visual gates before considering promotion.

- Availability remains independent: anonymous direct GETs for [FreeJSONL](https://aipmandy.github.io/jsonl-validator/) and [FreeLocalAI](https://aipmandy.github.io/FreeLocalAI/) failed local DNS (curl 6 / HTTP 000); independent public reads also unavailable. Retain supplied successful observation 2026-12-12 03:25 Asia/Shanghai; new source hashes are not deployed HTML identities. Service target readable. No new browser/screenshots or traffic evidence (unknown). Historical P8 422 not re-triggered; [PR #3 old run](https://github.com/AIPMAndy/FreeSiteFactory/actions/runs/47900370244) still queued, zero jobs; no rerun. Portal push workflows returned mixed results for other tools, no specific FreeJSONL acceptance; FreeLocalAI push workflow query returned no runs. Do not infer deployment or outage.
- Factory main before this log `ad6220f49813996414cd192524f03a599db2f40f`; global plan v2.29; prior factory and global-upgrade runs completed. Rechecked latest main on both upstreams before recording; leave their new source untouched to avoid overriding concurrent owner work. Rechecked [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) and [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) policies; Sites remains BLOCKED (no inventory/publish action, inherits Always ask, account entitlement/quota/Public permission unverified), [handoff](DEPLOY.md#chatgpt-sites-first). No paid purchase, new site, intentional CI dispatch or production deployment; this operation's incremental cash USD 0, account bill not independently read. Main Apple workflow ignores CHANGELOG-only pushes. Next: coordinate the exact new split editor regression with its authoritative source owner and independently retest before publication; preserve existing public URLs and all release gates. No assumption that any candidate is deployed.

## 2026-12-12 UTC — distinguish independently fingerprinted Air review artifacts

- Recovered and independently fingerprinted two exported HTML artifacts for offline review only: earlier brand revision `b3d9251d636977977a9701d56bfb5b3d1beea6de` (15,058 bytes; SHA-256 `afeffe45ff9a91c5b5cd66165ffd3e9fa8bb263350ddc9c99957560b8d6d0e84`) and later line-diagnostics revision `e93da05511528095a72c163eea0a38f5302cbeed` (16,240 bytes; SHA-256 `e23a5db84f9e8d401c1e4aa1e0a68809c6a62fda6ff620679a2175c566d5008b`). Both exact hashes match their dated local review receipt. These are Git **blob** identities, not source commits. Neither is the historical reproducible fixture `94af87746e4dbb9df9d7e2f9560d027730808e9f` or current production blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`. Exact blob lookups in this factory returned 404 for both Air exports; authoritative source commit/branch and generation chain remain unconfirmed. No exported artifact or private review material is published here.
- New offline checks on both exact exports passed Git blob/SHA-256 identity, static canonical, readonly WeChat ID, exact personal/company/service hrefs, single primary button, expected diagnostic disclosure delta and Node syntax checks for all four inline scripts. The dated local review receipt for the newer revision reports Chromium testing at 320/390/1280px in both themes, 317 assertions, 112 race scenarios and 12 successful/12 denied clipboard checks. This is prior local evidence, not a fresh test here or a public/physical-device pass. Fresh Chromium navigation to the local test origin was blocked by administrator policy (0/16 attempted viewport/theme cases reached the page); no new browser interaction or screenshots. Do not bypass that restriction or promote either export.
- Production source read-back unchanged: [FreeJSONL](https://aipmandy.github.io/jsonl-validator/) blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`, [FreeLocalAI](https://aipmandy.github.io/FreeLocalAI/) blob `c5ef4c5308d422c11701bd538f20e7c6304d66b9`. Both source canonicals match and the exact service URL remains absent; target service page readable. Current local HTTPS checks failed DNS; one independent public read per site also unavailable. Retain the last supplied anonymous HTTP/canonical observation around 2026-12-12 03:25 Asia/Shanghai; no outage inference. Historical P8 commit lookup 422 and [PR #3](https://github.com/AIPMAndy/FreeSiteFactory/pull/3) run [47900370244](https://github.com/AIPMAndy/FreeSiteFactory/actions/runs/47900370244) queued with zero jobs are separate from public availability. No rerun or merge.
- Factory pre-edit main `fa8232959d20e21468aaf0f743144c3dfce021a9`; global plan v2.29; [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) policies rechecked. Sites still BLOCKED: inventory/publishing action absent, account quota/public permission unverified; [handoff](DEPLOY.md#chatgpt-sites-first). No paid purchases, production edits, deployments, new sites or intentional CI dispatch; incremental cash USD 0 for this operation, account billing not independently checked, traffic unknown. Next: reconcile the exact newer export against the authoritative source and immutable build, then independently review it in an authorized browser environment; retain every original release gate and existing canonical.

## 2026-12-11 UTC — separate origin observations from candidate release

- Retain the dated production baseline supplied by the owner: an independent anonymous public read around 2026-12-12 03:25 Asia/Shanghai (2026-12-11 19:25 UTC) reported HTTP 200 for [FreeJSONL](https://aipmandy.github.io/jsonl-validator/), [FreeLocalAI](https://aipmandy.github.io/FreeLocalAI/) and the portal sitemap index. Both canonicals matched their existing entry URLs; the exact service link was missing from both and the service target returned 200. This is an owner-supplied observation, not a fresh measurement by this maintenance run.
- Fresh source read-back: FreeJSONL HTML blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780` and FreeLocalAI HTML blob `c5ef4c5308d422c11701bd538f20e7c6304d66b9` unchanged; both source canonicals match the recorded URLs and the exact service link remains absent. The local FreeJSONL HTTPS probe failed DNS; a single independent web retrieval attempt for each origin was unavailable. Do not interpret either failure as downtime or supersede the dated baseline. No fresh anonymous HTTP/byte receipt, rendered brand checks, browser functionality or screenshots in this run; historical LIVE state unchanged. Real traffic unknown.
- Future checks: distinguish source bytes, dated anonymous HTTP/canonical observations, current browser evidence, and immutable P8 candidate acceptance. On local DNS failure try the available independent public read once; if successful, scope the failure to the execution environment. If unavailable and the source/PR are unchanged, retain the existing observation and avoid repeat alerts or duplicate CI diagnosis. No release gate, primary URL, source repository or status is changed by this protocol.
- Re-read factory PLAN, README, REGISTRY, DEPLOY, renderer and [global plan v2.26](https://github.com/AIPMAndy/AIPMAndy/blob/main/docs/site-upgrade/PLAN.md). Prior factory and global upgrade runs completed. Main before this documentation entry: `b9fa01900fc0d34ad9dc2746f055f4b03d9df777`. PR #3 remains open, mergeable reported false in this check, old run 47900370244 still returns zero jobs; main run 48764374735 returns zero artifacts. Original P8 commit lookup still returns 422. No rerun, merge, production edits or deployment.
- Official [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) and [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) policy pages rechecked. Sites permission inherits Always ask; no inventory/publish action available and account quota/Public permission unknown, BLOCKED ([handoff](DEPLOY.md#chatgpt-sites-first)). No paid purchases or intentional new CI triggers. Incremental cash for this operation USD 0, account billing not independently checked. Next: use the immutable four-stage review handoff and independently reconcile the P8 source before any authorized release.

## 2026-12-11 UTC — fix stale P8 review handoff

- Fixed the review branch README that previously instructed reviewers to test only the intermediate clipboard artifact. [Review-only documentation commit](https://github.com/AIPMAndy/FreeSiteFactory/commit/6ff42aac00b4d0df243181c85176940fe0b97364) identifies the immutable four-stage build source `a7616f80006fdfe3077d9e87885bb6cda4c5cf95`, expected final HTML blob `94af87746e4dbb9df9d7e2f9560d027730808e9f`, exact commands and the outstanding visual/clipboard/public gates. No production or executable files changed. No authorization to release.
- Re-read PLAN, README, REGISTRY, DEPLOY, factory renderer and global plan v2.26; previous factory and global upgrade tasks completed. GitHub read-back matched 7/7 pinned build inputs, four regression script paths/CLI signatures and the final visual adapter hash. Local Bash syntax check passed; committed README and changed-file list verified. No new full-chain build, browser execution or screenshots; historical CI run 48764374735 still has zero artifacts. PR #3's run 47900370244 remains queued with zero jobs; no duplicate run or merge. Original P8 commits `6d85ff289d4941a8ebd68505923f06bae4b4f0fc` and `2f4aca6101412b7a3f577082b488802668adcad4` still return 422, so full source reconciliation remains BLOCKED.
- [FreeJSONL](https://aipmandy.github.io/jsonl-validator/) portal source commit `c05d317b634f1fe25802628379527974f4563183`, HTML blob `3a1c1c666f5c40df687e1f25fcdd77ac0f57e780`; [FreeLocalAI](https://aipmandy.github.io/FreeLocalAI/) source commit `5d4a52facf30416dcfdae999474216ebd9ae673d`, HTML blob `c5ef4c5308d422c11701bd538f20e7c6304d66b9`. Both source files retain the three core brand strings and lack the exact service URL; not rendered evidence. Anonymous HTTPS curl failed DNS (exit 6 / HTTP 000), and web retrieval was unavailable. No outage inference, no new public browser receipt; historical LIVE status unchanged. Real traffic unknown.
- Rechecked official [Sites](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites), [Cloudflare static assets](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) policies. Sites permission inherits Always ask; no inventory or publish action available; entitlement, capacity and Public permission unknown. Sites BLOCKED; [Work/@Sites handoff](DEPLOY.md#chatgpt-sites-first). No purchases, deployment, new sites or intentional CI trigger. Incremental cash spend for this operation USD 0; account bill not independently verified. Main workflow ignores CHANGELOG-only pushes. Next: run the updated handoff on an authorized browser-enabled machine, reconcile original source, and satisfy all release gates; do not promote the candidate solely because the pins match.
