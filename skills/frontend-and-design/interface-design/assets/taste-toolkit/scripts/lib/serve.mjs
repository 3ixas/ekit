// tasteskill / serve — the throwaway local server that inspect.mjs and scenes.mjs open a page from.
// Adapted from taste-skill 2.6.0 (scripts/lib/serve.mjs, MIT, see LICENSE.txt).
//
// The page's own scripts can ask this server for anything, so it:
//   - listens on 127.0.0.1 only, answers GET and HEAD only, and only to a local host name;
//   - serves a file only when its real path, with every link followed, is inside the served folder;
//   - serves nothing hidden (a name starting with "."), except .well-known and the page's own folders;
//   - answers byte ranges for audio and video, which the browser needs to jump within a clip.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const MIME = {
  '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.otf': 'font/otf', '.mp4': 'video/mp4', '.webm': 'video/webm', '.mov': 'video/quicktime',
  '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.glb': 'model/gltf-binary',
  '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml', '.webmanifest': 'application/manifest+json',
};
const LOCAL_HOST = /^(127\.0\.0\.1|localhost|\[::1\])(:\d+)?$/i;
const WIN = process.platform === 'win32';
const inside = (p, dir) => { const r = path.relative(dir, p); return r === '' || (r !== '..' && !r.startsWith('..' + path.sep) && !path.isAbsolute(r)); };

// The real file a URL path names, or a status: 400 a bad path, 403 outside the folder, 404 hidden or missing.
function locate(folder, urlPath) {
  let p;
  try { p = decodeURIComponent(urlPath); } catch { return { status: 400 }; }
  if (p.includes('\0') || (WIN && /[\\:]/.test(p))) return { status: 400 };
  const wanted = path.resolve(folder.root, ...p.split('/').filter(Boolean));
  if (!inside(wanted, folder.root)) return { status: 403 };
  // A hidden folder is open only where the page itself lives in it.
  const hidden = (file, base, pageDirs) => path.relative(base, file).split(path.sep)
    .some((s, i, all) => s.startsWith('.') && s !== '.well-known' && !all.slice(0, i + 1).every((x, j) => x === pageDirs[j]));
  if (hidden(wanted, folder.root, folder.pageDirs)) return { status: 404 };
  let real;
  try {
    real = fs.realpathSync(wanted);
    if (fs.statSync(real).isDirectory()) real = fs.realpathSync(path.join(real, 'index.html'));
  } catch { return { status: 404 }; }
  if (!inside(real, folder.realRoot)) return { status: 403 };
  // A link with a plain name can still lead to a hidden file.
  if (hidden(real, folder.realRoot, folder.realPageDirs)) return { status: 404 };
  return { file: real };
}

// Open without following a link, and check that it is still the file that was located.
function openChecked(file) {
  const fd = fs.openSync(file, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0) | (fs.constants.O_NONBLOCK || 0));
  try {
    const open = fs.fstatSync(fd, { bigint: true }), named = fs.lstatSync(file, { bigint: true });
    if (!open.isFile() || open.ino !== named.ino || open.dev !== named.dev) throw new Error('changed');
    return { fd, size: Number(open.size) };
  } catch (error) { fs.closeSync(fd); throw error; }
}

// One byte range. undefined: none asked for or not understood, send the whole file. null: past the end.
function mediaRange(header, size) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(header || '');
  if (!match || (!match[1] && !match[2])) return undefined;
  const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
  const last = match[1] && match[2] ? Number(match[2]) : Infinity;
  if (last < start) return undefined;
  if (start >= size) return null;
  return { start, end: Math.min(last, size - 1) };
}

// Serve `root` for the page `file`. Resolves to { url, close }.
export async function servePage(root, file) {
  root = path.resolve(root); file = path.resolve(file);
  const dirs = (from, to) => path.relative(from, to).split(path.sep).filter(Boolean);
  const realRoot = fs.realpathSync(root);
  const pageDir = fs.statSync(file).isDirectory() ? file : path.dirname(file);
  const folder = { root, realRoot, pageDirs: dirs(root, pageDir), realPageDirs: dirs(realRoot, fs.realpathSync(pageDir)) };
  const pagePath = path.relative(root, file).split(path.sep).map(encodeURIComponent).join('/');
  // Without this, a refused page would be measured as an empty one.
  if (!locate(folder, pagePath).file) throw new Error(`The page is a link to a file outside ${root}, or a hidden file: ${file}. Check the file it points to instead.`);
  const server = http.createServer((req, res) => {
    const end = (code) => { res.writeHead(code, { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' }); res.end(); };
    if (req.method !== 'GET' && req.method !== 'HEAD') return end(405);
    if (!LOCAL_HOST.test(req.headers.host || '')) return end(403);
    let hit, open;
    try { hit = locate(folder, new URL(req.url, 'http://127.0.0.1').pathname); } catch { return end(400); }
    if (!hit.file) return end(hit.status);
    try { open = openChecked(hit.file); } catch { return end(404); }
    const head = { 'content-type': MIME[path.extname(hit.file).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' };
    let range;
    if (/^(audio|video)\//.test(head['content-type'])) {
      head['accept-ranges'] = 'bytes';
      if (req.method === 'GET' && req.headers['if-range'] === undefined) range = mediaRange(req.headers.range, open.size);
      if (range === null) { fs.closeSync(open.fd); res.writeHead(416, { ...head, 'content-range': `bytes */${open.size}`, 'content-length': 0 }); return res.end(); }
    }
    if (range) head['content-range'] = `bytes ${range.start}-${range.end}/${open.size}`;
    res.writeHead(range ? 206 : 200, { ...head, 'content-length': range ? range.end - range.start + 1 : open.size });
    if (req.method === 'HEAD') { fs.closeSync(open.fd); return res.end(); }
    const stream = fs.createReadStream(hit.file, { fd: open.fd, autoClose: true, ...range });
    stream.on('error', () => res.destroy());
    res.on('close', () => stream.destroy());
    stream.pipe(res);
  });
  await new Promise((done, fail) => { server.once('error', fail); server.listen(0, '127.0.0.1', done); });
  return {
    url: `http://127.0.0.1:${server.address().port}/${pagePath}`,
    close: () => { server.close(); server.closeAllConnections(); },
  };
}
