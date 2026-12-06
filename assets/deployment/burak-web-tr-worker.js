// Deploy as a Cloudflare Worker on www.burak.name.tr; no changes to burak.ie DNS.
export default {
  async fetch(request) {
    const incoming = new URL(request.url);
    if (!['GET','HEAD'].includes(request.method)) return new Response('Method not allowed',{status:405});
    const origin = new URL('https://www.burak.ie');
    const p = incoming.pathname;
    if (p === '/robots.txt') return new Response('User-agent: *\nAllow: /\nSitemap: https://www.burak.name.tr/sitemap.xml\n',{headers:{'content-type':'text/plain; charset=utf-8'}});
    if (p === '/sitemap.xml') {
      const paths=['/','/research/','/publications/','/teaching/','/projects/','/cv/','/updates/','/contact/','/media/','/insights/','/media-kit/','/insights/video-meeting-fatigue/','/insights/hybrid-working/','/insights/impulse-buying/','/insights/social-media-purchasing/','/insights/digital-fatigue-at-work/','/insights/online-discounts/'];
      return new Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+paths.map(x=>'<url><loc>https://www.burak.name.tr'+x+'</loc></url>').join('')+'</urlset>',{headers:{'content-type':'application/xml; charset=utf-8'}});
    }
    const asset=p.startsWith('/assets/');
    if (!asset && p.startsWith('/tr/')) return Response.redirect(new URL(p.slice(3)+incoming.search,incoming.origin),302);
    if (!asset && !p.endsWith('/') && !p.includes('.')) return Response.redirect(new URL(p+'/'+incoming.search,incoming.origin),302);
    origin.pathname=asset?p:'/tr'+p;
    origin.search=incoming.search;
    const upstream=await fetch(origin.toString(),{method:request.method,redirect:'manual',headers:{'accept':request.headers.get('accept')||'*/*'},cf:{cacheTtl:0}});
    if (!upstream.ok) return new Response('Sayfa bulunamadı.',{status:upstream.status===404?404:502});
    const headers=new Headers(upstream.headers);
    if (!asset) {
      headers.delete('content-length');
      headers.delete('content-encoding');
      headers.set('cache-control','no-cache');
      headers.set('content-language','tr');
      const response=new Response(upstream.body,{status:upstream.status,headers});
      if(request.method==='HEAD')return response;
      return new HTMLRewriter().on('a[href]',{element(el){const href=el.getAttribute('href');if(href?.startsWith('/tr/'))el.setAttribute('href',href.slice(3));}}).transform(response);
    }
    return new Response(upstream.body,{status:upstream.status,headers});
  }
};
