// News-image entry program (Node 22, standard library only).
// Copies the entry.png beside this file to the output directory and
// warns on stderr when the picture breaks the gate limits
// (at most 1 MiB, at most 1024 by 1024 pixels).
// Run locally as: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, openSync, readSync, statSync } from "node:fs";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

function pngSize(fd) {
  const head = Buffer.alloc(33);
  if (readSync(fd, head, 0, 33, 0) < 33) return null;
  if (head.readUInt32BE(0) !== 0x89504e47) return null; // not a PNG
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
}

function jpegSize(fd) {
  const head = Buffer.alloc(2);
  if (readSync(fd, head, 0, 2, 0) < 2) return null;
  if (head[0] !== 0xff || head[1] !== 0xd8) return null; // not a JPEG
  let off = 2;
  const seg = Buffer.alloc(9);
  for (;;) {
    if (readSync(fd, seg, 0, 4, off) < 4) return null;
    if (seg[0] !== 0xff) return null;
    const len = seg.readUInt16BE(2);
    const marker = seg[1];
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4
        && marker !== 0xc8 && marker !== 0xcc) {
      if (readSync(fd, seg, 0, 5, off + 4) < 5) return null;
      return { height: seg.readUInt16BE(1), width: seg.readUInt16BE(3) };
    }
    off += 2 + len;
  }
}

const bytes = statSync(SRC).size;
const fd = openSync(SRC, "r");
const dims = pngSize(fd) ?? jpegSize(fd);
if (bytes > MAX_BYTES) {
  console.error(`picture cap: ${bytes.toLocaleString("en-US")} bytes, `
    + `over the ${MAX_BYTES.toLocaleString("en-US")} byte limit`);
}
if (!dims) {
  console.error("picture: entry.png is neither a PNG nor a JPEG");
} else if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
  console.error(`picture: ${dims.width} by ${dims.height} pixels, `
    + `over the ${MAX_SIDE} by ${MAX_SIDE} limit`);
}
if (!existsSync(OUT_DIR)) mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, join(OUT_DIR, "entry.png"));
