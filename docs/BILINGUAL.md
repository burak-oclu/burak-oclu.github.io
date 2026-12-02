# Bilingual academic portfolio

One source repository, shared layout, CSS, photo, publication records, and academic timeline. The English site is built normally. The build script creates the Turkish version under `/tr/` from the exact same generated HTML, applying reviewed translations in `scripts/turkish-translations.txt`. A single deployment publishes both languages.

For future content changes, update the English source and the Turkish translation dictionary in the same commit when new prose or labels are added. New publication titles, citation data, institutional names and numbers are copied from the original; no automated translation service is required. Official publication titles and citation strings intentionally retain their original language. Review new Turkish content before publishing.

The domain www.burak.name.tr needs a one-time hosting setup: use the Cloudflare Worker code at `assets/deployment/burak-name-tr-worker.js` with a custom domain attached ONLY to www.burak.name.tr, assuming the domain's zone is active in Cloudflare. Do not modify the existing burak.ie DNS or the GitHub Pages CNAME. The Worker serves the Turkish pages from https://www.burak.ie/tr/ while keeping the Turkish hostname in the address bar. No repository duplication or extra publishing token is needed. The Turkish version can also be previewed at https://www.burak.ie/tr/ before attaching the custom domain.

GitHub Actions runs browser checks for both language versions at five viewport widths. Both CVs are generated during the build.
