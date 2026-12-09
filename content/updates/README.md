# Development updates

Each post is one HTML file in this folder, named `YYYY-MM-DD-short-title.html`. It starts with a
comment holding the title, the date and a one-sentence summary, followed by the post body:

```html
<!--
title: What changed in the lobby
date: 2027-01-15
summary: One sentence for the list of updates and for link previews.
-->
<p>Write the post here, as plain HTML paragraphs.</p>
```

Then run `python3 tools/site.py build`. It creates `updates/` (the list and one page per post),
adds **Updates** to the site navigation and adds the posts to `sitemap.xml`. With no posts in this
folder, none of that is published.

Files whose names start with `_` are ignored, so a draft can wait as `_draft-title.html`.
Only publish real announcements with their real date.
