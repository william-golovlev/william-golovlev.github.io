---
layout: post
title: SQL Window Functions - A Beginner to Intermediate Guide
date: 2025-09-09 11:00:00 -0800
description: "Window functions let you rank, compare and total rows without collapsing them. Here's OVER(), the ranking functions, LAG/LEAD and rolling averages, beginner to intermediate."
image: /assets/blog-images/5.png
tags: ["SQL", "Database", "Data Analysis", "Window Functions", "Tutorial"]
category: "Data Engineering"
author: "William Golovlev"
redirect_from:
  - "/data engineering/2025/09/09/sql-window.html"
---

Ever written a huge subquery or a self-join just to get a running total? Window functions are the fix, and once you get OVER() your queries get a lot shorter.

The idea: a window function does a calculation across a set of rows but keeps every original row. A normal aggregate like `SUM()` with `GROUP BY` collapses each group into one row; a window function gives you the result on every row instead.

### The OVER() clause

OVER() is what turns a function into a window function. You can leave it empty (the window is the whole result set) or add PARTITION BY and ORDER BY.

**PARTITION BY** splits rows into groups, like GROUP BY but without collapsing them. Each group gets its own calculation.

**ORDER BY** sorts rows within each group. You need it for rankings and running totals, otherwise the order (and the result) is arbitrary.

The basic pattern:

```sql
WINDOW_FUNCTION() OVER (
    PARTITION BY column1, column2
    ORDER BY column3
)
```

### Ranking functions

These four come up all the time:

1. **ROW_NUMBER()** gives each row a unique number. Handy for grabbing the Nth record in each group.
2. **RANK()** gives ties the same number, then skips. Two people tie for 2nd, the next person is 4th.
3. **DENSE_RANK()** is the same but doesn't skip- two tie for 2nd, the next is 3rd.
4. **NTILE(n)** splits rows into n roughly equal buckets (quartiles, deciles, that sort of thing).

A classic use: find the top-selling product in each region.

```sql
WITH ranked AS (
    SELECT 
        product,
        region,
        amount,
        ROW_NUMBER() OVER(PARTITION BY region ORDER BY amount DESC) as regional_rank
    FROM sales
)
SELECT product, region, amount
FROM ranked
WHERE regional_rank = 1;  -- Only the #1 product per region
```

Why the CTE? You can't filter on a window function in the same query's WHERE (WHERE runs before the window is calculated), so it goes in a CTE first. Without window functions, this would be a self-join with a correlated subquery. On Snowflake, BigQuery or DuckDB you can skip the CTE and use `QUALIFY regional_rank = 1` instead.

If ties matter (two products with the same top amount), use RANK() so both come back; ROW_NUMBER() picks one arbitrarily.

### LAG() and LEAD()

LAG() looks at a previous row, LEAD() at a following one. Very useful for time series.

```sql
LAG(sales_amount, 1, 0) -- Previous row's sales, default to 0 if none
LEAD(sales_amount, 1, 0) -- Next row's sales, default to 0 if none
```

Here's day-over-day sales change:

```sql
SELECT 
    sale_date,
    amount,
    LAG(amount, 1) OVER(ORDER BY sale_date) as prev_day,
    amount - LAG(amount, 1) OVER(ORDER BY sale_date) as daily_change
FROM sales
```

The first row has NULL for prev_day because there's no earlier row. Wrap it in COALESCE() if you need a value there.

### Running totals

Any regular aggregate becomes a window function when you add OVER(). That's how you get a running total without subqueries or self-joins:

```sql
SELECT 
    sale_date,
    amount,
    SUM(amount) OVER(ORDER BY sale_date) as running_total
FROM sales
```

That's the whole thing! Each row shows the cumulative sum up to that date.

### Window frames

Sometimes you don't want the whole partition, just the last few rows, or a few on either side. ROWS BETWEEN sets exactly which rows go into the calculation.

Say you want a 3-day rolling average to smooth out noisy sales data:

```sql
SELECT 
    sale_date,
    amount,
    AVG(amount) OVER(
        ORDER BY sale_date 
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) as three_day_avg
FROM sales
```

This covers today plus the previous 2 rows. You can also use FOLLOWING, or mix them, e.g. `BETWEEN 1 PRECEDING AND 1 FOLLOWING` for a centered window. One catch though- ROWS counts rows, not days. If a date is missing, your "3-day" window quietly stretches further back...

### Where to start

I'd start with ROW_NUMBER() and LAG(). Between them they replace most of the subqueries people write for "latest record per group" and "change since last time."

Want to practice? [DataLemur](https://datalemur.com/) has good datasets. Or grab a messy query you wrote recently and rewrite it with window functions, it's usually a lot shorter afterwards!
