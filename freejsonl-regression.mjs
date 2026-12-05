// Offline regression against reviewed FreeJSONL single-file HTML; not a browser or deployment test.
// Usage: node freejsonl-regression.mjs <reviewed-html> <expected-git-blob-sha>
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';

const [path, expected] = process.argv.slice(2);
if (!path || !/^[a-f0-9]{40}$/.test(expected || '')) throw Error('Expected HTML path and reviewed Git blob SHA');
const bytes = readFileSync(path);
const sha = createHash('sha1').update(`blob ${bytes.length}\0`).update(bytes).digest('hex');
assert.equal(sha, expected, 'Source identity mismatch');
const scripts = [...bytes.toString('utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length, 1, 'Expected one reviewed inline script');
const elements = new Map();
function get(id) {
  if (!elements.has(id)) elements.set(id, {value:'', textContent:'', disabled:false, listeners: new Map(), addEventListener(type, fn){this.listeners.set(type,fn)}});
  return elements.get(id);
}
vm.runInNewContext(scripts[0][1], {document:{getElementById:get}, TextEncoder, TextDecoder});
const input = get('input'), output = get('output'), status = get('status'), errors = get('errors');
function state(){return [input.value,output.value,status.textContent,errors.textContent,get('download').disabled,get('copy').disabled]}
const encode = value => new TextEncoder().encode(value).buffer;
function upload(value){const bytes=typeof value==='string'?encode(value):value;return get('file').onchange({target:{files:[{size:bytes.byteLength,arrayBuffer:async()=>bytes}]}})}
function pendingUpload(){let resolve,reject;const bytes=new Promise((yes,no)=>{resolve=yes;reject=no});const done=get('file').onchange({target:{files:[{size:2,arrayBuffer:()=>bytes}]}});return {done,resolve,reject}}
function validate(value){input.value=value;get('validate').onclick()}
validate('{"id":9007199254740993}\nnull\n42\n');
assert.equal(output.value, '[\n{"id":9007199254740993},\nnull,\n42\n]\n');
validate('{}\n{');assert.match(errors.textContent, /Line 2:/);assert.equal(get('download').disabled, true);
console.log('PASS: exact integer, scalars, malformed line and download guard (mock DOM)');
for (const value of ['{}\n\n{}','\uFEFF{}']) {validate(value);assert.equal(output.value,'');assert.equal(get('download').disabled,true);assert.equal(get('copy').disabled,true)}
await upload(new Uint8Array([0xc3,0x28]).buffer);assert.match(status.textContent,/Invalid UTF-8/);assert.equal(get('download').disabled,true);
await get('file').onchange({target:{files:[{size:5*1024*1024+1,arrayBuffer:()=>{throw Error('Oversized file must not be read')}}]}});assert.match(status.textContent,/File exceeds/);assert.equal(get('download').disabled,true);
console.log('PASS: blank line, BOM, invalid UTF-8 and oversized upload guards');
let old=pendingUpload();get('clear').onclick();const cleared=state();old.resolve(encode('{}'));await old.done;assert.deepEqual(state(),cleared,'Clear must invalidate pending successful reads');assert.equal(input.value,'');assert.equal(get('download').disabled,true);
console.log('PASS: Clear invalidates an in-flight upload');
old=pendingUpload();get('sample').onclick();const sample=state();old.resolve(encode('{}'));await old.done;assert.deepEqual(state(),sample,'Sample must invalidate previous upload');assert.match(output.value,/9007199254740993/);
old=pendingUpload();input.value='{"typed":true}';input.listeners.get('input')();const typed=state();old.resolve(encode('{}'));await old.done;assert.deepEqual(state(),typed,'Manual typing must invalidate previous upload');assert.equal(get('download').disabled,true);
old=pendingUpload();await upload('{"newer":true}');const newer=state();old.resolve(encode('{}'));await old.done;assert.deepEqual(state(),newer,'Second file must win over stale success');assert.equal(output.value,'[\n{"newer":true}\n]\n');
old=pendingUpload();await upload('{"latest":true}');const latest=state();old.reject(Error('stale read failed'));await old.done;assert.deepEqual(state(),latest,'Stale failure must not clear newer successful result');
console.log('PASS: sample, manual input, second upload and stale failure race guards');

get('sample').onclick();
old=pendingUpload();
assert.equal(input.value,'','New selection must not retain old input');
assert.equal(output.value,'','New selection must invalidate old output immediately');
assert.equal(get('download').disabled,true);
assert.equal(get('copy').disabled,true);
assert.match(status.textContent,/Reading file/);
get('validate').onclick();
assert.equal(get('download').disabled,true,'Validate while reading must not export the previous file');
old.resolve(encode('{"new":true}'));await old.done;
assert.equal(output.value,'[\n{"new":true}\n]\n');
get('sample').onclick();
old=pendingUpload();old.reject(Error('read failed'));await old.done;
assert.equal(input.value,'');
assert.equal(output.value,'');
assert.equal(get('download').disabled,true);
assert.match(status.textContent,/Invalid UTF-8/);
console.log('PASS: pending selection disables stale exports and failed selection leaves no old data');
