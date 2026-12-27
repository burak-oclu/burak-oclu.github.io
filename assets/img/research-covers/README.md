# Graphite & Emerald — Research Note cover standard

Every research note has a complete cover card in English and Turkish, with a WebP for modern browsers and JPEG for social crawlers. The fixed template is rendered by `scripts/render_research_cover.cjs`. All 26 existing bilingual notes use it as of 27 December 2026.

## Visual specifications

- Canvas: 1200 × 630 px; identical composition in both languages.
- Left 60%: graphite #14201F; typography in Open Sans only. Title in 56 px Bold, cream #F2F2EA, sentence case and natural line breaks (maximum five lines). Do not resize the title from one cover to another.
- Top left: 29 px Bold RESEARCH NOTE / ARAŞTIRMA NOTU; 76 px emerald rule.
- Bottom left: 34 px Semibold category using the primary Knowledge Hub category; 32 px Regular original publication date, localised in the appropriate language, followed by Burak Öçlü.
- Right 40%: realistic topic-specific editorial artwork, ideally without readable text, logos or people. Keep the same illustration for both languages. Do not create text with an image model; use the renderer for all lettering.
- Maintain the title/date/author/category layout and the safe margins; inspect at desktop and mobile thumbnail sizes. Long titles must use natural wrapping or a faithful shorter approved cover headline, not a smaller font. Preserve article headings and accessible link names in HTML.
- WebP ≤ 80,000 bytes; JPEG ≤ 150,000 bytes. File name: `<cover-stem>-{en,tr}.{jpg,webp}`. Use the canonical article slug, except the existing Spotify note retains `spotify-wrapped-2026`.
- The English Expert Insights and Turkish Araştırma Notları archives use cover-only clickable cards: two columns on desktop, one on mobile, WebP with JPEG fallback, lazy loading below the first two cards, and accessible HTML link titles. Do not add duplicated visible titles or snippets below covers. The homepage and Knowledge Hub retain compact text cards. Article headings, descriptive alt text, Open Graph and Article schema stay intact.

## Reproduce a cover pair

The renderer is a standalone editorial tool, not part of the site's runtime or deployment. Install Node 20+, Open Sans (Regular, SemiBold, Bold, including Turkish glyphs) and sharp in the local editorial workspace:

```sh
npm install --no-save --package-lock=false sharp
node scripts/render_research_cover.cjs artwork.jpg "The article's title" "Consumer Behaviour" 2026-12-27 en assets/img/research-covers/example-en
node scripts/render_research_cover.cjs artwork.jpg "Yazının başlığı" "Tüketici Davranışları" 2026-12-27 tr assets/img/research-covers/example-tr
```

The optional `--crop-right` flag is intended only for migrating legacy covers which already contain text on the left. Future images should be text-free and use the default photographic crop. The renderer checks text fit, dimensions and image-size limits and exports both file formats. Add the cover pair to the `COVERS` mapping in `scripts/build_turkish_site.py` with meaningful localised image descriptions. Use the existing editorial checklist in `docs/MEDIA-EDITORIAL.md` and verify the article and social metadata in both languages.

The site build adds the localised cover, alt text, Open Graph and Article schema. Visible archive and article image URLs use a content hash so browsers fetch revised images instead of stale cached versions. Missing files do not break pages, but all published research notes should now have a cover pair.
