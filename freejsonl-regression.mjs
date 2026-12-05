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
  if (!elements.has(id)) elements.set(id, {value:'', textContent:'', disabled:false, addEventListener(){}});
  return elements.get(id);
}
vm.runInNewContext(scripts[0][1], {document:{getElementById:get}, TextEncoder, TextDecoder});
get('input').value = '{"id":9007199254740993}\nnull\n42\n';
get('validate').onclick();
assert.equal(get('output').value, '[\n{"id":9007199254740993},\nnull,\n42\n]\n');
get('input').value = '{}\n{';
get('validate').onclick();
assert.match(get('errors').textContent, /Line 2:/);
assert.equal(get('download').disabled, true);
console.log('PASS: exact integer, scalars, malformed line and download guard (mock DOM)');
let finish;
const pendingBytes = new Promise(resolve => {finish = resolve;});
const pending = get('file').onchange({target:{files:[{size:2, arrayBuffer:()=>pendingBytes}]}});
get('clear').onclick();
assert.equal(get('input').value, '');
finish(new TextEncoder().encode('{}').buffer);
await pending;
assert.equal(get('input').value, '', 'Pending file read must not repopulate input after Clear');
assert.equal(get('output').value, '');
assert.equal(get('download').disabled, true);
console.log('PASS: Clear invalidates an in-flight upload');
