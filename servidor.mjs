// Servidor local: node servidor.mjs [porta]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const raiz = path.dirname(fileURLToPath(import.meta.url)), porta = +process.argv[2] || 5198;
const tipos = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.glb': 'model/gltf-binary' };
http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(raiz, u.endsWith('/') ? u + 'index.html' : u);
  if (!f.startsWith(raiz) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end('404'); }
  const n = fs.statSync(f).size, cab = { 'Content-Type': tipos[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache', 'Accept-Ranges': 'bytes' };
  const m = /bytes=(\d*)-(\d*)/.exec(q.headers.range || '');          // vídeo pede em pedaços
  if (m) { const a = m[1] ? +m[1] : 0, b = m[2] ? Math.min(+m[2], n - 1) : n - 1; r.writeHead(206, { ...cab, 'Content-Range': `bytes ${a}-${b}/${n}`, 'Content-Length': b - a + 1 }); return fs.createReadStream(f, { start: a, end: b }).pipe(r); }
  r.writeHead(200, { ...cab, 'Content-Length': n }); fs.createReadStream(f).pipe(r);
}).listen(porta, '127.0.0.1', () => console.log('http://localhost:' + porta));
