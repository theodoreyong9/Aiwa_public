#!/usr/bin/env node
// Photographs of people who work and succeed, from Wikimedia Commons (only CC0, public domain and CC BY are kept), for the film « Le recommencement ».
//   node fetch-images.mjs <out-dir> [per-query]
// Run on a GitHub runner (the session itself does not reach Commons). Each picture is saved at 1600 px wide with its own record: title, author, licence, page. The credits are printed
// in `credits.md`: CC BY asks for the author to be named. Nothing is looked at here: the contact sheet of the result is what chooses.
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const OUT = process.argv[2] || 'people';
const PER = Number(process.argv[3] || 6);
const MINW = Number(process.env.MINW || 1280);
const UA = 'aiwa-footage/1 (https://github.com/theodoreyong9/Aiwa_public)';
const KEEP = /^(cc0|public domain|pd[ -].*|cc[ -]by( [0-9.]+)?( [a-z]+)?|cc-by-[0-9.]+)$/i;
const NOT = /sa|nc|nd/i; // « CC BY-SA », « CC BY-NC »: not kept, the credit and the share-alike would follow the film
const QUERIES = process.env.QUERIES ? process.env.QUERIES.split('|') : [
  'workers at work', 'entrepreneur at work', 'market vendor selling', 'construction workers building', 'farmers harvesting', 'factory workers assembly line',
  'team celebrating success', 'graduation ceremony students', 'craftsman workshop', 'fishermen at work', 'engineers working together', 'women working together',
  'small business owner shop', 'bakery baker at work', 'tailor sewing workshop', 'crowd of people walking city street', 'office team meeting', 'doctors nurses at work',
  'teachers classroom students', 'artisans weaving', 'startup founders', 'port dockworkers', 'solar panel installers', 'street food seller',
];
const get = async (url) => { const r = await fetch(url, { headers: { 'User-Agent': UA } }); if (!r.ok) throw new Error(url + ': ' + r.status); return r; };
const api = (p) => 'https://commons.wikimedia.org/w/api.php?format=json&origin=*&' + p;

mkdirSync(OUT, { recursive: true });
const seen = new Set(); const rows = [];
for (const q of QUERIES) {
  let kept = 0;
  for (const prefix of ['incategory:"Featured pictures on Wikimedia Commons" ', 'incategory:"Quality images" ', 'incategory:"Valued images" ', '']) {
    if (kept >= PER) break;
    try {
      const j = await (await get(api('action=query&generator=search&gsrnamespace=6&gsrlimit=50&gsrsearch=' + encodeURIComponent(prefix + 'filetype:bitmap ' + q) + '&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=1600'))).json();
      const pages = Object.values(j.query?.pages || {}).sort((a, b) => (a.index || 0) - (b.index || 0));
      for (const p of pages) {
        if (kept >= PER) break;
        const ii = p.imageinfo?.[0]; if (!ii || seen.has(p.title)) continue;
        const md = ii.extmetadata || {}; const lic = (md.LicenseShortName?.value || '').replace(/<[^>]+>/g, '').trim();
        if (!KEEP.test(lic) || (/^cc/i.test(lic) && NOT.test(lic.replace(/^cc[ -]by/i, '')))) continue;
        if (!/jpe?g|png/.test(ii.mime || '') || ii.width < MINW || ii.height < MINW * 0.56 || ii.width < ii.height * 1.1) continue;   // wide pictures only: they fill the screen of the set
        const url = ii.thumburl || ii.url; const buf = Buffer.from(await (await get(url)).arrayBuffer());
        const name = String(rows.length + 1).padStart(3, '0') + '-' + q.replace(/[^a-z]+/gi, '-').toLowerCase() + '.jpg';
        writeFileSync(join(OUT, name), buf);
        const author = (md.Artist?.value || '').replace(/<[^>]+>/g, '').trim();
        rows.push({ file: name, query: q, title: p.title, licence: lic, author, page: ii.descriptionurl, width: ii.width, height: ii.height });
        seen.add(p.title); kept++;
      }
    } catch (e) { console.error('::warning::' + q + ': ' + e.message); }
    await new Promise((r) => setTimeout(r, 400));
  }
  console.log(q, '->', kept);
}
writeFileSync(join(OUT, 'index.json'), JSON.stringify(rows, null, 1));
writeFileSync(join(OUT, 'credits.md'), '# Credits of the photographs\n\n' + rows.map((r) => `- ${r.file}: « ${r.title.replace(/^File:/, '')} », ${r.author || 'unknown author'}, ${r.licence}, ${r.page}`).join('\n') + '\n');
console.log('pictures:', rows.length);
