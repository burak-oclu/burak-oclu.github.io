"use strict";
(() => {
  const $ = (id) => document.getElementById(id),
    form = $("energy-form"),
    out = $("energy-results");
  if (!form || !out) return;
  const printButton = $("energy-print"),
    printStatus = $("energy-print-status");
  let printSnapshot = null;
  function setPrintReady(snapshot, message) {
    printSnapshot = snapshot;
    if (printButton) printButton.disabled = !snapshot;
    if (printStatus) printStatus.textContent = message;
  }
  if (printButton)
    printButton.addEventListener("click", () => {
      if (printSnapshot) printComparison(printSnapshot);
    });
  const eur = (n) =>
    typeof n === "number" && Number.isFinite(n) ? n.toLocaleString("en-IE", { style: "currency", currency: "EUR" }) : "Not available";
  const add = (parent, tag, text) => {
    const el = document.createElement(tag);
    el.textContent = text;
    parent.append(el);
    return el;
  };
  function link(parent, label, url) {
    try {
      const u = new URL(url);
      if (u.protocol !== "https:") return;
      const a = add(parent, "a", label);
      a.href = u.href;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
    } catch {}
  }
  // The tariff detail endpoint supplies explicitly VAT-inclusive cents/kWh.
  function unitRateSummary(tariff, region, fuel) {
    if (!tariff || !Array.isArray(tariff.rates)) return "";
    const allowed = fuel === "dual" ? ["electricity", "gas"] : [fuel];
    const bands = new Map();
    for (const r of tariff.rates) {
      if (
        r.kind !== "unit" ||
        r.unit !== "c/kWh" ||
        !allowed.includes(r.fuel) ||
        !["any", region].includes(r.region) ||
        typeof r.incl_vat !== "number" ||
        !Number.isFinite(r.incl_vat) ||
        r.incl_vat < 0
      )
        continue;
      const key = r.fuel + ":" + r.band,
        old = bands.get(key);
      if (!old || r.region === region) bands.set(key, r);
    }
    const labels = { all: "24h", day: "Day", night: "Night", peak: "Peak", ev: "EV", boost: "Boost", weekend: "Weekend", free: "Free period" };
    const order = ["all", "day", "night", "peak", "ev", "boost", "weekend", "free"];
    return [...bands.values()]
      .sort(
        (a, b) =>
          a.fuel.localeCompare(b.fuel) ||
          (order.indexOf(a.band) < 0 ? 99 : order.indexOf(a.band)) - (order.indexOf(b.band) < 0 ? 99 : order.indexOf(b.band))
      )
      .map((r) => {
        const label =
          r.fuel === "gas" ? (r.band === "all" ? "Gas" : "Gas " + (labels[r.band] || r.band)) : labels[r.band] || String(r.band).replace(/_/g, " ");
        return label + " " + r.incl_vat.toLocaleString("en-IE", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "c/kWh";
      })
      .join(" · ");
  }
  async function loadUnitRates(cards, region, fuel) {
    const controller = new AbortController(),
      timeout = setTimeout(() => controller.abort(), 12000);
    try {
      const query = new URLSearchParams({ market: "roi", fuel, detail: "true" });
      const response = await fetch("https://api.alvacompare.com/v1/energy/tariffs?" + query, {
        signal: controller.signal,
        credentials: "omit",
        referrerPolicy: "no-referrer",
      });
      if (!response.ok) throw Error("tariffs unavailable");
      const data = await response.json(),
        tariffs = new Map((Array.isArray(data.tariffs) ? data.tariffs : []).map((t) => [t.id, t]));
      for (const [result, line] of cards) {
        const tariff = tariffs.get(result.tariff_id),
          summary = unitRateSummary(tariff, region, fuel);
        line.textContent = summary
          ? "Unit rates incl. VAT (published, before any separate discount): " +
            summary +
            (tariff.pricing === "dynamic" ? " · Dynamic tariff: rates may vary." : "")
          : "VAT-inclusive unit rates unavailable; check supplier price list.";
      }
    } catch {
      for (const [, line] of cards) line.textContent = "VAT-inclusive unit rates unavailable; check supplier price list.";
    } finally {
      clearTimeout(timeout);
    }
  }
  function printComparison(snapshot) {
    const previous = document.getElementById("energy-print-report");
    if (previous) previous.remove();
    const report = document.createElement("article");
    report.id = "energy-print-report";
    add(report, "h1", "Ireland Energy Supplier Finder");
    add(report, "p", "burak.ie · Energy tariff comparison · " + snapshot.generated);
    add(report, "h2", "Comparison inputs");
    add(report, "p", snapshot.inputs.join(" · "));
    const results = out.cloneNode(true);
    results.removeAttribute("id");
    results.removeAttribute("aria-live");
    for (const el of results.querySelectorAll("button,.energy-print-actions")) el.remove();
    report.append(results);
    add(
      report,
      "p",
      "Estimates only. Check supplier prices, eligibility, discounts and exit fees before switching. Not a CRU-accredited switching service. Published unit rates may exclude separate contractual discounts."
    );
    document.body.append(report);
    document.body.classList.add("energy-print-mode");
    const cleanup = () => {
      document.body.classList.remove("energy-print-mode");
      report.remove();
    };
    window.addEventListener("afterprint", cleanup, { once: true });
    try {
      window.print();
    } catch {
      cleanup();
    }
  }
  function sync() {
    const fuel = $("fuel").value,
      meter = $("meter").value;
    $("electricity").disabled = fuel === "gas";
    $("gas").disabled = fuel === "electricity";
    for (const id of ["meter", "profile", "night-share", "peak-share", "weekend-share"])
      $(id).disabled = fuel === "gas" || (id.includes("share") && meter === "24h") || (id === "peak-share" && meter === "day_night");
  }
  $("fuel").addEventListener("change", sync);
  $("meter").addEventListener("change", sync);
  sync();
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const button = form.querySelector('button[type="submit"]');
    if (button.disabled) return;
    const v = (id) => Number($(id).value),
      fuel = $("fuel").value,
      meter = $("meter").value,
      night = v("night-share") / 100,
      peak = meter === "smart" ? v("peak-share") / 100 : 0;
    if (fuel !== "gas" && meter !== "24h" && night + peak > 1) {
      setPrintReady(null, "Correct the usage shares before comparing.");
      out.textContent = "Night plus peak usage cannot exceed 100%.";
      return;
    }
    const region = $("region").value;
    const params = new URLSearchParams({
      market: "roi",
      fuel,
      meter,
      region,
      payment: $("payment").value,
      usage_profile: $("profile").value,
      one_per_supplier: $("one").value,
      limit: "100",
    });
    if (fuel !== "gas") {
      params.set("electricity_kwh", String(v("electricity")));
      if (meter !== "24h") {
        params.set("night_share", String(night));
        params.set("peak_share", String(peak));
        params.set("weekend_share", String(v("weekend-share") / 100));
      }
    }
    if (fuel !== "electricity") params.set("gas_kwh", String(v("gas")));
    const current = $("current").value === "" ? null : v("current");
    const selected = (id) => $(id).selectedOptions[0].textContent;
    const snapshot = {
      generated: new Date().toLocaleString("en-IE", { timeZone: "Europe/Dublin" }),
      inputs: ["Fuel: " + selected("fuel"), "Region: " + selected("region"), "Payment: " + selected("payment"), "Results: " + selected("one")],
    };
    if (fuel !== "gas") {
      snapshot.inputs.push(
        "Meter: " + selected("meter"),
        "Electricity: " + v("electricity").toLocaleString("en-IE") + " kWh/year",
        "EV: " + selected("profile")
      );
      if (meter !== "24h") {
        snapshot.inputs.push("Night: " + v("night-share") + "%", "Weekend: " + v("weekend-share") + "%");
        if (meter === "smart") snapshot.inputs.push("Peak: " + v("peak-share") + "%");
      }
    }
    if (fuel !== "electricity") snapshot.inputs.push("Gas: " + v("gas").toLocaleString("en-IE") + " kWh/year");
    if (current !== null) snapshot.inputs.push("Current annual cost: " + eur(current));
    button.disabled = true;
    setPrintReady(null, "Preparing comparison results…");
    out.textContent = "Retrieving current supplier estimates…";
    const controller = new AbortController(),
      timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch("https://api.alvacompare.com/v1/energy/quote?" + params, {
        signal: controller.signal,
        credentials: "omit",
        referrerPolicy: "no-referrer",
      });
      if (!response.ok) throw Error("API unavailable");
      const data = await response.json(),
        rows = Array.isArray(data.results)
          ? data.results.filter((r) => Number.isFinite(r.first_year_cost)).sort((a, b) => a.first_year_cost - b.first_year_cost)
          : [];
      out.replaceChildren();
      if (!rows.length) {
        setPrintReady(null, "No matching plans to print.");
        add(out, "p", "No matching tariff estimates were returned. Try another meter or payment type.");
        return;
      }
      add(out, "strong", rows.length + " matching plans · lowest estimated first-year cost first");
      const date = new Date(data.data_as_of);
      add(
        out,
        "p",
        "Source: Alva Compare · Data as of: " +
          (Number.isFinite(date.getTime()) ? date.toLocaleString("en-IE", { timeZone: "Europe/Dublin" }) : "Not provided") +
          " · VAT included."
      );
      if (!Number.isFinite(date.getTime()) || Date.now() - date.getTime() > 3 * 86400000)
        add(out, "p", "Warning: data freshness cannot be confirmed or is older than three days. Verify prices directly.");
      const rateCards = [];
      for (const [i, r] of rows.entries()) {
        const card = add(out, "section", "");
        card.className = "brt-panel";
        add(card, "h3", i + 1 + ". " + String(r.supplier || "Supplier") + " — " + String(r.tariff_name || "Plan"));
        add(card, "p", "First year: " + eur(r.first_year_cost) + " · Ongoing annual cost: " + eur(r.ongoing_annual_cost));
        const rateLine = add(card, "p", "Loading VAT-inclusive unit rates…");
        rateLine.className = "brt-small";
        rateCards.push([r, rateLine]);
        if (current !== null) add(card, "p", "Estimated first-year saving versus current cost: " + eur(current - r.first_year_cost));
        if (Number.isFinite(r.discount_pct)) add(card, "p", "Reported discount: " + r.discount_pct + "%");
        if (r.contract_months != null) add(card, "p", "Contract: " + String(r.contract_months) + " months");
        if (typeof r.exit_fee === "number") add(card, "p", "Reported exit fee: " + eur(r.exit_fee));
        if (Array.isArray(r.flags) && r.flags.length)
          add(card, "p", "Provider flags this plan for additional checks; confirm eligibility and price.");
        if (typeof r.source_url === "string") link(card, "View supplier price list", r.source_url);
      }

      if (Array.isArray(data.suppliers_without_result) && data.suppliers_without_result.length)
        add(out, "p", "Some suppliers did not return an eligible tariff for these inputs. The ranking is limited to returned plans.");
      setPrintReady(null, "Loading VAT-inclusive unit rates for your report…");
      await loadUnitRates(rateCards, region, fuel);
      setPrintReady(snapshot, "Your comparison is ready to print or save as PDF.");
    } catch {
      setPrintReady(null, "No comparison available to print.");
      out.replaceChildren();
      add(out, "strong", "Live tariff data is unavailable.");
      add(out, "p", "No prices have been substituted. You can compare directly at the data provider or choose a CRU-accredited site.");
      link(out, "Open Alva Compare", "https://www.alvacompare.com/energy/compare");
      add(out, "p", "");
      link(out, "CRU-accredited comparison websites", "https://www.cru.ie/en-ie/consumer-information/switch-supplier/price-comparison-websites/");
    } finally {
      clearTimeout(timeout);
      button.disabled = false;
    }
  });
})();
