(() => {
  const q = document.getElementById("pub-search"),
    t = document.getElementById("pub-type"),
    y = document.getElementById("pub-year"),
    c = document.getElementById("pub-count"),
    empty = document.getElementById("pub-empty"),
    reset = document.getElementById("pub-reset");
  if (!q || !t || !y || !c) return;
  const rows = [...document.querySelectorAll("#pub-list .bo-paper")];
  const norm = (s) =>
    s
      .toLocaleLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  function filter() {
    let n = 0;
    rows.forEach((r) => {
      const show =
        norm(r.textContent).includes(norm(q.value.trim())) && (!t.value || r.dataset.type === t.value) && (!y.value || r.dataset.year === y.value);
      r.hidden = !show;
      if (show) n++;
    });
    c.textContent = document.documentElement.lang === "tr" ? n + " seçilmiş kayıt" : n + " selected record" + (n === 1 ? "" : "s");
    if (empty) empty.hidden = n !== 0;
  }
  q.addEventListener("input", filter);
  t.addEventListener("change", filter);
  y.addEventListener("change", filter);
  reset?.addEventListener("click", () => {
    q.value = t.value = y.value = "";
    filter();
    q.focus();
  });
  filter();
})();
