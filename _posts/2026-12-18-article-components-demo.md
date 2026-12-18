---
title: Article parts demo (draft, not published)
published: false
date: 2026-12-18 12:00:00 -0800
description: Every article part in one place, so you can copy what you need.
category: Projects
tags:
- demo
image: /assets/covers/card-catalog.jpg
image_alt: Wooden card-catalogue drawers with brass handles
image_credit: Sanwal Deen
image_credit_url: https://stocksnap.io/author/29724
image_site: StockSnap
image_site_url: https://stocksnap.io/photo/library-catalog-618FIJZEYH
cover_source: library:card-catalog
---

This draft shows each article part. It stays off the site (`published: false`). To preview it locally: `bundle exec jekyll serve --unpublished`.

## Code with a copy button

Use a fenced block and put the language after the three backticks. The label and Copy button appear by themselves.

```sql
SELECT customer_id, SUM(amount) AS total
FROM orders
GROUP BY customer_id
ORDER BY total DESC
LIMIT 10;
```

```python
def add(a, b):
    return a + b
```

## Callouts

{% include article/callout.html type="note" title="Note" text="A neutral aside. **Markdown** works inside." %}

{% include article/callout.html type="tip" text="Tip boxes are green." %}

{% include article/callout.html type="warning" title="Careful" text="Warning boxes are orange." %}

## Picture with a caption

{% include article/figure.html src="/assets/will.png" alt="Placeholder image" caption="Replace src with a picture you uploaded (Blog images)." %}

## Table

| Approach | Reads well | Reuses logic |
|---|---|---|
| Subquery | Sometimes | No |
| CTE | Yes | Yes |

## Chart

{% include article/chart.html title="Example numbers (made up for the demo)" data="Alpha:420, Beta:310, Gamma:95" unit=" ms" %}

## Click to open

{% include article/details.html summary="Show the answer" text="Hidden until clicked. Good for answers and long output." %}
