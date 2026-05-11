import { NextRequest, NextResponse } from "next/server";

// Generates a simple synthetic satellite-like image as a PNG buffer
// using raw pixel manipulation — no canvas/sharp dependency needed.

const SIZE = 256;

function clamp(v: number) {
  return Math.max(0, Math.min(255, Math.round(v)));
}

function buildPixels(hazard: string): Uint8Array {
  const pixels = new Uint8Array(SIZE * SIZE * 3);

  for (let y = 0; y < SIZE; y++) {
    for (let x = 0; x < SIZE; x++) {
      const idx = (y * SIZE + x) * 3;
      const cx = x - SIZE / 2;
      const cy = y - SIZE / 2;
      const dist = Math.sqrt(cx * cx + cy * cy);
      const noise = (Math.sin(x * 0.3) * Math.cos(y * 0.3) * 15);

      if (hazard === "heatwave") {
        const heat = clamp(255 - dist * 0.8 + noise);
        pixels[idx]     = clamp(heat + 80);          // R — hot red
        pixels[idx + 1] = clamp(heat * 0.3 + noise); // G
        pixels[idx + 2] = clamp(heat * 0.1);          // B
      } else if (hazard === "drought") {
        const brown = clamp(140 + noise);
        pixels[idx]     = clamp(brown + 20);  // R — earthy brown
        pixels[idx + 1] = clamp(brown - 20);  // G
        pixels[idx + 2] = clamp(brown - 60);  // B
        // Add crack lines
        if ((x + y) % 30 < 2 || (x - y + 256) % 40 < 2) {
          pixels[idx] = 60; pixels[idx + 1] = 40; pixels[idx + 2] = 20;
        }
      } else if (hazard === "flood") {
        // Blue water base with green land patches
        const isLand = (Math.sin(x * 0.08) * Math.cos(y * 0.08)) > 0.4;
        if (isLand) {
          pixels[idx] = clamp(80 + noise); pixels[idx + 1] = clamp(130 + noise); pixels[idx + 2] = clamp(60 + noise);
        } else {
          pixels[idx] = clamp(30 + noise * 0.5); pixels[idx + 1] = clamp(90 + noise); pixels[idx + 2] = clamp(180 + noise * 0.5);
        }
      } else if (hazard === "cyclone") {
        // Spiral cloud pattern
        const angle = Math.atan2(cy, cx);
        const spiral = Math.sin(dist * 0.15 - angle * 3);
        const cloud = clamp(160 + spiral * 60 + noise);
        pixels[idx] = cloud; pixels[idx + 1] = cloud; pixels[idx + 2] = clamp(cloud + 20);
        // Dark eye
        if (dist < 25) {
          pixels[idx] = 40; pixels[idx + 1] = 50; pixels[idx + 2] = 80;
        }
      }
    }
  }
  return pixels;
}

// Minimal PNG encoder (no dependencies)
function encodePNG(pixels: Uint8Array, width: number, height: number): Buffer {
  // Build raw image data with filter bytes
  const rowSize = width * 3;
  const rawData = new Uint8Array(height * (rowSize + 1));
  for (let y = 0; y < height; y++) {
    rawData[y * (rowSize + 1)] = 0; // filter type None
    rawData.set(pixels.subarray(y * rowSize, (y + 1) * rowSize), y * (rowSize + 1) + 1);
  }

  // zlib compress using Node's built-in zlib
  const zlib = require("zlib");
  const compressed: Buffer = zlib.deflateSync(Buffer.from(rawData), { level: 6 });

  function crc32(buf: Buffer): number {
    const table = new Uint32Array(256);
    for (let i = 0; i < 256; i++) {
      let c = i;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      table[i] = c;
    }
    let crc = 0xffffffff;
    for (const byte of buf) crc = table[(crc ^ byte) & 0xff] ^ (crc >>> 8);
    return (crc ^ 0xffffffff) >>> 0;
  }

  function chunk(type: string, data: Buffer): Buffer {
    const typeBytes = Buffer.from(type, "ascii");
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const crcInput = Buffer.concat([typeBytes, data]);
    const crcBuf = Buffer.alloc(4); crcBuf.writeUInt32BE(crc32(crcInput));
    return Buffer.concat([len, typeBytes, data, crcBuf]);
  }

  const signature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

  const ihdrData = Buffer.alloc(13);
  ihdrData.writeUInt32BE(width, 0);
  ihdrData.writeUInt32BE(height, 4);
  ihdrData[8] = 8;  // bit depth
  ihdrData[9] = 2;  // color type RGB
  ihdrData[10] = 0; ihdrData[11] = 0; ihdrData[12] = 0;

  const ihdr = chunk("IHDR", ihdrData);
  const idat = chunk("IDAT", compressed);
  const iend = chunk("IEND", Buffer.alloc(0));

  return Buffer.concat([signature, ihdr, idat, iend]);
}

export async function GET(req: NextRequest) {
  const hazard = req.nextUrl.searchParams.get("hazard") ?? "heatwave";
  const validHazards = ["heatwave", "drought", "flood", "cyclone"];
  const safeHazard = validHazards.includes(hazard) ? hazard : "heatwave";

  const pixels = buildPixels(safeHazard);
  const png = encodePNG(pixels, SIZE, SIZE);

  return new NextResponse(png.buffer as ArrayBuffer, {
    headers: {
      "Content-Type": "image/png",
      "Content-Disposition": `inline; filename="demo_${safeHazard}.png"`,
      "Cache-Control": "public, max-age=3600",
    },
  });
}
