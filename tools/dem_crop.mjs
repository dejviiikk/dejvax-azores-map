// Merge/crop Copernicus GLO-30 GeoTIFF tiles into one Esri ASCII grid the ETS2 MCP accepts (<= 4,000,000 cells).
// Usage: node tools/dem_crop.mjs <out.asc> <south> <north> <west> <east> <tile1.tif> [tile2.tif ...]
// Uses the `geotiff` package from the ETS2 MCP checkout (pass its node_modules via NODE_PATH or run from there).
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(process.env.ETS2_MCP_DIR ? process.env.ETS2_MCP_DIR + '/package.json' : import.meta.url);
const { fromArrayBuffer } = require('geotiff');
const [out, s, n, w, e, ...tiles] = process.argv.slice(2);
const [south, north, west, east] = [s, n, w, e].map(Number);
if (!out || tiles.length === 0 || [south, north, west, east].some(Number.isNaN)) { console.error('bad arguments'); process.exit(2); }
const imgs = [];
for (const t of tiles) {
  const b = readFileSync(t); const img = await (await fromArrayBuffer(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength))).getImage();
  const [ox, oy] = img.getOrigin(); const [dx, dyRaw] = img.getResolution(); const dy = Math.abs(dyRaw);
  imgs.push({ img, ox, oy, dx, dy, cols: img.getWidth(), rows: img.getHeight() });
}
const dx = imgs[0].dx, dy = imgs[0].dy;
const cols = Math.round((east - west) / dx), rows = Math.round((north - south) / dy);
if (cols * rows > 4_000_000) { console.error(`too many cells: ${cols * rows}`); process.exit(3); }
const grid = new Float32Array(cols * rows).fill(-9999);
for (const t of imgs) {
  const c0 = Math.max(0, Math.round((t.ox - west) / dx)), c1 = Math.min(cols, Math.round((t.ox + t.cols * dx - west) / dx));
  const r0 = Math.max(0, Math.round((north - t.oy) / dy)), r1 = Math.min(rows, Math.round((north - (t.oy - t.rows * t.dy)) / dy));
  if (c1 <= c0 || r1 <= r0) continue;
  const sc0 = Math.round((west + c0 * dx - t.ox) / dx), sr0 = Math.round((t.oy - (north - r0 * dy)) / t.dy);
  const win = [sc0, sr0, sc0 + (c1 - c0), sr0 + (r1 - r0)];
  const data = await t.img.readRasters({ window: win, samples: [0], interleave: true });
  for (let r = 0; r < r1 - r0; r++) for (let c = 0; c < c1 - c0; c++) grid[(r0 + r) * cols + c0 + c] = data[r * (c1 - c0) + c];
}
const lines = [`ncols ${cols}`, `nrows ${rows}`, `xllcorner ${west}`, `yllcorner ${south}`, `cellsize ${dx}`, 'NODATA_value -9999'];
for (let r = 0; r < rows; r++) lines.push(Array.from(grid.subarray(r * cols, (r + 1) * cols), v => v.toFixed(1)).join(' '));
writeFileSync(out, lines.join('\n') + '\n');
console.log(`wrote ${out}: ${cols}x${rows}`);
