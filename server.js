import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname);

const HOST = process.env.HOST || '127.0.0.1';
const PORT = Number(process.env.PORT || 3000);

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml'
};

export function resolveSafePath(rawUrl, rootDir = ROOT_DIR) {
  let reqPath;
  try {
    reqPath = decodeURIComponent((rawUrl || '/').split('?')[0]);
  } catch {
    return null;
  }
  if (reqPath.includes('\0')) return null;
  if (reqPath === '/') reqPath = '/index.html';
  const resolved = path.resolve(rootDir, '.' + (reqPath.startsWith('/') ? reqPath : '/' + reqPath));
  if (resolved !== rootDir && !resolved.startsWith(rootDir + path.sep)) {
    return null;
  }
  return resolved;
}

export function createServer(rootDir = ROOT_DIR) {
  return http.createServer((req, res) => {
    const filePath = resolveSafePath(req.url, rootDir);
    if (!filePath) {
      res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('403 Forbidden');
      return;
    }

    fs.readFile(filePath, (err, content) => {
      if (err) {
        if (err.code === 'ENOENT' || err.code === 'EISDIR') {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('404 Not Found');
        } else {
          res.writeHead(500);
          res.end(`Server Error: ${err.code}`);
        }
      } else {
        const ext = path.extname(filePath);
        const contentType = MIME_TYPES[ext] || 'application/octet-stream';
        res.writeHead(200, {
          'Content-Type': contentType,
          // 开发服务器：禁缓存，保证前端代码与连接组数据改动即时可见
          'Cache-Control': 'no-store'
        });
        res.end(content);
      }
    });
  });
}

if (process.argv[1] && path.resolve(process.argv[1]) === __filename) {
  const server = createServer();
  server.listen(PORT, HOST, () => {
    console.log(`\n======================================================`);
    console.log(`🎮 果蝇玩东方Project (Fly-Touhou) 仿真服务器已启动!`);
    console.log(`🌐 访问地址: http://${HOST}:${PORT}`);
    console.log(`======================================================\n`);
  });
}
