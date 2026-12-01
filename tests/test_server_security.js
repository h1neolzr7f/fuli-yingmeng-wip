import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { createServer, resolveSafePath } from '../server.js';

function rawGet(port, rawPath) {
  return new Promise((resolve, reject) => {
    const req = http.request({ host: '127.0.0.1', port, path: rawPath, method: 'GET' }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, body: Buffer.concat(chunks).toString('utf8') }));
    });
    req.on('error', reject);
    req.end();
  });
}

test('resolveSafePath rejects traversal and null bytes', () => {
  assert.equal(resolveSafePath('/../../etc/passwd', '/tmp/root'), null);
  assert.equal(resolveSafePath('/%2e%2e/%2e%2e/etc/passwd', '/tmp/root'), null);
  assert.equal(resolveSafePath('/index.html%00.png', '/tmp/root'), null);
  assert.equal(resolveSafePath('/', '/tmp/root'), '/tmp/root/index.html');
});

test('HTTP server serves index.html and blocks directory traversal with 403', async () => {
  const srv = createServer();
  await new Promise((r) => srv.listen(0, '127.0.0.1', r));
  const { port } = srv.address();
  try {
    const ok = await rawGet(port, '/');
    assert.equal(ok.status, 200);
    assert.ok(ok.body.includes('<!DOCTYPE html>') || ok.body.includes('<html'));

    const missing = await rawGet(port, '/definitely-does-not-exist-xyz');
    assert.equal(missing.status, 404);

    for (const evil of ['/../../etc/passwd', '/%2e%2e/%2e%2e/etc/passwd', '/..%2f..%2fetc/passwd']) {
      const res = await rawGet(port, evil);
      assert.equal(res.status, 403, `expected 403 for ${evil}, got ${res.status}`);
    }
  } finally {
    srv.close();
  }
});
