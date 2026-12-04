// Local check of worker.js: every file in site/ must be served byte-for-byte.
// Usage: node test.mjs
import { readFileSync, writeFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = new URL('.', import.meta.url).pathname;
const tmp = '/tmp/taigunotes_worker_test.mjs';
writeFileSync(tmp, readFileSync(join(root, 'worker.js'), 'utf8'));
const w = (await import(pathToFileURL(tmp).href + '?t=' + Date.now())).default;

const files = [];
(function walk(d) {
  for (const n of readdirSync(d)) {
    const p = join(d, n);
    statSync(p).isDirectory() ? walk(p) : files.push(p);
  }
})(join(root, 'site'));

let bad = 0;
for (const f of files) {
  let path = '/' + relative(join(root, 'site'), f).split('\\').join('/');
  if (path.endsWith('/index.html')) path = path.slice(0, -'index.html'.length);
  const r = await w.fetch(new Request('https://taigunotes.com' + path));
  const t = await r.text();
  const ok = r.status === 200 && t === readFileSync(f, 'utf8');
  if (!ok) { bad++; console.log('FAIL', r.status, path); }
}
const r404 = await w.fetch(new Request('https://taigunotes.com/no-such-page'));
if (r404.status !== 404) { bad++; console.log('FAIL 404 check', r404.status); }
const r301 = await w.fetch(new Request('https://taigunotes.com/about'));
if (r301.status !== 301) { bad++; console.log('FAIL 301 check', r301.status); }
const rw = await w.fetch(new Request('https://www.taigunotes.com/'));
if (rw.status !== 301) { bad++; console.log('FAIL www check', rw.status); }
console.log(bad ? `${bad} problem(s)` : `OK: ${files.length} pages served correctly`);
process.exit(bad ? 1 : 0);
