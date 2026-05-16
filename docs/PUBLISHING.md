# Publishing

Publish only after private analysis outputs have been converted into reviewed
public data.

## Generate Draft Site Data

Run local analysis against files in `data/private/`, then export to a draft:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --topic-snippets
python3 scripts/export-site-data.py
```

This writes `data/public/draft-site-data.json`. Treat it as private until
reviewed. The heatmap and first-mentions modules are disabled in the export
because they require cross-tabulated or manually reviewed data.

## Review The Preview

Use the preview or site locally:

```sh
python3 -m http.server 5179 --directory site
python3 -m http.server 5180 --directory .
```

Open the public site at `http://localhost:5179` and the review preview at
`http://localhost:5180/preview/`. The preview must be served from the repository
root so it can load the shared stylesheet.

Review:

- title and sender labels
- dates and counts
- category names
- first mentions
- chart summaries
- every snippet, if snippets are enabled

## Promote Approved Data

After review, promote only approved data:

```text
data/public/site-data.json
site/data.js
```

If snippets are not fully reviewed, keep `publish.includeSnippets` or the site
module disabled.

## Publish With GitHub Pages

After the repository contains only generic code, docs, fictional sample data,
and approved public outputs:

1. Commit the safe files.
2. Push to a public GitHub repository.
3. Enable GitHub Pages for the static site directory or configured branch.
4. Re-check the deployed page for unintended personal content.

Do not publish `data/private/`, `config/*.local.json`, copied databases,
WhatsApp exports, attachments, private processed JSON, or draft review data.
