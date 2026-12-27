# Burak Öçlü — Article editorial checklist

This is the standing editorial guide for Burak's research notes, insights and related LinkedIn writing. Read it before preparing or updating an article for burak.ie or burak.name.tr. Apply the relevant parts to other article requests as well. Follow any more specific instructions Burak gives for the current article.

## 1. Subject and editorial purpose

- Start with a concrete observation, question or everyday situation that matters to the reader. Find the consumer behaviour, digital marketing, technology, sharing economy, digital wellbeing, videoconferencing or other relevant research question behind it.
- Write for an interested reader who has no academic training in the subject. Make the article useful even to someone who reads only the opening and the headings.
- When selecting topics proactively, review recent credible Irish and Turkish news, particularly developments from the past seven days. Prefer a timely topic that connects to Burak's research or teaching and offers a genuinely interesting question.
- Before proposing an article, check existing research notes and avoid unnecessary duplicates. If a related article already exists, consider a meaningful follow-up, a different research question or an update supported by new evidence.

## 2. Natural, readable language

- Use everyday words, active verbs, concrete examples and short, coherent paragraphs. Vary sentence length naturally. Explain necessary academic terms with a familiar example.
- Write like a thoughtful researcher discussing something with a reader. Keep the tone accessible, personal where appropriate, and intellectually curious. Do not invent personal experiences, quotes, interviews, opinions, data or events on Burak's behalf.
- Avoid exaggerated importance, generic introductions, stock transitions, repetitive rhetorical questions, unnecessary metaphors, marketing hype, excessive adjectives, academic jargon and formulaic summaries. Avoid repeatedly explaining the same idea or using artificial contrasts.
- Use headings that help readers understand and navigate. Do not break every sentence into its own paragraph. Combine related ideas so the article flows.
- A good opening gives the reader a reason to continue. An ending can leave a concrete question, practical thought or testable research idea. Avoid a generic recap or a forced lesson.
- Length depends on the topic. Give enough context to explain the idea and evidence, and remove repetition. Do not inflate a simple note or force every topic into a fixed structure.
- Read the finished text as a non-specialist. Check that the story is coherent, the central point is clear, and every paragraph serves a purpose. Rewrite awkward sentences before publishing. AI detection scores are not evidence of good or bad language.

## 3. English and Turkish localisation

- Prepare both languages independently, with the same factual meaning. English should read naturally for an Irish audience, with appropriate Irish/British spelling. Turkish should read naturally to readers in Türkiye, with ordinary Turkish expressions. Avoid translating English sentence structure word for word.
- Use plausible Turkish lira (TL) amounts for all illustrative prices, payments, budgets and shopping examples in Turkish articles. Use Turkish number formatting, for example 1.500 TL or 350 TL. Adapt products, settings and everyday details to Türkiye. Use euros for comparable Ireland-focused English examples.
- Check that illustrative amounts are plausible for the date and product. When the precise market price matters, verify it from current credible sources. Label invented scenarios as examples.
- Preserve real international research results and actual historical amounts. If their currency is incidental, use an accurate percentage or another faithful comparison in the Turkish explanation. Never replace a measured foreign-currency amount with an invented TL figure or present a fictional conversion as data. Preserve formal source titles.
- Check the title, subtitle, opening, article body, homepage and archive snippets, image alt text and metadata in both languages for consistency. Use correct Turkish characters and spelling. Do not automatically change existing article slugs or publication dates.

## 4. Evidence and academic integrity

- Check original publications, official reports, reputable news and DOI links. For a current event, verify the date, geography and facts before publication. Prefer primary material and do not cite a source merely because it sounds relevant.
- For research findings, check the population, sample, method, date, denominator, what was measured and important limitations. Distinguish actual behaviour from stated intentions, association from causation and findings from speculation.
- Do not generalise Irish findings to Türkiye, or vice versa, without evidence. Make the location and context of each study clear.
- Distinguish Burak's own published research from studies by others. Attribute source material properly and link to the references. Never create fake citations, statistics or conclusions.
- Make the reader-facing point of the research clear without oversimplifying the evidence. Identify hypothetical scenarios and proposed experiments as such. A useful research idea may include a concrete comparison, measurable outcomes and a plausible design where appropriate.
- Preserve the original facts and approved context when editing existing articles. Correct verified errors, and disclose material uncertainty or facts that could not be verified. Research notes are evidence summaries and commentary, not commissioned media coverage.

## 5. Covers and visual identity

- Use the fixed bilingual **Graphite & Emerald – Research Note** cover template documented in [Research cover images](../assets/img/research-covers/README.md). Always render the typography deterministically with `scripts/render_research_cover.cjs`; do not ask an image generator to draw the title, category, date, or name.
- Every cover is a complete, standalone article card: Research Note / Araştırma Notu, readable title in sentence case, the primary Knowledge Hub category in the appropriate language, the true publication date and Burak Öçlü. Use Open Sans for all text, fixed sizes and anchors, an emerald accent line and graphite background. The right-hand 40% is a distinctive, topic-specific illustration. Keep the same photo composition in the two languages. No decorative logos, extra captions or irrelevant objects.
- Generate or commission a text-free, realistic illustration without people, logos or readable lettering for future notes. Leave text to the template. The artwork may depict a relevant product or object without claiming documentary evidence.
- Produce 1200 × 630 images, WebP at most 80 KB and JPEG at most 150 KB per language. Keep correctly localised descriptive alt text and matching social preview images. Keep the original article headings and accessibility names in HTML, in the approved cover-only archive design. Do not duplicate the visible title, date or category below these cards.
- Do not add an AI-generated-cover caption or similar disclosure note to the article solely because the cover is an illustration. Use user-provided evidence images in the article body when the topic calls for it, with appropriate context and source.
- Keep cover titles and dates consistent with the published note; do not change article titles or publication dates when updating cover typography. Preserve approved cover art when revising text unless Burak requests a cover change or the cover violates the established standard.
- Visually check both languages at archive-card size (approximately 500 px desktop and 350 px mobile), particularly long Turkish titles. If text does not fit, agree a faithful short cover title rather than shrinking the font or cropping words.

## 6. Site presentation and publication

- Maintain the Graphite & Emerald site palette: dark background `#111715`, surface `#1B2522`, heading `#E9EDE8`, body `#E0E8E2`, muted `#B1C1B8`, and restrained emerald accents and links. Preserve the coordinated light theme and existing print palette. Use native system fonts and no new blocking assets.
- Research notes use 18 px body text and 32 px line height, a 696 px desktop reading column, 38–40 px desktop titles (responsive on narrow screens), 25 px H2 and 24 px H3 headings, 15 px references/bylines/captions, 14 px contents summary and count, and 14 px navigation. Preserve the unobtrusive heading jump navigation for articles with multiple sections, without crowding out the writing.
- Preserve the language routes, language switch, canonical URLs, alternate-language metadata, descriptive page titles, meta descriptions, Open Graph, Article schema, sitemap and indexing updates.
- Maintain the two latest research notes as compact text cards on the homepage and the complete Insights / Araştırma Notları listing as cover-only clickable cards (two columns on desktop, one on mobile). The build uses the localised cover mapping automatically, with accessible HTML titles, WebP and lazy loading. The archive topic filters reuse the bilingual Knowledge Hub taxonomy; all notes are visible initially, filters work on the existing gallery without a page reload, and topic links remain usable without JavaScript. Keep relevant media listings and related links consistent in both languages.
- Preserve the cover format, byline, source section, publication date and existing URL when editing. Avoid changing other articles or the site design unless requested or a relevant issue is found in the agreed review.
- Use the existing lightweight publication process. Avoid additional dependencies, blocking scripts, large images and unnecessary network requests. Protect mobile layout, page speed, accessibility and existing functionality.
- When Burak requests publication or an update, work from the latest repository content. Check the article and references, commit only intended changes, run the available formatting, build, link and responsive layout checks, then verify the live English and Turkish pages. Do not claim that deployment succeeded before checking. Report any material limitation or unresolved error.

## 7. LinkedIn and other distribution

- If Burak asks for a LinkedIn teaser, let the article carry the detail. Start with an interesting concrete question or surprising observation, use a short readable post, link to the correct language version and add a small set of relevant hashtags. Avoid giving away the whole article.
- Keep the tone consistent with the academic site. Do not use hype, invented metrics or claims that go beyond the article. Draft the language version requested by Burak.
- New current-affairs commentary and LinkedIn posts require Burak's approval before publication. A direct request to publish or update the specified content supplies that approval for the requested action.
- For journalist outreach, use verified public professional contacts, customise pitches and obtain approval before sending. Start with TU Dublin Communications and Public Affairs and The Conversation pitch form. No cold-email automation.

## 8. Final review checklist

- [ ] The topic has a clear question and reader benefit.
- [ ] The opening is engaging and concrete, and the article is easy to follow.
- [ ] The two languages sound natural independently.
- [ ] Turkish examples use realistic TL amounts and factual data remains accurate.
- [ ] Research sources, statistics, dates and limitations are checked and linked.
- [ ] The article introduces no invented quotations, personal stories or unsupported claims.
- [ ] Existing covers, typography, headings, navigation, SEO and performance standards are respected.
- [ ] Relevant public pages and language links are consistent.
- [ ] When publishing, formatting/build checks and live-page verification are complete.
- [ ] Any unresolved factual or technical issue is clearly disclosed to Burak.

Update this guide when Burak establishes a new editorial preference. For a later scheduled publication, use the newest approved article revision and this guide, and never overwrite a newer version with an old draft.
