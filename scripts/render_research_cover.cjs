#!/usr/bin/env node
/* Deterministic editorial cover layout. Run with Node 20+, sharp and Open Sans installed. */
const sharp = require("sharp");
const fs = require("node:fs/promises");
const path = require("node:path");

const W = 1200,
  H = 630,
  PAD = 54,
  PHOTO_X = 720,
  TEXT_WIDTH = 650;
const COLORS = { background: "#14201F", title: "#F2F2EA", category: "#90D4B7", meta: "#D5DED9" };
const FONT = "Open Sans";
const MONTHS = {
  en: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
  tr: ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
};
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function formatDate(iso, lang) {
  const m = /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/.exec(iso);
  if (!m || !MONTHS[lang] || !MONTHS[lang][+m[2] - 1]) throw Error("Invalid publication date or language");
  const d = new Date(iso + "T00:00:00Z");
  if (Number.isNaN(d.valueOf()) || d.toISOString().slice(0, 10) !== iso) throw Error("Invalid publication date");
  return `${+m[3]} ${MONTHS[lang][+m[2] - 1]} ${m[1]}`;
}
function renderedText(s, size, weight, color) {
  return sharp({ text: { text: `<span foreground="${color}">${esc(s)}</span>`, font: `${FONT} ${weight} ${size}`, dpi: 72, rgba: true } });
}
async function width(s, size, weight = "Bold") {
  return (await renderedText(s, size, weight, COLORS.title).metadata()).width;
}
async function wrapTitle(title, size = 56) {
  let lines = [],
    line = "";
  for (const word of title.trim().split(/\s+/)) {
    const proposed = line ? line + " " + word : word;
    if ((await width(proposed, size)) <= TEXT_WIDTH) line = proposed;
    else {
      if (!line || (await width(word, size)) > TEXT_WIDTH) throw Error("Overlong word: " + word);
      lines.push(line);
      line = word;
    }
  }
  if (line) lines.push(line);
  // Avoid a one-word final line if the preceding line has room to rebalance.
  if (lines.length > 1 && !lines.at(-1).includes(" ")) {
    const prev = lines.at(-2).split(" "),
      last = lines.at(-1);
    if (prev.length >= 3 && (await width(prev.at(-1) + " " + last, size)) <= TEXT_WIDTH) {
      lines[lines.length - 2] = prev.slice(0, -1).join(" ");
      lines[lines.length - 1] = prev.at(-1) + " " + last;
    }
  }
  if (lines.length > 5) throw Error("Title exceeds five lines: " + title);
  return lines;
}

async function makeCover({ image, title, category, date, lang, output, cropRight = false }) {
  if (!title || !category || !["en", "tr"].includes(lang)) throw Error("Missing cover metadata");
  const { width: iw, height: ih } = await sharp(image).metadata();
  let photo = sharp(image);
  if (cropRight) {
    // Migration only: the legacy image already has type baked into its left panel.
    const left = Math.floor(iw * 0.6);
    photo = photo.extract({ left, top: 0, width: iw - left, height: ih });
  }
  const art = await photo
    .resize(W - PHOTO_X, H, { fit: "cover", position: "centre" })
    .png()
    .toBuffer();
  const panel = Buffer.from(
    `<svg width="${W}" height="${H}"><defs><linearGradient id="fade"><stop stop-color="${COLORS.background}"/><stop offset="1" stop-color="${COLORS.background}" stop-opacity="0"/></linearGradient></defs><rect x="${PHOTO_X}" width="52" height="${H}" fill="url(#fade)"/><rect x="${PAD}" y="102" width="76" height="5" rx="2.5" fill="#73C2A0"/></svg>`
  );
  const parts = [
    { input: art, left: PHOTO_X, top: 0 },
    { input: panel, left: 0, top: 0 },
  ];
  async function put(s, size, weight, color, y) {
    const text = renderedText(s, size, weight, color);
    const { width: w, height: h } = await text.metadata();
    if (w > TEXT_WIDTH || y + h > H) throw Error(`Text exceeds allowed area: ${s} (${w}x${h})`);
    parts.push({ input: await text.png().toBuffer(), left: PAD, top: y });
  }
  // Same family, weight, size and anchor for every cover, including Turkish.
  await put(lang === "tr" ? "ARAŞTIRMA NOTU" : "RESEARCH NOTE", 29, "Bold", COLORS.meta, 53);
  const lines = await wrapTitle(title, 56);
  const blockH = (lines.length - 1) * 67 + 59;
  const top = 132 + Math.max(0, Math.floor((322 - blockH) / 2));
  for (let i = 0; i < lines.length; i++) await put(lines[i], 56, "Bold", COLORS.title, top + i * 67);
  await put(category, 34, "Semi-Bold", COLORS.category, 499);
  await put(formatDate(date, lang) + "  ·  Burak Öçlü", 32, "Regular", COLORS.meta, 558);
  const rendered = await sharp({ create: { width: W, height: H, channels: 3, background: COLORS.background } })
    .composite(parts)
    .png()
    .toBuffer();
  await fs.mkdir(path.dirname(output), { recursive: true });
  for (const [format, limit, start] of [
    ["webp", 80000, 84],
    ["jpeg", 150000, 88],
  ]) {
    let quality = start,
      data;
    while (quality >= 45) {
      const pipeline = sharp(rendered);
      data = await (format === "webp" ? pipeline.webp({ quality, effort: 6 }) : pipeline.jpeg({ quality, mozjpeg: true })).toBuffer();
      if (data.length <= limit) break;
      quality -= 3;
    }
    if (data.length > limit) throw Error("Cover exceeds size limit: " + output);
    await fs.writeFile(output + "." + (format === "jpeg" ? "jpg" : "webp"), data);
  }
  return { title, lang, lines };
}

module.exports = { makeCover, wrapTitle, formatDate };
if (require.main === module) {
  const [image, title, category, date, lang, output, ...flags] = process.argv.slice(2);
  if (!output) {
    console.error("Usage: node scripts/render_research_cover.cjs IMAGE TITLE CATEGORY YYYY-MM-DD en|tr OUTPUT_STEM [--crop-right]");
    process.exit(2);
  }
  makeCover({ image, title, category, date, lang, output, cropRight: flags.includes("--crop-right") })
    .then(console.log)
    .catch((e) => {
      console.error(e);
      process.exit(1);
    });
}
