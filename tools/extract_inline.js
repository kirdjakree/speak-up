// Pulls the starter conversations written inside index.html (const DATA=[ ... and MORE) into tools/work/inline.json.
// Usage (from the repo root):  node tools/extract_inline.js
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const lines = fs.readFileSync(path.join(root, 'index.html'), 'utf8').split('\n');
const start = lines.findIndex(l => l.startsWith('const DATA=['));
const end = lines.findIndex((l, i) => i > start && l.startsWith('for(const k in MORE)'));
if (start < 0 || end < 0) throw new Error('Could not find the DATA / MORE block in index.html');
const code = lines.slice(start, end + 1).join('\n') + '\nreturn DATA.map(d=>({lv:d.lv,topics:d.topics}));';
const data = new Function(code)();
fs.mkdirSync(path.join(__dirname, 'work'), { recursive: true });
fs.writeFileSync(path.join(__dirname, 'work', 'inline.json'), JSON.stringify(data));
console.log('levels:', data.map(d => `${d.lv}=${d.topics.length}`).join(' '));
