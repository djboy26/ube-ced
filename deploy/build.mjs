// Vercel build step. Fetches the site from the public repo at a pinned commit, checks every file against the manifest's
// SHA-256 values, and writes the result to public/. Nothing is changed on the way: the pages carry their own head tags,
// and robots.txt, sitemap.xml and llms.txt are part of the site.
//
// To publish a new version: commit the new site/ with a fresh site/manifest.json, then put that commit's hash in COMMIT
// and the manifest's SHA-256 in MANIFEST below.
import { createHash } from 'node:crypto';
import { mkdir, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';

const COMMIT = '66265ac5bd0de47dad8e2572bdcdb489e1f19b5e';
const MANIFEST = '0dcb829969b3b855979282cd8f016eb329cb7bcd1a2b3a96f58c3aaecc2117d3';
const base = `https://raw.githubusercontent.com/djboy26/ube-ced/${COMMIT}/site/`;
console.log('commit', COMMIT, '| VERCEL_ENV =', process.env.VERCEL_ENV);

const sha = (buf) => createHash('sha256').update(buf).digest('hex');
async function get(name, want) {
  for (let attempt = 1; ; attempt++) {
    try {
      const r = await fetch(base + name.split('/').map(encodeURIComponent).join('/'));
      if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`);
      const buf = Buffer.from(await r.arrayBuffer());
      const got = sha(buf);
      if (got !== want) throw new Error(`${name}: sha256 is ${got}, expected ${want}`);
      return buf;
    } catch (e) {
      if (attempt >= 4) throw e;
      console.log('retry', attempt, e.message);
      await new Promise((res) => setTimeout(res, 1000 * attempt));
    }
  }
}

const manifestBuf = await get('manifest.json', MANIFEST);
const files = Object.entries(JSON.parse(manifestBuf.toString('utf8')));
let bytes = 0;
const queue = [...files];
await Promise.all(Array.from({ length: 6 }, async () => {
  for (let job; (job = queue.shift()); ) {
    const [name, want] = job;
    const buf = await get(name, want);
    await mkdir(dirname('public/' + name), { recursive: true });
    await writeFile('public/' + name, buf);
    bytes += buf.length;
  }
}));
console.log('wrote', files.length, 'files,', bytes, 'bytes, every one checked');
