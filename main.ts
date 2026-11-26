// Entry for make.fun news-image-20261126: "Sum up 26 November's world news
// in one image". build_front.py renders the front page into entry.png
// (1024x1024, a JPEG under 1 MiB). This program is the whole entrypoint:
// it checks the image is a complete JPEG of the right size and copies it
// to the output directory, so the grader's two runs write identical bytes.
//
// Local run:
//   python3 build_front.py && mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const data = readFileSync(source);

const SOI = data[0] === 0xff && data[1] === 0xd8;
const EOI = data[data.length - 2] === 0xff && data[data.length - 1] === 0xd9;
if (!SOI || !EOI) {
  throw new Error('entry.png is not a complete JPEG (missing start/end marker)');
}
if (data.length > 1048576) {
  throw new Error(`entry.png is ${data.length} bytes, over the 1 MiB gate`);
}

// Find the frame header (SOF0 or SOF2) and confirm the pixel size.
let offset = 2;
let dims = null;
while (offset + 9 <= data.length) {
  if (data[offset] !== 0xff) throw new Error('entry.png has a broken JPEG marker');
  const kind = data[offset + 1];
  if (kind === 0xc0 || kind === 0xc2) {
    dims = [data.readUInt16BE(offset + 7), data.readUInt16BE(offset + 5)];
    break;
  }
  offset += 2 + data.readUInt16BE(offset + 2);
}
if (!dims || dims[0] !== 1024 || dims[1] !== 1024) {
  throw new Error(`entry.png is ${dims ? dims.join('x') : 'unknown size'}, expected 1024x1024`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(source, join(outDir, 'entry.png'));
