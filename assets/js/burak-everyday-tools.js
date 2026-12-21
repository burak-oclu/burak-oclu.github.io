"use strict";
const bands = (x, limits, rates) => {
  let t = 0,
    last = 0;
  for (let i = 0; i < limits.length; i++) {
    t += Math.max(0, Math.min(x, limits[i]) - last) * rates[i];
    last = limits[i];
  }
  return t;
};
const trtax = (x) => bands(x, [190000, 400000, 1500000, 5300000, Infinity], [0.15, 0.2, 0.27, 0.35, 0.4]);
function salaryTR(g) {
  if (g < 33030) throw Error("minimum");
  const p = Math.min(g, 297270),
    sgk = p * 0.14,
    unemp = p * 0.01,
    b = g - sgk - unemp,
    ex = 33030 * 0.85;
  let rows = [];
  for (let m = 1; m <= 12; m++) {
    const tax = Math.max(0, trtax(b * m) - trtax(b * (m - 1)) - (trtax(ex * m) - trtax(ex * (m - 1)))),
      stamp = Math.max(0, (g - 33030) * 0.00759);
    rows.push({ m, sgk, unemp, tax, stamp, net: g - sgk - unemp - tax - stamp });
  }
  return rows;
}
function salaryIE(g, p, band, credits) {
  if (p > g) throw Error("invalid");
  const taxable = g - p,
    paye = Math.max(0, bands(taxable, [band, Infinity], [0.2, 0.4]) - credits),
    usc = g <= 13000 ? 0 : bands(g, [12012, 28700, 70044, Infinity], [0.005, 0.02, 0.03, 0.08]),
    w = g / 52,
    credit = w <= 424 ? Math.max(0, 12 - (w - 352) / 6) : 0,
    prsi = w <= 352 ? 0 : 39 * Math.max(0, w * 0.042 - credit) + 13 * Math.max(0, w * 0.0435 - credit);
  return { paye, usc, prsi, net: g - p - paye - usc - prsi };
}
function payment(p, r, n) {
  if (p === 0) return 0;
  return r === 0 ? p / n : (p * r) / -Math.expm1(-n * Math.log1p(r));
}
function loan(p, r, n, extra = 0, elapsed = 0) {
  if (p < 0 || r < 0 || !Number.isInteger(n) || n < 1 || extra < 0 || !Number.isInteger(elapsed) || elapsed < 0 || elapsed > n)
    throw Error("invalid");
  let bal = p,
    interest = 0,
    paid = 0,
    remaining = p;
  const pay = payment(p, r, n);
  for (let i = 1; i <= n && bal > 1e-7; i++) {
    const charge = bal * r;
    const actual = Math.min(bal + charge, pay + extra);
    interest += charge;
    bal = Math.max(0, bal + charge - actual);
    paid = i;
    if (i <= elapsed) remaining = bal;
  }
  return { pay, interest, paid, remaining };
}
function deposit(p, r, days, cycles, tax, infl) {
  if (!Number.isInteger(days) || !Number.isInteger(cycles) || days < 1 || cycles < 1) throw Error("invalid");
  let balance = p,
    gross = 0,
    withheld = 0;
  for (let i = 0; i < cycles; i++) {
    const interest = (balance * r * days) / 365;
    gross += interest;
    withheld += interest * tax;
    balance += interest * (1 - tax);
  }
  return { gross, withheld, balance, net: balance - p, real: balance / (1 + infl) ** ((days * cycles) / 365) - p };
}
function ev(c, s, t, p, e, d, n, share) {
  if (t < s) throw Error("target");
  const battery = c * (t - s),
    grid = battery / e;
  return { battery, grid, time: grid / p, cost: grid * (d * (1 - share) + n * share) };
}
function rentBuy(a) {
  let { price, deposit: dp, rate, term, rent, years, rentgrowth, homegrowth, maintenance, invest, buycost, sellcost } = a;
  if (dp > price || !Number.isInteger(term) || !Number.isInteger(years)) throw Error("invalid");
  let balance = price - dp,
    home = price,
    ownerFund = 0,
    renterFund = dp + price * buycost;
  const pay = payment(balance, rate, term * 12),
    growth = (1 + invest) ** (1 / 12);
  for (let m = 0; m < years * 12; m++) {
    const mortgage = Math.min(balance * (1 + rate), pay);
    balance = Math.max(0, balance * (1 + rate) - mortgage);
    const ownerCost = mortgage + (home * maintenance) / 12;
    ownerFund = ownerFund * growth + Math.max(0, rent - ownerCost);
    renterFund = renterFund * growth + Math.max(0, ownerCost - rent);
    if ((m + 1) % 12 === 0) {
      rent *= 1 + rentgrowth;
      home *= 1 + homegrowth;
    }
  }
  return { owner: home * (1 - sellcost) - balance + ownerFund, renter: renterFund, balance, home };
}
if (typeof module !== "undefined") module.exports = { salaryTR, salaryIE, loan, deposit, ev, rentBuy, payment };
if (typeof document !== "undefined") {
  const tr = document.documentElement.lang === "tr",
    t = (a, b) => (tr ? b : a),
    $ = (id) => document.getElementById(id),
    f = $("brt-calc"),
    result = $("brt-result");
  if (f) {
    const money = (x) => x.toLocaleString(tr ? "tr-TR" : "en-IE", { style: "currency", currency: tr ? "TRY" : "EUR", maximumFractionDigits: 2 }),
      num = (x) => x.toLocaleString(tr ? "tr-TR" : "en-IE", { maximumFractionDigits: 2 }),
      v = (id) => Number($(id).value),
      pct = (id) => v(id) / 100,
      monthly = () => pct("rate") / (tr ? 1 : 12);
    const out = (heading, rows) => {
      const strong = document.createElement("strong");
      strong.textContent = heading;
      result.replaceChildren(strong, document.createTextNode("\n" + rows.join("\n")));
    };
    const line = (a, b, x) => t(a, b) + ": " + money(x);
    f.addEventListener("submit", (e) => {
      e.preventDefault();
      try {
        let kind = f.dataset.kind.slice(5);
        if (kind === "net-salary") {
          if (tr) {
            const rows = salaryTR(v("gross")),
              sum = (key) => rows.reduce((s, r) => s + r[key], 0);
            out(t("Annual net", "Yıllık net maaş") + ": " + money(sum("net")), [
              line("Monthly average", "Aylık ortalama", sum("net") / 12),
              line("Annual SGK", "Yıllık SGK", sum("sgk")),
              line("Unemployment", "İşsizlik primi", sum("unemp")),
              line("Income tax", "Gelir vergisi", sum("tax")),
              line("Stamp tax", "Damga vergisi", sum("stamp")),
              ...rows.map((r) => r.m + ". " + t("month", "ay") + " — " + money(r.net) + " · GV " + money(r.tax)),
            ]);
          } else {
            const a = salaryIE(v("gross"), v("pension"), v("band"), v("credits"));
            out("Estimated monthly net: " + money(a.net / 12), [
              line("Annual net", "", a.net),
              line("Weekly average", "", a.net / 52),
              line("PAYE", "", a.paye),
              line("USC", "", a.usc),
              line("PRSI", "", a.prsi),
              line("Pension", "", v("pension")),
            ]);
          }
        } else if (kind === "mortgage") {
          const p = v("price") - v("deposit"),
            n = v("years") * 12,
            a = loan(p, monthly(), n, 0, v("elapsed")),
            b = loan(p, monthly(), n, v("extra"), v("elapsed"));
          out(t("Monthly contractual payment", "Aylık normal taksit") + ": " + money(a.pay), [
            line("Loan amount", "Kredi tutarı", p),
            line("Total interest", "Toplam faiz", a.interest),
            line("Total repayments", "Toplam geri ödeme", p + a.interest),
            line("Remaining without extra", "Ek ödemesiz kalan borç", a.remaining),
            line("Remaining with extra from start", "Başlangıçtan ek ödemeli kalan borç", b.remaining),
            line("Interest saved", "Faiz tasarrufu", a.interest - b.interest),
            t("Months saved", "Kazanılan ay") + ": " + (a.paid - b.paid),
          ]);
        } else if (kind === "ev-charging") {
          const a = ev(v("capacity"), pct("start"), pct("target"), v("power"), pct("eff"), v("day"), v("night"), pct("nightshare"));
          out(t("Estimated charge cost", "Tahmini şarj maliyeti") + ": " + money(a.cost), [
            t("Battery energy", "Bataryaya aktarılan") + ": " + num(a.battery) + " kWh",
            t("Grid energy", "Şebekeden çekilen") + ": " + num(a.grid) + " kWh",
            t("Estimated hours", "Tahmini süre (saat)") + ": " + num(a.time),
          ]);
        } else if (kind === "deposit-interest") {
          const a = deposit(v("principal"), pct("rate"), v("days"), v("cycles"), pct("tax"), pct("inflation"));
          if (!Object.values(a).every(Number.isFinite)) throw Error("invalid");
          out(t("Net interest", "Net faiz") + ": " + money(a.net), [
            line("Gross interest", "Brüt faiz", a.gross),
            line("Tax withheld", "Stopaj", a.withheld),
            line("Final balance", "Vade sonu bakiye", a.balance),
            line("Real gain in today's money", "Bugünkü parayla reel kazanç", a.real),
          ]);
        } else if (kind === "electricity-cost") {
          const energy = v("daykwh") * v("day") + v("nightkwh") * v("night"),
            fixed = v("fixed") * v("days"),
            tax = (energy + fixed) * pct("tax"),
            device = (v("watts") / 1000) * v("hours") * v("days");
          out(t("Estimated bill", "Tahmini fatura") + ": " + money(energy + fixed + tax), [
            line("Energy", "Enerji bedeli", energy),
            line("Fixed charges", "Sabit bedel", fixed),
            line("Tax", "Vergi", tax),
            t("Separate appliance estimate", "Ayrı cihaz tüketimi") + ": " + num(device) + " kWh",
            line("Appliance at day rate incl. tax", "Cihaz gündüz tarifesi vergili", device * v("day") * (1 + pct("tax"))),
          ]);
        } else if (kind === "rent-vs-buy") {
          const a = rentBuy({
            price: v("price"),
            deposit: v("deposit"),
            rate: monthly(),
            term: v("term"),
            rent: v("rent"),
            years: v("years"),
            rentgrowth: pct("rentgrowth"),
            homegrowth: pct("homegrowth"),
            maintenance: pct("maintenance"),
            invest: pct("invest"),
            buycost: pct("buycost"),
            sellcost: pct("sellcost"),
          });
          if (!Object.values(a).every(Number.isFinite)) throw Error("invalid");
          out(t("Projected wealth difference (buy minus rent)", "Senaryo farkı (satın alma eksi kiralama)") + ": " + money(a.owner - a.renter), [
            line("Buyer projected net wealth", "Ev alanın tahmini net varlığı", a.owner),
            line("Renter projected net wealth", "Kiracının tahmini net varlığı", a.renter),
            line("Home value", "Konut değeri", a.home),
            line("Remaining debt", "Kalan kredi borcu", a.balance),
          ]);
        }
      } catch (e) {
        out(t("Check your inputs", "Girdilerinizi kontrol edin"), [
          e.message === "minimum"
            ? t("Below the full-time minimum wage; not supported.", "Tam zamanlı brüt asgari ücretin altı desteklenmiyor.")
            : e.message === "target"
              ? t("Target must be at least current charge.", "Hedef şarj mevcut şarjdan düşük olamaz.")
              : t("Check ranges, deposit, term and other assumptions.", "Tutarları, peşinatı, vadeyi ve diğer varsayımları kontrol edin."),
        ]);
      }
    });
    if ($("status")) {
      $("status").onchange = () => {
        const s = $("status").value;
        if (s !== "custom") {
          $("band").value = s === "married" ? 53000 : 44000;
          $("credits").value = s === "married" ? 6000 : 4000;
        }
        f.requestSubmit();
      };
      for (const id of ["band", "credits"])
        $(id).oninput = () => {
          $("status").value = "custom";
        };
    }
    if ($("taxclass")) {
      $("taxclass").onchange = () => {
        if ($("taxclass").value !== "custom") $("tax").value = $("taxclass").value;
        f.requestSubmit();
      };
      $("tax").oninput = () => {
        $("taxclass").value = "custom";
      };
      $("days").oninput = () => {
        if ($("taxclass").value !== "custom") {
          const d = v("days"),
            rate = d <= 180 ? "17.5" : d <= 365 ? "15" : "10";
          $("taxclass").value = rate;
          $("tax").value = rate;
        }
      };
    }
    $("copy-result").onclick = async () => {
      try {
        await navigator.clipboard.writeText(result.innerText);
        $("copy-result").textContent = t("Copied", "Kopyalandı");
      } catch {
        $("copy-result").textContent = t("Select result to copy", "Kopyalamak için sonucu seçin");
      }
    };
    f.requestSubmit();
  }
}
