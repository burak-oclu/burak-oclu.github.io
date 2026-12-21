// Deploy as a Cloudflare Worker on www.burak.name.tr; no changes to burak.ie DNS.
export default {
  async fetch(request) {
    const incoming = new URL(request.url);
    if (!["GET", "HEAD"].includes(request.method)) return new Response("Method not allowed", { status: 405 });
    const origin = new URL("https://www.burak.ie");
    const p = incoming.pathname;
    // Serve generated discovery files directly; no HTML rewriting or stale hard-coded URLs.
    if (["/robots.txt", "/sitemap.xml", "/sitemap-full.xml", "/llms.txt", "/geo-index.json"].includes(p) || /^\/[a-f0-9]{32}\.txt$/.test(p)) {
      origin.pathname = "/tr" + p;
      origin.search = incoming.search;
      const upstream = await fetch(origin.toString(), { method: request.method, redirect: "manual", cf: { cacheTtl: 0 } });
      const headers = new Headers(upstream.headers);
      headers.set("cache-control", "no-cache");
      headers.set("content-language", "tr");
      return new Response(upstream.body, { status: upstream.status, headers });
    }
    const asset = p.startsWith("/assets/");
    if (!asset && p.startsWith("/tr/")) return Response.redirect(new URL(p.slice(3) + incoming.search, incoming.origin), 302);
    if (!asset && !p.endsWith("/") && !p.includes(".")) return Response.redirect(new URL(p + "/" + incoming.search, incoming.origin), 302);
    origin.pathname = asset ? p : "/tr" + p;
    origin.search = incoming.search;
    const upstream = await fetch(origin.toString(), {
      method: request.method,
      redirect: "manual",
      headers: { accept: request.headers.get("accept") || "*/*" },
      cf: { cacheTtl: 0 },
    });
    if (!upstream.ok) return new Response("Sayfa bulunamadı.", { status: upstream.status === 404 ? 404 : 502 });
    const headers = new Headers(upstream.headers);
    if (!asset) {
      headers.delete("content-length");
      headers.delete("content-encoding");
      headers.set("cache-control", "no-cache");
      headers.set("content-language", "tr");
      const response = new Response(upstream.body, { status: upstream.status, headers });
      if (request.method === "HEAD") return response;
      return new HTMLRewriter()
        .on("a[href]", {
          element(el) {
            const href = el.getAttribute("href");
            if (href?.startsWith("/tr/")) el.setAttribute("href", href.slice(3));
          },
        })
        .transform(response);
    }
    return new Response(upstream.body, { status: upstream.status, headers });
  },
};
