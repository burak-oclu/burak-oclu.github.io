"use strict";
const tr = typeof document !== "undefined" && document.documentElement.lang === "tr";
const t = (a, b) => (tr ? b : a);
function sample(N, z, e, p, r) {
  if (
    ![z, e, p, r].every(Number.isFinite) ||
    z <= 0 ||
    e <= 0 ||
    e >= 1 ||
    p <= 0 ||
    p >= 1 ||
    r <= 0 ||
    r > 1 ||
    (N !== null && (!Number.isSafeInteger(N) || N < 1))
  )
    throw Error("invalid");
  const n0 = (z * z * p * (1 - p)) / (e * e),
    n = Math.ceil(N === null ? n0 : n0 / (1 + (n0 - 1) / N));
  const invitations = n / r;
  return { n, invite: Math.ceil(invitations - Number.EPSILON * Math.max(1, invitations)) };
}
const invitationPresets = Object.freeze({
  unsure: 50,
  "cold-email": 10,
  "warm-email": 40,
  "direct-message": 20,
  phone: 30,
  postal: 20,
  face: 70,
  panel: 60,
});
function variance(x) {
  const m = x.reduce((s, v) => s + v, 0) / x.length;
  return x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1);
}
function alpha(rows) {
  const k = rows[0]?.length;
  if (rows.length < 2 || k < 2 || rows.some((r) => r.length !== k || r.some((v) => !Number.isFinite(v)))) throw Error("invalid");
  const v = variance(rows.map((r) => r.reduce((s, v) => s + v, 0)));
  if (!(v > 0)) throw Error("zero");
  const a = (k / (k - 1)) * (1 - Array.from({ length: k }, (_, i) => variance(rows.map((r) => r[i]))).reduce((s, v) => s + v, 0) / v);
  if (!Number.isFinite(a)) throw Error("invalid");
  return a;
}
function parse(raw, sep, header) {
  const lines = raw
    .trim()
    .split(/\r?\n/)
    .filter((x) => x.trim());
  if (header) lines.shift();
  if (lines.length < 2 || lines.length > 10000) throw Error("invalid");
  return lines.map((l) =>
    l.split(sep).map((x) => {
      x = x.trim();
      if (sep !== ",") x = x.replace(",", ".");
      if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(x)) throw Error("invalid");
      return Number(x);
    })
  );
}
function recommend(goal, type, g, paired, param) {
  if (goal === "predict") {
    if (type === "ord")
      return [
        "Ordinal logistic regression",
        "Sıralı lojistik regresyon",
        "Check proportional odds and model specification.",
        "Orantılı odds varsayımını ve model yapısını kontrol edin.",
      ];
    if (type === "cat")
      return [
        "Logistic regression",
        "Lojistik regresyon",
        "Binary outcome; use a multinomial model for unordered multi-category outcomes.",
        "İkili sonuç; sırasız çok kategorili sonuçlar için multinom model.",
      ];
    return [
      "Linear regression",
      "Doğrusal regresyon",
      "Check residuals, independence and model specification.",
      "Artıkları, bağımsızlığı ve model yapısını kontrol edin.",
    ];
  }
  if (goal === "relation") {
    if (type === "cat")
      return [
        "Chi-square / Fisher's exact test",
        "Ki-kare / Fisher kesin testi",
        "Two categorical variables; use exact methods for sparse tables.",
        "İki kategorik değişken; seyrek tablolarda kesin yöntem kullanın.",
      ];
    return type === "ord" || !param
      ? [
          "Spearman correlation",
          "Spearman korelasyonu",
          "Two ranked or numerical variables with a monotonic relationship.",
          "Monoton ilişkili iki sıralı veya sayısal değişken.",
        ]
      : [
          "Pearson correlation",
          "Pearson korelasyonu",
          "Two numerical variables; check linearity, independence and outliers.",
          "İki sayısal değişken; doğrusallık, bağımsızlık ve uç değerleri kontrol edin.",
        ];
  }
  if (type === "cat") {
    if (!paired)
      return [
        "Chi-square / exact alternative",
        "Ki-kare / kesin alternatif",
        "Independent categorical observations; check expected counts.",
        "Bağımsız kategorik gözlemler; beklenen frekansları kontrol edin.",
      ];
    return g === 2
      ? ["McNemar test", "McNemar testi", "Paired binary outcome.", "Eşleştirilmiş ikili sonuç."]
      : ["Cochran's Q test", "Cochran Q testi", "Three or more matched binary measurements.", "Üç veya daha fazla eşleştirilmiş ikili ölçüm."];
  }
  if (type === "ord" || !param) {
    if (g === 2)
      return paired
        ? [
            "Wilcoxon signed-rank test",
            "Wilcoxon işaretli sıra testi",
            "Check symmetry of paired differences; sign test is an alternative.",
            "Eşleştirilmiş farkların simetrisini kontrol edin; işaret testi alternatiftir.",
          ]
        : [
            "Mann–Whitney U test",
            "Mann–Whitney U testi",
            "Compares distributions; interpreting median differences needs similar distribution shapes.",
            "Dağılımları karşılaştırır; medyan farkı yorumu benzer dağılım şekilleri gerektirir.",
          ];
    return paired
      ? ["Friedman test", "Friedman testi", "Repeated or matched measurements.", "Tekrarlı veya eşleştirilmiş ölçümler."]
      : [
          "Kruskal–Wallis test",
          "Kruskal–Wallis testi",
          "Independent groups; adjust follow-up comparisons.",
          "Bağımsız gruplar; izleyen karşılaştırmaları düzeltin.",
        ];
  }
  if (g === 2)
    return paired
      ? ["Paired t-test", "Eşleştirilmiş t-testi", "Check normality of paired differences.", "Eşleştirilmiş farkların normalliğini kontrol edin."]
      : [
          "Welch's t-test",
          "Welch t-testi",
          "Independent quantitative observations; unequal variances allowed.",
          "Bağımsız sayısal gözlemler; eşit varyans şart değil.",
        ];
  return paired
    ? [
        "Repeated-measures ANOVA",
        "Tekrarlı ölçümler ANOVA",
        "Check sphericity; consider corrections or mixed models.",
        "Küreselliği kontrol edin; düzeltme veya karma modelleri değerlendirin.",
      ]
    : [
        "One-way ANOVA / Welch ANOVA",
        "Tek yönlü ANOVA / Welch ANOVA",
        "Use Welch when variances differ; adjust post-hoc comparisons.",
        "Varyanslar farklıysa Welch kullanın; post-hoc karşılaştırmaları düzeltin.",
      ];
}
function mean(x) {
  return x.reduce((s, v) => s + v, 0) / x.length;
}
function descriptive(x) {
  if (x.length < 2 || x.some((v) => !Number.isFinite(v))) throw Error("invalid");
  const a = [...x].sort((a, b) => a - b),
    n = a.length,
    m = mean(a),
    v = variance(a),
    median = n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2;
  const result = { n, mean: m, median, variance: v, sd: Math.sqrt(v), min: a[0], max: a[n - 1], range: a[n - 1] - a[0] };
  if (!Object.values(result).every(Number.isFinite)) throw Error("invalid");
  return result;
}
function pearson(rows) {
  if (rows.length < 2 || rows.some((r) => r.length !== 2 || r.some((v) => !Number.isFinite(v)))) throw Error("invalid");
  const x = rows.map((r) => r[0]),
    y = rows.map((r) => r[1]),
    mx = mean(x),
    my = mean(y);
  let xx = 0,
    yy = 0,
    xy = 0;
  for (let i = 0; i < x.length; i++) {
    const a = x[i] - mx,
      b = y[i] - my;
    xx += a * a;
    yy += b * b;
    xy += a * b;
  }
  if (!(xx > 0 && yy > 0)) throw Error("constant");
  const r = xy / Math.sqrt(xx) / Math.sqrt(yy);
  if (!Number.isFinite(r)) throw Error("invalid");
  return Math.max(-1, Math.min(1, r));
}
function cohen(m1, s1, n1, m2, s2, n2) {
  if (
    ![m1, s1, n1, m2, s2, n2].every(Number.isFinite) ||
    s1 < 0 ||
    s2 < 0 ||
    !Number.isSafeInteger(n1) ||
    !Number.isSafeInteger(n2) ||
    n1 < 2 ||
    n2 < 2
  )
    throw Error("invalid");
  const pooled = Math.sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2));
  if (!(pooled > 0)) throw Error("constant");
  const d = (m1 - m2) / pooled;
  if (!Number.isFinite(d) || !Number.isFinite(pooled)) throw Error("invalid");
  return { d, pooled };
}
if (typeof module !== "undefined") module.exports = { sample, alpha, parse, recommend, invitationPresets, descriptive, pearson, cohen };
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id),
    f = $("brt-calc"),
    result = $("brt-result");
  if (f) {
    const out = (heading, detail) => {
      const strong = document.createElement("strong");
      strong.textContent = heading;
      result.replaceChildren(strong, document.createTextNode("\n" + detail));
    };
    const fmt = (x) => x.toLocaleString(tr ? "tr-TR" : "en-IE");
    f.addEventListener("submit", (e) => {
      e.preventDefault();
      try {
        const kind = f.dataset.kind;
        if (kind === "sample") {
          const N = $("population").value === "" ? null : Number($("population").value),
            a = sample(
              N,
              Number($("confidence").value),
              Number($("margin").value) / 100,
              Number($("proportion").value) / 100,
              Number($("response").value) / 100
            );
          const rate = Number($("response").value),
            scenarios =
              $("invitation-method").value === "unsure"
                ? "\n" +
                  t("If unsure, compare invitation targets:", "Emin değilseniz davet hedeflerini karşılaştırın:") +
                  "\n" +
                  [20, 50, 80].map((p) => p + "% → " + fmt(Math.ceil(a.n / (p / 100)))).join(" · ")
                : "";
          out(
            t("Required valid responses: ", "Gerekli geçerli yanıt: ") + fmt(a.n),
            t("Estimated invitations needed: ", "Tahmini davet sayısı: ") +
              fmt(a.invite) +
              "\n" +
              t("Assumed valid response rate: ", "Varsayılan geçerli yanıt oranı: ") +
              fmt(rate) +
              "%" +
              (rate === 100
                ? "\n" +
                  t(
                    "At 100%, every invited person is assumed to provide a valid response, so the two totals are identical.",
                    "%100 oranında davet edilen herkesin geçerli yanıt verdiği varsayılır; bu nedenle iki sayı aynıdır."
                  )
                : "") +
              scenarios +
              (N !== null && a.invite > N
                ? "\n" +
                  t(
                    "The invitations exceed the population; reconsider expected response rate.",
                    "Davet sayısı evreni aşıyor; beklenen yanıt oranını yeniden değerlendirin."
                  )
                : "")
          );
        } else if (kind === "alpha") {
          const sep = $("delimiter").value === "tab" ? "\t" : $("delimiter").value,
            rows = parse($("data").value, sep, $("header").checked),
            a = alpha(rows);
          out(
            "α = " + a.toLocaleString(tr ? "tr-TR" : "en-IE", { minimumFractionDigits: 3, maximumFractionDigits: 3 }),
            rows.length +
              " " +
              t("respondents", "katılımcı") +
              " · " +
              rows[0].length +
              " " +
              t("items", "madde") +
              "\n" +
              (a < 0
                ? t(
                    "Negative alpha: check reverse coding and item covariances.",
                    "Negatif alfa: ters kodlamayı ve madde kovaryanslarını kontrol edin."
                  )
                : t(
                    "Interpret in context; alpha alone does not establish validity.",
                    "Bağlama göre yorumlayın; alfa tek başına geçerliliği göstermez."
                  ))
          );
        } else if (kind === "desc") {
          const rows = parse($("data").value, ";", false);
          if (rows.some((r) => r.length !== 1)) throw Error("invalid");
          const a = descriptive(rows.map((r) => r[0])),
            f3 = (v) => v.toLocaleString(tr ? "tr-TR" : "en-IE", { maximumFractionDigits: 6 });
          out(
            t("Mean: ", "Ortalama: ") + f3(a.mean),
            [
              ["n", a.n],
              [t("Median", "Medyan"), a.median],
              [t("Sample SD", "Örneklem standart sapması"), a.sd],
              [t("Sample variance", "Örneklem varyansı"), a.variance],
              [t("Minimum", "En küçük"), a.min],
              [t("Maximum", "En büyük"), a.max],
              [t("Range", "Açıklık"), a.range],
            ]
              .map(([k, v]) => k + ": " + f3(v))
              .join("\n")
          );
        } else if (kind === "pearson") {
          const sep = $("delimiter").value === "tab" ? "\t" : $("delimiter").value,
            rows = parse($("data").value, sep, $("header").checked),
            r = pearson(rows);
          out(
            "r = " + r.toLocaleString(tr ? "tr-TR" : "en-IE", { minimumFractionDigits: 3, maximumFractionDigits: 3 }),
            "n = " +
              rows.length +
              "\n" +
              t("Linear association; correlation does not imply causation.", "Doğrusal ilişki; korelasyon nedensellik göstermez.")
          );
        } else if (kind === "cohen") {
          const a = cohen(...["mean1", "sd1", "n1", "mean2", "sd2", "n2"].map((id) => Number($(id).value)));
          const f3 = (v) => v.toLocaleString(tr ? "tr-TR" : "en-IE", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
          out(
            "d = " + f3(a.d),
            t("Pooled SD: ", "Birleştirilmiş standart sapma: ") +
              f3(a.pooled) +
              "\n" +
              t(
                "Independent groups; positive d means group 1 has the higher mean.",
                "Bağımsız gruplar; pozitif d, grup 1 ortalamasının daha yüksek olduğunu gösterir."
              )
          );
        } else {
          const a = recommend($("goal").value, $("type").value, Number($("groups").value), $("paired").value === "yes", $("param").value === "yes");
          out(a[tr ? 1 : 0], a[tr ? 3 : 2]);
        }
      } catch (e) {
        out(
          t("Please check your input", "Lütfen girdilerinizi kontrol edin"),
          e.message === "constant"
            ? t("Undefined because the required variability is zero.", "Gerekli değişkenlik sıfır olduğu için sonuç tanımsızdır.")
            : e.message === "zero"
              ? t("Total scores have zero variance; alpha is undefined.", "Toplam puan varyansı sıfır; alfa tanımsızdır.")
              : f.dataset.kind === "alpha"
                ? t(
                    "Use valid, complete numeric values; alpha requires at least two rows and columns, equal column counts and at most 10,000 rows.",
                    "Geçerli ve eksiksiz sayısal değer kullanın; alfa en az iki satır ve sütun, eşit sütun sayısı ve en fazla 10.000 satır gerektirir."
                  )
                : t("Check the entered values and try again.", "Girilen değerleri kontrol edip tekrar deneyin.")
        );
      }
    });
    if ($("invitation-method")) {
      const method = $("invitation-method"),
        rate = $("response");
      method.addEventListener("change", () => {
        const preset = invitationPresets[method.value];
        if (preset !== undefined) {
          rate.value = preset;
        } else {
          rate.focus();
        }
        f.requestSubmit();
      });
      rate.addEventListener("input", () => {
        method.value = "custom";
        if (f.checkValidity()) f.requestSubmit();
      });
    }
    if ($("example"))
      $("example").onclick = () => {
        $("data").value =
          f.dataset.kind === "desc" ? "1\n2\n3\n4\n5" : f.dataset.kind === "pearson" ? "1,2\n2,4\n3,6\n4,8" : "1,2,1\n2,2,3\n3,4,3\n4,4,5\n5,5,4";
        if ($("delimiter")) $("delimiter").value = ",";
        if ($("header")) $("header").checked = false;
        f.requestSubmit();
      };
    if ($("goal")) {
      const sync = () => {
        const compare = $("goal").value === "compare";
        $("groups").disabled = !compare;
        $("paired").disabled = !compare;
        $("param").disabled = $("goal").value === "predict" || $("type").value === "cat";
      };
      $("goal").onchange = sync;
      $("type").onchange = sync;
      sync();
    }
    if ($("copy-result"))
      $("copy-result").onclick = async () => {
        try {
          await navigator.clipboard.writeText(result.innerText);
          $("copy-result").textContent = t("Copied", "Kopyalandı");
        } catch {
          $("copy-result").textContent = t("Select result to copy", "Kopyalamak için sonucu seçin");
        }
      };
    if (["sample", "test", "cohen"].includes(f.dataset.kind)) f.requestSubmit();
  }
}
