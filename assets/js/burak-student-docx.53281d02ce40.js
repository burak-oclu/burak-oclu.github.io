/* Local DOCX reader: bounded ZIP decompression and plain-text XML only. */
(function () {
  "use strict";
  const MAX_FILE = 20 * 1024 * 1024,
    MAX_XML = 24 * 1024 * 1024,
    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main";
  const fail = () => {
    throw Error("INVALID_DOCX");
  };
  async function readZip(file) {
    if (file.size > MAX_FILE || file.size < 22) fail();
    const bytes = new Uint8Array(await file.arrayBuffer()),
      d = new DataView(bytes.buffer);
    const u16 = (i) => d.getUint16(i, true),
      u32 = (i) => d.getUint32(i, true);
    let end = -1;
    for (let i = bytes.length - 22; i >= Math.max(0, bytes.length - 65557); i--)
      if (u32(i) === 0x06054b50 && i + 22 + u16(i + 20) === bytes.length) {
        end = i;
        break;
      }
    if (end < 0 || u16(end + 4) || u16(end + 6) || u16(end + 8) !== u16(end + 10)) fail();
    const n = u16(end + 10),
      len = u32(end + 12),
      start = u32(end + 16);
    if (n > 10000 || start + len > end) fail();
    let pos = start;
    const found = new Map(),
      decoder = new TextDecoder();
    for (let i = 0; i < n; i++) {
      if (pos + 46 > start + len || u32(pos) !== 0x02014b50) fail();
      const flags = u16(pos + 8),
        method = u16(pos + 10),
        packed = u32(pos + 20),
        size = u32(pos + 24),
        nameLen = u16(pos + 28),
        extra = u16(pos + 30),
        comment = u16(pos + 32),
        offset = u32(pos + 42);
      if (pos + 46 + nameLen + extra + comment > start + len) fail();
      const name = decoder.decode(bytes.subarray(pos + 46, pos + 46 + nameLen));
      if (name === "word/document.xml" || name === "word/styles.xml") {
        if (found.has(name) || flags & 1 || size > MAX_XML || packed > MAX_FILE || offset + 30 > start || u32(offset) !== 0x04034b50) fail();
        const data = offset + 30 + u16(offset + 26) + u16(offset + 28);
        if (data + packed > start || u16(offset + 8) !== method || ![0, 8].includes(method)) fail();
        found.set(name, { data, packed, size, method });
      }
      pos += 46 + nameLen + extra + comment;
    }
    if (!found.has("word/document.xml")) fail();
    async function extract(name) {
      const item = found.get(name);
      if (!item) return null;
      const raw = bytes.subarray(item.data, item.data + item.packed);
      if (item.method === 0) {
        if (raw.length !== item.size) fail();
        return decoder.decode(raw);
      }
      if (typeof DecompressionStream === "undefined") throw Error("UNSUPPORTED_BROWSER");
      let stream;
      try {
        stream = new DecompressionStream("deflate-raw");
      } catch {
        throw Error("UNSUPPORTED_BROWSER");
      }
      const reader = new Blob([raw]).stream().pipeThrough(stream).getReader();
      let total = 0;
      const chunks = [];
      try {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          total += value.length;
          if (total > item.size || total > MAX_XML) {
            await reader.cancel();
            fail();
          }
          chunks.push(value);
        }
      } finally {
        reader.releaseLock();
      }
      if (total !== item.size) fail();
      const all = new Uint8Array(total);
      let at = 0;
      for (const chunk of chunks) {
        all.set(chunk, at);
        at += chunk.length;
      }
      return decoder.decode(all);
    }
    return { doc: await extract("word/document.xml"), styles: await extract("word/styles.xml") };
  }
  const nodes = (root, tag) => Array.from(root.getElementsByTagNameNS(W, tag));
  const direct = (root, tag) => root && Array.from(root.children).find((x) => x.namespaceURI === W && x.localName === tag);
  const val = (node, key = "val") => node?.getAttributeNS(W, key) || "";
  function xml(text) {
    if (!text || /<!DOCTYPE|<!ENTITY/i.test(text)) fail();
    const d = new DOMParser().parseFromString(text, "application/xml");
    if (d.getElementsByTagName("parsererror").length) fail();
    return d;
  }
  function normalizeHeading(s) {
    return String(s)
      .normalize("NFC")
      .trim()
      .replace(/^(?:(?:chapter|bölüm)\s+)?\d+(?:\.\d+)*[.)\-:]?\s+/iu, "")
      .replace(/[:.]\s*$/, "")
      .trim()
      .toLowerCase()
      .replace(/i\u0307/g, "i")
      .replace(/ı/g, "i");
  }
  const refHead = (s) =>
    /^(references|reference list|bibliography|works cited|kaynakça|kaynaklar|referanslar|referans listesi|kullanilan kaynaklar)$/iu.test(
      normalizeHeading(s)
    );
  const appendixHead = (s) => /^(appendix|appendices|appendix\s+[a-z0-9]+|ekler|ek\s+[a-z0-9]+)(?:\s*[:.\-–].*)?$/iu.test(normalizeHeading(s));
  const commonHead = (s) =>
    /^(introduction|background|literature review|methodology|methods|results|findings|discussion|conclusion|conclusions|abstract|executive summary|recommendations|giriş|özet|literatür taramasi|yöntem|metodoloji|bulgular|tartişma|sonuç|öneriler|analiz|analysis)$/iu.test(
      normalizeHeading(s)
    );
  function paragraphs(doc, styles) {
    const styleMap = new Map();
    if (styles)
      for (const st of nodes(xml(styles), "style")) {
        const name = val(direct(st, "name")),
          level = val(direct(direct(st, "pPr"), "outlineLvl")),
          id = val(st, "styleId");
        if (id) styleMap.set(id, { name, level, base: val(direct(st, "basedOn")) });
      }
    const headingLevel = (id) => {
      const seen = new Set();
      while (id && !seen.has(id)) {
        seen.add(id);
        const s = styleMap.get(id);
        const match = /^(?:heading|başlık)\s*([1-9])$/iu.exec(s?.name || id);
        if (match) return Number(match[1]);
        if (s?.level !== undefined && /^[0-8]$/.test(s.level)) return Number(s.level) + 1;
        id = s?.base;
      }
      return 0;
    };
    const d = xml(doc),
      body = nodes(d, "body")[0];
    if (!body) fail();
    const out = [];
    for (const p of nodes(body, "p")) {
      let excluded = false;
      for (let a = p.parentElement; a && a !== body; a = a.parentElement)
        if (a.namespaceURI === W && ["del", "moveFrom", "txbxContent"].includes(a.localName)) {
          excluded = true;
          break;
        }
      if (excluded) continue;
      const text = [];
      function walk(n) {
        for (const x of n.children) {
          if (x.namespaceURI !== W) {
            walk(x);
            continue;
          }
          if (["del", "moveFrom", "txbxContent", "instrText"].includes(x.localName)) continue;
          if (x.localName === "t") text.push(x.textContent);
          else if (["tab", "br", "cr"].includes(x.localName)) text.push(" ");
          else if (x.localName === "p") continue;
          else walk(x);
        }
      }
      walk(p);
      const value = text.join("").replace(/\s+/g, " ").trim();
      if (!value) continue;
      const prop = direct(p, "pPr"),
        ol = val(direct(prop, "outlineLvl")),
        sid = val(direct(prop, "pStyle"));
      let level = /^[0-8]$/.test(ol) ? Number(ol) + 1 : headingLevel(sid);
      if (!level && (refHead(value) || appendixHead(value) || commonHead(value))) level = 1;
      out.push({ text: value, level });
      if (out.length > 100000) fail();
    }
    return out;
  }
  function splitReferences(ps) {
    const at = ps.findIndex((p) => refHead(p.text));
    if (at < 0) return { body: ps.map((p) => p.text).join("\n"), refs: "", found: false };
    let end = ps.findIndex((p, i) => i > at && appendixHead(p.text));
    if (end < 0) end = ps.length;
    return {
      body: ps
        .slice(0, at)
        .concat(ps.slice(end))
        .map((p) => p.text)
        .join("\n"),
      refs: ps
        .slice(at + 1, end)
        .map((p) => p.text)
        .join("\n"),
      found: true,
    };
  }
  function countWords(s) {
    return (String(s).match(/[\p{L}\p{N}]+(?:[’'\-][\p{L}\p{N}]+)*/gu) || []).length;
  }
  function sections(ps, exclude, unnamed) {
    const headingLevels = ps.filter((p) => p.level && !refHead(p.text) && !appendixHead(p.text)).map((p) => p.level),
      top = headingLevels.length ? Math.min(...headingLevels) : 1;
    const result = [];
    let current = { name: unnamed, count: 0, reference: false },
      reference = false;
    function push() {
      if (current.count || current.name !== unnamed) result.push(current);
    }
    for (const p of ps) {
      if (refHead(p.text)) {
        push();
        reference = true;
        current = { name: p.text, count: 0, reference: true };
        continue;
      }
      if (appendixHead(p.text)) {
        push();
        reference = false;
        current = { name: p.text, count: 0, reference: false };
        continue;
      }
      if (p.level && p.level <= top) {
        push();
        reference = false;
        current = { name: p.text, count: 0, reference: false };
        continue;
      }
      if (!p.level) current.count += countWords(p.text);
    }
    push();
    return result.filter((s) => !exclude || !s.reference);
  }
  window.BurakDocx = {
    read: async (file) => {
      if (!/\.docx$/i.test(file.name)) throw Error("EXTENSION");
      const { doc, styles } = await readZip(file);
      const ps = paragraphs(doc, styles);
      if (!ps.length) throw Error("EMPTY");
      return ps;
    },
    splitReferences,
    sections,
    countWords,
  };
})();
