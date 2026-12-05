// Offline guard for the factory's minimal Cloudflare assets-only build format.
// No deployment, account lookup, or guarantee of billing or content safety.
import {lstat, readdir, readFile, mkdir, mkdtemp, writeFile, rm, symlink} from 'node:fs/promises';
import {join, resolve} from 'node:path';
import {tmpdir} from 'node:os';
import assert from 'node:assert/strict';
const MAX_FILES = 20000, MAX_FILE_BYTES = 25 * 1024 * 1024;
function exactKeys(obj, keys) {
  return obj && typeof obj === 'object' && !Array.isArray(obj) && Object.keys(obj).sort().join(',') === [...keys].sort().join(',');
}
function checkConfig(c) {
  if (!exactKeys(c, ['name','compatibility_date','assets']) || !exactKeys(c.assets,['directory']) || c.assets.directory !== './public') throw Error('Expected factory assets-only config; no Worker, bindings, routes or extra options');
  if (typeof c.name !== 'string' || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(c.name) || c.name.length > 63) throw Error('Invalid Worker name');
  if (typeof c.compatibility_date !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(c.compatibility_date) || !Number.isFinite(Date.parse(c.compatibility_date)) || new Date(c.compatibility_date).toISOString().slice(0,10) !== c.compatibility_date) throw Error('Invalid compatibility date');
}
function checkName(name) {
  if (name.startsWith('.') || /^(?:_worker\.js|_routes\.json|_headers|_redirects|functions|node_modules|wrangler\.jsonc?|package(?:-lock)?\.json)$/i.test(name) || /\.(?:pem|key|p12|pfx)$/i.test(name)) throw Error('Unexpected or potentially sensitive entry: '+name);
}
// The factory emits a root index for a standalone Worker, not a subpath mount.
// This checks the factory's canonical markup convention, not arbitrary HTML.
function checkCanonical(html) {
  const matches = [...html.matchAll(/<link rel="canonical" href="([^"<>]+)">/g)];
  if (matches.length !== 1) throw Error('Expected exactly one factory canonical link');
  const raw = matches[0][1];
  if (!/^https:\/\/(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\/$/.test(raw)) throw Error('Standalone static deployment requires a root HTTPS canonical (no subpath)');
  const host = new URL(raw).hostname;
  if (/(^|\.)(example\.(com|org|net)|localhost|test|invalid|example)$/.test(host) || /^\d+(?:\.\d+){3}$/.test(host)) throw Error('Placeholder or IP canonical is not a deployment target');
}
async function inspect(root) {
  root = resolve(root);
  if (!(await lstat(root)).isDirectory()) throw Error('Build root must be a real directory');
  const names = (await readdir(root)).sort();
  if (names.join(',') !== 'public,wrangler.json') throw Error('Build root must contain only public/ and wrangler.json');
  const config = join(root,'wrangler.json');
  const stat = await lstat(config);
  if (!stat.isFile() || stat.size > 65536) throw Error('Invalid config file');
  const c = JSON.parse(await readFile(config,'utf8')); checkConfig(c);
  const dir = join(root,'public');
  if (!(await lstat(dir)).isDirectory()) throw Error('public must be a real directory');
  const index = await lstat(join(dir,'index.html'));
  if (!index.isFile() || index.size === 0) throw Error('Missing usable index.html');
  if (index.size > MAX_FILE_BYTES) throw Error('Cloudflare Free static asset limit exceeded');
  checkCanonical(await readFile(join(dir,'index.html'),'utf8'));
  let count=0, bytes=0;
  async function walk(path) {
    for (const name of await readdir(path)) {
      checkName(name);
      const p = join(path,name), s = await lstat(p);
      if (s.isDirectory()) await walk(p);
      else if (s.isFile()) {
        if (++count > MAX_FILES || s.size > MAX_FILE_BYTES) throw Error('Cloudflare Free static asset limit exceeded');
        bytes += s.size;
      } else throw Error('Symlink or non-regular entry rejected: '+name);
    }
  }
  await walk(dir);
  return {status:'STATIC_PREFLIGHT_PASS',worker:c.name,files:count,bytes,account_free_tier:'UNVERIFIED',deployment:'NOT_ATTEMPTED'};
}
async function test() {
  const root=await mkdtemp(join(tmpdir(),'site-factory-'));
  const dir=join(root,'public'), cfg=join(root,'wrangler.json');
  const good={name:'test-tool',compatibility_date:'2026-12-04',assets:{directory:'./public'}};
  try {
    const validHTML='<link rel="canonical" href="https://fixture.account.workers.dev/"><h1>Test</h1>';
    await mkdir(dir); await writeFile(join(dir,'index.html'),validHTML);
    await writeFile(cfg,JSON.stringify(good)); assert.equal((await inspect(root)).files,1);
    for (const c of [{...good,main:'worker.js'},{...good,kv_namespaces:[]},{...good,routes:[]},{...good,assets:{directory:'../public'}},{...good,assets:{directory:'./public',run_worker_first:true}},{...good,compatibility_date:'2026-02-30'}]) {
      await writeFile(cfg,JSON.stringify(c)); await assert.rejects(inspect(root));
    }
    await writeFile(cfg,JSON.stringify(good));
    for (const html of ['<h1>Missing</h1>', validHTML.replace('workers.dev/','workers.dev/tool/'), validHTML.replace('fixture.account.workers.dev','example.com'), validHTML.replace('https:','http:'), validHTML+validHTML]) {
      await writeFile(join(dir,'index.html'),html); await assert.rejects(inspect(root));
    }
    await writeFile(join(dir,'index.html'),validHTML);
    for (const name of ['.env','_worker.js','private.pem']) { const p=join(dir,name);await writeFile(p,'fixture');await assert.rejects(inspect(root));await rm(p); }
    const link=join(dir,'link.html'); await symlink(join(dir,'index.html'),link); await assert.rejects(inspect(root)); await rm(link);
    const big=join(dir,'big.txt'); await writeFile(big,Buffer.alloc(MAX_FILE_BYTES+1)); await assert.rejects(inspect(root)); await rm(big);
    await rm(join(dir,'index.html')); await assert.rejects(inspect(root));
    console.log('PASS: assets-only configuration, invalid dates, runtime/bindings/routes, path, root canonical (5 rejection cases), sensitive names, symlink, size and index guards');
  } finally { await rm(root,{recursive:true,force:true}); }
}
try {
  const args=process.argv.slice(2);
  if (args.length!==1) throw Error('Usage: node preflight.mjs --self-test | <build-directory>');
  if (args[0]==='--self-test') await test();
  else console.log(JSON.stringify(await inspect(args[0]),null,2));
} catch (e) { console.error('BLOCKED: '+e.message);process.exitCode=1; }
