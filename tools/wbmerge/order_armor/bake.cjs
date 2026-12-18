// Usage: node bake.cjs <new build directory containing input.json>
// Playwright uses an existing local Chromium. All materials stay on this PC.
'use strict';
const { chromium } = require('playwright');
const path = require('node:path'),
  fs = require('node:fs');
const work = path.resolve(process.argv[2]);
const input = JSON.parse(fs.readFileSync(path.join(work, 'input.json'), 'utf8'));
const out = path.join(work, 'maps');
fs.mkdirSync(out);
(async () => {
  const b = await chromium.launch({
    headless: true,
    args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-background-networking'],
  });
  try {
    const p = await b.newPage();
    await p.route('**/*', (route) => route.abort());
    await p.setContent('<canvas id="view" width="512" height="512"></canvas>');
    await p.evaluate((data) => {
      window.input = data;
    }, input);
    await p.addScriptTag({ path: path.join(__dirname, 'paint.js') });
    function dds(buf, header) {
      const n = 512,
        out = Buffer.alloc(174904); // 512-pixel BC1 + 10 mip levels
      Buffer.from(header, 'base64').copy(out, 0, 0, 128);
      out.writeUInt32LE(n, 12);
      out.writeUInt32LE(n, 16);
      out.writeUInt32LE((n * n) / 2, 20);
      out.writeUInt32LE(10, 28);
      let off = 128;
      // Dilate the islands before downsampling to avoid black edge bleed.
      for (let k = 0; k < 14; k++) {
        let cp = Buffer.from(buf);
        for (let i = 0; i < n * n; i++)
          if (!buf[4 * i + 3]) {
            for (let j of [i + 1, i - 1, i + n, i - n])
              if (buf[4 * j + 3]) {
                buf.copy(cp, i * 4, j * 4, j * 4 + 4);
                break;
              }
          }
        buf = cp;
      }
      const pk = (a) =>
        Math.round((a[0] * 31) / 255) * 2048 +
        Math.round((a[1] * 63) / 255) * 32 +
        Math.round((a[2] * 31) / 255);
      const un = (v) => [((v >> 11) * 255) / 31, (((v >> 5) & 63) * 255) / 63, ((v & 31) * 255) / 31];
      for (let w = n; w; w >>= 1) {
        for (let y = 0; y < w; y += 4)
          for (let x = 0; x < w; x += 4) {
            let l = 1e5,
              h = -1,
              a,
              b,
              t = [];
            for (let m = 0; m < 16; m++) {
              let z = 4 * (Math.min(y + (m >> 2), w - 1) * w + Math.min(x + (m & 3), w - 1)),
                px = [buf[z], buf[z + 1], buf[z + 2]],
                v = px[0] + px[1] * 1.65 + px[2] * 0.86;
              t.push(px);
              if (v < l) {
                l = v;
                a = pk(px);
              }
              if (v > h) {
                h = v;
                b = pk(px);
              }
            }
            if (a > b) [a, b] = [b, a];
            if (a === b) {
              if (b < 65535) b++;
              else a--;
            }
            const e = un(b),
              f = un(a),
              colors = [e, f, e.map((q, i) => (2 * q + f[i]) / 3), e.map((q, i) => (q + 2 * f[i]) / 3)];
            let bits = 0;
            for (let m = 0; m < 16; m++) {
              let best = 1e9,
                bi = 0;
              for (let k = 0; k < 4; k++) {
                let v = colors[k],
                  u = t[m],
                  ds = (v[0] - u[0]) ** 2 + (v[1] - u[1]) ** 2 + (v[2] - u[2]) ** 2;
                if (ds < best) {
                  best = ds;
                  bi = k;
                }
              }
              bits |= bi << (2 * m);
            }
            out.writeUInt16LE(b, off);
            out.writeUInt16LE(a, off + 2);
            out.writeUInt32LE(bits >>> 0, off + 4);
            off += 8;
          }
        for (let y = 0; y < w; y += 2)
          for (let x = 0; x < w; x += 2)
            for (let k = 0; k < 4; k++) {
              const p = 4 * (y * w + x) + k;
              buf[y * w + x * 2 + k] = Math.round(
                (buf[p] + buf[p + 4] + buf[p + 4 * w] + buf[p + 4 * w + 4]) / 4
              );
            }
      }
      if (out.length !== off) throw Error(off);
      return out;
    }
    for (let j = 0; j < 19; j++) {
      const detail = input.orders[j];
      for (let i of [725, 776])
        for (let spec of [0, 1]) {
          let { data, header } = await p.evaluate(
            ([j, i, spec]) => {
              draw(j, i, spec);
              let a = new Uint8Array(512 * 512 * 4);
              gl.readPixels(0, 0, 512, 512, gl.RGBA, gl.UNSIGNED_BYTE, a);
              if (gl.getError()) throw Error('WebGL');
              let str = '';
              for (let z = 0; z < a.length; z += 8192)
                str += String.fromCharCode(...a.subarray(z, z + 8192));
              return { data: btoa(str), header: T[i + '_0'].slice(0, 200) };
            },
            [j, i, spec]
          );
          let buf = Buffer.from(data, 'base64');
          if (!buf.some((x, i) => i % 4 === 0 && x > 20)) throw Error('blank ' + j);
          fs.writeFileSync(
            path.join(out, detail.slug + '_' + i + (spec ? '_s' : '') + '.dds'),
            dds(buf, header)
          );
        }
      console.log(detail.slug);
    }
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
