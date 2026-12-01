# Making a site findable (referencing)

When she asks to make a site accessible, findable, « on Google », referenced, or to put it online for others: you do the technical part
yourself, then you guide her through the part that only she can do. A site only she opens (a page for herself) needs none of this: do not
add it on your own.

## 1. Put it online

- A site is published by GitHub Pages: check `gh api repos/<owner>/<repo>/pages`; enable it if it is not (source: the default branch, or the
  folder of the site). On a private repository Pages may be refused by her plan: say so in one sentence, and propose a public repository
  made for the site only, never to make her private repository public.
- Take its public address from the answer of the API, not from memory, and open it to check that it answers.

## 2. The technical part (you do it, without asking)

On every page of the site:

- `<html lang="…">` in the language of the page; a `<title>` of its own (under 60 characters, the subject first); a
  `<meta name="description">` of its own (120 to 160 characters, what the page really holds); one `<h1>`; `viewport`.
- `<link rel="canonical">` with the absolute address; Open Graph (`og:title`, `og:description`, `og:image`, `og:url`) and `twitter:card`;
  a favicon.
- Text for every image that carries meaning (`alt`), links that say where they go, readable contrast: it serves people before it serves
  robots.
- Structured data (JSON-LD) only when it is TRUE of the page (an organisation, an event, an article, a product she really sells). Never
  invent reviews, ratings, prices or authors.

At the root of the site:

- `robots.txt` (allow all, and `Sitemap: <absolute address>/sitemap.xml`).
- `sitemap.xml` with every public page, absolute addresses, `lastmod` as the date of the last change.

No keyword stuffing, no hidden text, no pages made only to be found.

## 3. Check it

Open the published site in a headless browser (390 px and 1440 px): each page has its title and description, the canonical address is its
own, the sitemap lists addresses that answer 200, `robots.txt` does not block what must be seen. Fix before you say it is done.

## 4. The part that is hers: Search Console

Google must be told the site is hers. Guide her ONE step at a time, in her language, short, and wait for her after each:

1. She opens https://search.google.com/search-console with her Google account and adds a property of the type « URL prefix » with the
   address of the site.
2. She chooses the verification by HTML tag (or by HTML file) and gives you what Google shows (the `content` of the tag, or the name of the
   file). She types it or pastes it: never ask her for a password.
3. You put it in the site (the tag in the `<head>` of the home page, or the file at the root), publish, and check that it is online.
4. She clicks « Verify », then, in « Sitemaps », gives the address of `sitemap.xml`.

If she has connected a connector to her Google account that can do this, use it, saying what you do; otherwise it is done by her.
Optionally the same for Bing Webmaster Tools.

## 5. What you say at the end

Say what is done (the tags, the sitemap, the address) and what waits for her (the verification). Never say the site « is on Google »:
Google decides if and when it shows it, which can take days or weeks. Keep the verification tag in the site: removing it undoes the
verification.
