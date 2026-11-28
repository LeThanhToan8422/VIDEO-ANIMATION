import { defineConfig } from 'vite';
import fs from 'node:fs';
import path from 'node:path';

// Plugin nhỏ: nhận dữ liệu MP4 từ trình duyệt và ghi thẳng vào thư mục output/
function exportWriter() {
  const outDir = path.resolve('output');
  const open = new Map();
  const safe = n => (n || 'video.mp4').replace(/[^\w.\-]+/g, '_');
  return {
    name: 'toon-export-writer',
    configureServer(server) {
      server.middlewares.use('/api/export', (req, res) => {
        const url = new URL(req.url, 'http://x');
        const name = safe(url.searchParams.get('name'));
        const file = path.join(outDir, name);
        try {
          if (url.pathname === '/open') {
            fs.mkdirSync(outDir, { recursive: true });
            if (open.has(name)) fs.closeSync(open.get(name));
            open.set(name, fs.openSync(file, 'w'));
            res.end(JSON.stringify({ file }));
          } else if (url.pathname === '/write') {
            const pos = Number(url.searchParams.get('pos'));
            const parts = [];
            req.on('data', c => parts.push(c));
            req.on('end', () => {
              const buf = Buffer.concat(parts);
              fs.writeSync(open.get(name), buf, 0, buf.length, pos);
              res.end('ok');
            });
          } else if (url.pathname === '/close') {
            if (open.has(name)) { fs.closeSync(open.get(name)); open.delete(name); }
            res.end(JSON.stringify({ file }));
          } else { res.statusCode = 404; res.end(); }
        } catch (e) { res.statusCode = 500; res.end(String(e)); }
      });
    }
  };
}

export default defineConfig({
  plugins: [exportWriter()],
  server: { port: 5180, watch: { ignored: ['**/output/**'] } }
});
