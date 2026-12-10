// Offline mock only. No browser, clipboard, network, or publication claim.
// Usage: node brand-regression.mjs shared|pilot <file> <git-blob-sha>
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';

const [mode, path, expected] = process.argv.slice(2);
assert.ok(['shared', 'pilot'].includes(mode) && path && /^[a-f0-9]{40}$/.test(expected || ''), 'Expected mode, source path and exact Git blob SHA');
const bytes = readFileSync(path);
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'), expected, 'Source identity mismatch');
const raw = bytes.toString('utf8');
const scripts = [...raw.matchAll(/<script\s+id="factory-brand-script">([\s\S]*?)<\/script>/g)];
if (mode === 'pilot') assert.equal(scripts.length, 1, 'Expected one pilot brand script');
const source = mode === 'shared' ? raw : scripts[0][1];
function setup(noClipboard = false) {
  let click, focus = 0, select = 0;
  const pending = [];
  const status = {textContent: ''};
  const id = {value: 'AIPMAndy', focus(){focus++}, select(){select++}};
  const button = {addEventListener(type, fn){assert.equal(type, 'click'); click = fn}};
  const document = {
    querySelector(key){return {'[data-asf-copy]': button, '[data-asf-status]': status}[key]},
    getElementById(key){return {'factory-wechat-copy': button, 'factory-wechat-status': status, 'factory-wechat-id': id}[key]}
  };
  const clipboard = {writeText(value){assert.equal(value, 'AIPMAndy'); return new Promise((resolve,reject)=>pending.push({resolve,reject}))}};
  vm.runInNewContext(source, {document, navigator: noClipboard ? {} : {clipboard}}, {timeout: 1000});
  assert.equal(typeof click, 'function');
  return {click:()=>click(), pending, status, sideEffects:()=>[focus,select]};
}
const success = /^WeChat ID copied\.$/;
const failure = /(?:manually|manual copy)/i;
const cases = [
  ['single success', async()=>{const x=setup();const p=x.click();x.pending[0].resolve();await p;assert.match(x.status.textContent,success);assert.deepEqual(x.sideEffects(),[0,0])}],
  ['single denial', async()=>{const x=setup();const p=x.click();x.pending[0].reject(Error('denied'));await p;assert.match(x.status.textContent,failure)}],
  ['missing clipboard API', async()=>{const x=setup(true);await x.click();assert.match(x.status.textContent,failure)}],
  ['latest success survives stale denial', async()=>{const x=setup();const a=x.click(),b=x.click();x.pending[1].resolve();await b;const snapshot=x.sideEffects();x.pending[0].reject(Error('stale denial'));await a;assert.match(x.status.textContent,success);assert.deepEqual(x.sideEffects(),snapshot)}],
  ['latest denial survives stale success', async()=>{const x=setup();const a=x.click(),b=x.click();x.pending[1].reject(Error('denied'));await b;const snapshot=x.sideEffects();x.pending[0].resolve();await a;assert.match(x.status.textContent,failure);assert.deepEqual(x.sideEffects(),snapshot)}],
  ['stale denial cannot steal focus while latest is pending', async()=>{const x=setup();const a=x.click(),b=x.click();x.pending[0].reject(Error('stale denial'));await a;const interim=[x.status.textContent,x.sideEffects()];x.pending[1].resolve();await b;assert.deepEqual(interim,['',[0,0]]);assert.match(x.status.textContent,success)}]
];
let failed=0;
for(const [name,test] of cases){try{await test();console.log('PASS: '+name)}catch(e){failed++;console.error('FAIL: '+name+' — '+e.message)}}
console.log((cases.length-failed)+'/'+cases.length+' passed (mock only)');
if(failed)process.exitCode=1;
