/* APA 7 common reference formats; all source data stays in memory. */
(function () {
  "use strict";
  const e = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const clean = (s) =>
    String(s || "")
      .trim()
      .replace(/\s+/g, " ");
  const italic = (s) => "<i>" + e(s) + "</i>";
  const dot = (s) => (s && /[.!?]$/.test(s) ? s : s + ".");
  const initials = (s) =>
    clean(s)
      .split(/\s+/)
      .filter(Boolean)
      .map((w) =>
        w
          .split("-")
          .map((p) => (p ? Array.from(p)[0].toLocaleUpperCase() + "." : ""))
          .join("-")
      )
      .join(" ");
  function authors(s) {
    return String(s || "")
      .split(/\r?\n/)
      .map(clean)
      .filter(Boolean)
      .map((v) => {
        const i = v.indexOf(",");
        if (i < 0) return { ref: v, cite: v, editor: v };
        const last = clean(v.slice(0, i)),
          first = initials(v.slice(i + 1));
        if (!last || !first) throw Error("AUTHOR");
        return { ref: last + ", " + first, cite: last, editor: first + " " + last };
      });
  }
  function join(a) {
    return a.length < 2 ? a[0] || "" : a.length === 2 ? a.join(", & ") : a.slice(0, -1).join(", ") + ", & " + a.at(-1);
  }
  function people(a, editor = false) {
    const vals = a.map((x) => (editor ? x.editor : x.ref));
    return vals.length > 20 ? vals.slice(0, 19).join(", ") + ", … " + vals.at(-1) : join(vals);
  }
  function sourceLink(doi, url) {
    let d = clean(doi)
      .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, "")
      .replace(/^doi:\s*/i, "");
    if (d) {
      if (!/^10\.\d{4,9}\/\S+$/i.test(d)) throw Error("DOI");
      return "https://doi.org/" + d;
    }
    const u = clean(url);
    if (!u) return "";
    try {
      const parsed = new URL(u);
      if (!["http:", "https:"].includes(parsed.protocol)) throw Error();
    } catch {
      throw Error("URL");
    }
    return u;
  }
  const months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  function dateParts(x, full) {
    const y = clean(x.year),
      m = clean(x.month),
      d = clean(x.day);
    if (!y) {
      if (m || d) throw Error("DATE");
      return ["n.d.", "n.d."];
    }
    if (!/^\d{4}$/.test(y) || Number(y) < 1) throw Error("DATE");
    if (!full) return [y, y];
    if (d && !m) throw Error("DATE");
    if (m && (!/^\d{1,2}$/.test(m) || +m < 1 || +m > 12)) throw Error("DATE");
    if (d && (!/^\d{1,2}$/.test(d) || +d < 1 || +d > new Date(+y, +m, 0).getDate())) throw Error("DATE");
    return [y + (m ? ", " + months[+m - 1] + (d ? " " + Number(d) : "") : ""), y];
  }
  function format(x) {
    const type = x.type,
      t = clean(x.title),
      a = authors(x.authors),
      s = clean(x.source),
      p = clean(x.publisher),
      vol = clean(x.volume),
      issue = clean(x.issue),
      pages = clean(x.pages).replace(/(\d)\s*-\s*(\d)/g, "$1–$2");
    if (!t) throw Error("TITLE");
    const [date, year] = dateParts(x, ["web", "news"].includes(type));
    const link = sourceLink(x.doi, x.url);
    let work = "",
      rest = "",
      part = ["journal", "chapter", "news"].includes(type);
    const title = part ? e(t) : italic(t);
    if (type === "journal") {
      if (!s) throw Error("SOURCE");
      work =
        italic(s) +
        (vol ? ", " + italic(vol) : "") +
        (issue ? "(" + e(issue) + ")" : "") +
        (pages ? ", " + e(x.articleNumber ? "Article " + pages : pages) : "");
    } else if (type === "book") {
      if (!p) throw Error("PUBLISHER");
      work = e(p);
    } else if (type === "chapter") {
      const ed = authors(x.editors);
      if (!s || !p || !ed.length) throw Error("CHAPTER");
      const extra = [clean(x.edition) ? e(clean(x.edition)) + " ed." : "", pages ? "pp. " + e(pages) : ""].filter(Boolean).join(", ");
      work =
        "In " + e(people(ed, true)) + " (" + (ed.length === 1 ? "Ed." : "Eds.") + "), " + italic(s) + (extra ? " (" + extra + ")" : "") + ". " + e(p);
    } else if (type === "web") {
      if (!link) throw Error("URL");
      work = s && !(a.length === 1 && a[0].ref === s) ? e(s) : "";
    } else if (type === "news") {
      if (!s) throw Error("SOURCE");
      work = italic(s) + (pages ? ", " + e(pages) : "");
    } else if (type === "report") {
      work = p && !(a.length === 1 && a[0].ref === p) ? e(p) : "";
    } else if (type === "thesis") {
      if (!p) throw Error("PUBLISHER");
      work = e(p) + (s ? ". " + e(s) : "");
    } else throw Error("TYPE");
    const suffix =
      type === "book" && clean(x.edition)
        ? " (" + e(clean(x.edition)) + " ed.)"
        : type === "report" && clean(x.number)
          ? " (" + e(clean(x.number)) + ")"
          : type === "thesis"
            ? " [" + e((x.thesisKind === "masters" ? "Master’s thesis" : "Doctoral dissertation") + ", " + p) + "]"
            : "";
    if (type === "thesis") work = s ? e(s) : "";
    const titlePart = (part ? e(dot(t)) : italic(t) + (suffix ? "" : /[.!?]$/.test(t) ? "" : ".")) + (suffix ? suffix + "." : "");
    if (a.length) rest = e(dot(people(a))) + " (" + e(date) + "). " + titlePart;
    else rest = titlePart + " (" + e(date) + ").";
    if (work) rest += " " + (/[.!?]$/.test(work) ? work : work + ".");
    if (link) rest += " " + e(link);
    const shortTitle = t.split(/\s+/).slice(0, 6).join(" ");
    const citeTitle = part ? "“" + shortTitle + "”" : shortTitle;
    const cite = a.length === 0 ? citeTitle : a.length === 1 ? a[0].cite : a.length === 2 ? a.map((v) => v.cite).join(" & ") : a[0].cite + " et al.";
    const narrative = a.length === 2 ? a.map((v) => v.cite).join(" and ") : cite;
    const citeHtml = (v) => (!a.length && !part ? italic(v) : e(v));
    return {
      html: rest,
      parenthetical: "(" + citeHtml(cite) + ", " + e(year) + ")",
      narrative: citeHtml(narrative) + " (" + e(year) + ")",
      key: a.length
        ? a
            .map((v) => v.ref)
            .join(" ")
            .toLowerCase()
        : t.toLowerCase(),
      year,
      title: t,
    };
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { format, authors, sourceLink };
    return;
  }
  const form = document.getElementById("apa-form");
  if (!form) return;
  const tr = document.documentElement.lang === "tr",
    L = (a, b) => (tr ? b : a);
  const $ = (id) => document.getElementById(id);
  const types = {
    journal: ["source", "volume", "issue", "pages", "articleNumber", "doi", "url"],
    book: ["publisher", "edition", "doi", "url"],
    chapter: ["editors", "source", "publisher", "edition", "pages", "doi", "url"],
    web: ["month", "day", "source", "url"],
    news: ["month", "day", "source", "pages", "url"],
    report: ["publisher", "number", "doi", "url"],
    thesis: ["publisher", "source", "thesisKind", "doi", "url"],
  };
  const labels = {
    journal: L("Journal title", "Dergi adı"),
    chapter: L("Edited book title", "Editörlü kitap adı"),
    web: L("Website name", "Web sitesi adı"),
    news: L("Newspaper title", "Gazete adı"),
    thesis: L("Repository / database (optional)", "Arşiv / veri tabanı (isteğe bağlı)"),
  };
  let result = null,
    items = [];
  function plain(html) {
    const n = document.createElement("div");
    n.innerHTML = html;
    return n.textContent;
  }
  function update() {
    const type = $("apa-type").value;
    form.querySelectorAll("[data-apa-field]").forEach((n) => {
      n.hidden = !types[type].includes(n.dataset.apaField);
      n.querySelectorAll("input,textarea,select").forEach((i) => (i.disabled = n.hidden));
    });
    $("apa-source-label").textContent = labels[type] || L("Source", "Kaynak");
    $("apa-publisher-label").textContent =
      type === "thesis" ? L("Degree-awarding university", "Dereceyi veren üniversite") : L("Publisher / institution", "Yayınevi / kurum");
    result = null;
    $("apa-output").hidden = true;
    $("apa-status").textContent = "";
  }
  function read() {
    const data = Object.fromEntries(new FormData(form));
    data.articleNumber = data.articleNumber === "on";
    return data;
  }
  function show(r) {
    result = r;
    $("apa-ref").innerHTML = r.html;
    $("apa-parenthetical").innerHTML = r.parenthetical;
    $("apa-narrative").innerHTML = r.narrative;
    $("apa-output").hidden = false;
    $("apa-status").textContent = L(
      "Reference generated. Review source details before submitting.",
      "Kaynakça oluşturuldu. Teslim etmeden önce kaynak bilgilerini kontrol edin."
    );
  }
  const errors = {
    TITLE: L("Enter the title.", "Başlığı girin."),
    AUTHOR: L("Use Surname, Given names; one author per line.", "Her satıra Soyadı, Adı biçiminde bir yazar girin."),
    DATE: L("Check the year, month and day.", "Yıl, ay ve günü kontrol edin."),
    DOI: L("Enter a valid DOI beginning with 10.", "10. ile başlayan geçerli DOI girin."),
    URL: L("Enter a valid https:// or http:// URL.", "Geçerli https:// veya http:// adresi girin."),
    SOURCE: L("Enter the source title.", "Kaynak adını girin."),
    PUBLISHER: L("Enter the publisher or university.", "Yayınevi veya üniversiteyi girin."),
    CHAPTER: L("Enter the edited book title, editor(s), and publisher.", "Kitap adını, editörleri ve yayınevini girin."),
  };
  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    try {
      show(format(read()));
    } catch (err) {
      result = null;
      $("apa-output").hidden = true;
      $("apa-status").textContent = errors[err.message] || L("Check the fields.", "Alanları kontrol edin.");
    }
  });
  $("apa-type").addEventListener("change", update);
  form.addEventListener("reset", () => setTimeout(update, 0));
  $("apa-example").addEventListener("click", () => {
    form.reset();
    setTimeout(() => {
      $("apa-type").value = "journal";
      update();
      form.elements.authors.value = "Smith, Alex\nLee, Jordan";
      form.elements.year.value = "2024";
      form.elements.title.value = "Digital habits in everyday life";
      form.elements.source.value = "Example Journal";
      form.elements.volume.value = "12";
      form.elements.issue.value = "2";
      form.elements.pages.value = "34-49";
      show(format(read()));
      $("apa-status").textContent = L("Fictional example — not a real publication.", "Kurgusal örnek — gerçek yayın değildir.");
    }, 0);
  });
  async function copy(html) {
    const text = plain(html);
    try {
      if (navigator.clipboard && window.ClipboardItem) {
        await navigator.clipboard.write([
          new ClipboardItem({ "text/html": new Blob([html], { type: "text/html" }), "text/plain": new Blob([text], { type: "text/plain" }) }),
        ]);
      } else if (navigator.clipboard) await navigator.clipboard.writeText(text);
      else throw Error();
      $("apa-status").textContent = L("Copied.", "Kopyalandı.");
    } catch {
      const t = document.createElement("textarea");
      t.value = text;
      document.body.append(t);
      t.select();
      const ok = document.execCommand("copy");
      t.remove();
      $("apa-status").textContent = ok
        ? L("Copied as plain text.", "Düz metin kopyalandı.")
        : L("Select and copy the result manually.", "Sonucu seçerek elle kopyalayın.");
    }
  }
  document.querySelectorAll("[data-apa-copy]").forEach((b) =>
    b.addEventListener("click", () => {
      if (result) copy(result[b.dataset.apaCopy]);
    })
  );
  const sorted = () =>
    [...items].sort((a, b) => a.key.localeCompare(b.key, "en") || a.year.localeCompare(b.year) || a.title.localeCompare(b.title, "en"));
  function draw() {
    const list = $("apa-list");
    list.replaceChildren();
    sorted().forEach((r) => {
      const li = document.createElement("li"),
        p = document.createElement("p"),
        b = document.createElement("button");
      p.innerHTML = r.html;
      b.type = "button";
      b.textContent = L("Remove", "Kaldır");
      b.addEventListener("click", () => {
        items = items.filter((x) => x !== r);
        draw();
      });
      li.append(p, b);
      list.append(li);
    });
    $("apa-count").textContent = String(items.length);
    $("apa-copy-list").disabled = !items.length;
    $("apa-clear").disabled = !items.length;
    $("apa-download").disabled = !items.length;
  }
  const listHtml = () =>
    sorted()
      .map((r) => '<p style="margin-left:0.5in;text-indent:-0.5in;line-height:2;margin-top:0;margin-bottom:0">' + r.html + "</p>")
      .join("");
  $("apa-add").addEventListener("click", () => {
    if (result && !items.some((x) => x.html === result.html)) {
      items.push(result);
      draw();
    }
  });
  $("apa-copy-list").addEventListener("click", () => copy(listHtml()));
  $("apa-clear").addEventListener("click", () => {
    items = [];
    draw();
  });
  $("apa-download").addEventListener("click", () => {
    const blob = new Blob(
        [
          sorted()
            .map((r) => plain(r.html))
            .join("\n\n"),
        ],
        { type: "text/plain;charset=utf-8" }
      ),
      u = URL.createObjectURL(blob),
      a = document.createElement("a");
    a.href = u;
    a.download = "APA7-references.txt";
    a.click();
    setTimeout(() => URL.revokeObjectURL(u), 1000);
  });
  update();
  draw();
})();
