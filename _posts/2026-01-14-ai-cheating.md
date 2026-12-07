---
layout: post
title: "Why Your AI is Probably Cheating (and How to Stop It)"
date: 2026-01-14 11:00:00 -0800
description: "Most models are lazy students... give them a chance to cheat and they will. One-hot encoding, splitting your data the right way, and why accuracy alone can lie to you."
image: /assets/blog-images/12.png
tags: ["Machine Learning", "AI Ethics", "Data Science", "One-Hot Encoding", "Model Validation"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/14/ai-cheating.html"
---

In my [last post]({% post_url 2026-01-13-nlp-pt-one4 %}) I teased the idea of **one-hot encoding** and mentioned how to tell if your model is actually "accurate." Well, today's the day we look under the hood and realize that most models are actually lazy students... if you give them a chance to cheat, they will.

### The "dumb" way to talk to computers: one-hot encoding

Last time we talked about embeddings (the cool, multi-dimensional way to represent data). But before embeddings, we had one-hot encoding.

Think of it like a giant checklist of "Yes/No" questions. If you have three colors, Red, Blue and Green, one-hot encoding represents Red as `[1,0,0]`, Blue as `[0,1,0]`, and Green as `[0,0,1]`.

So with one-hot encoding- the whole idea is simple, but it's "dumb." Why? Because in this math, Red is just as different from Pink as it is from a Tractor. There's no nuance, no relationships, and if you have 10,000 categories your spreadsheet suddenly has 10,000 extra columns, which gets expensive fast. It's fine for a handful of categories (say, a column with three possible values), but for anything bigger we graduate to embeddings. Good to know the difference!

### Don't split your data randomly!

This is where a lot of people mess up. When you train a model, you split your data into a **training set** and a **validation set**, usually 80/20, and the default move is to shuffle randomly first.

**Don't do that** with time series data (sales, stock prices, anything ordered by date). A random split lets your model cheat. It sees data from Tuesday, skips Wednesday, and sees Thursday. When you ask it to predict Wednesday, it's not "predicting", it's just interpolating between two days it already saw.

Instead, split your data by time. Use the first 18 months to train and the *last* 6 months to validate. Now the model has to predict a future it hasn't seen, which is the job you actually need it to do, rather than just filling in the gaps in the past.

### Accuracy is often a liar

We all want a high accuracy score. It feels good. But it can be badly misleading.

Imagine you're building an AI to detect a super rare disease that only 1 in 1,000 people have. If I build a "model" that just says **"No, you don't have it"** to every single person, my model is **99.9% accurate.** I'd be a hero on paper, but a disaster in the real world because I missed every single sick person.

So what do you do instead? Look at more than one number:

1. **Precision and recall.** Recall asks: of the real cases, how many did you catch? Precision asks: of the alarms you raised, how many were real? The "always no" model has a recall of zero, which exposes it immediately.
2. **The confusion matrix.** A literal table that shows exactly which classes the model mixes up.
3. **The eye test.** Actually look at the rows your model got wrong. Is there a pattern to its failures?

For forecasts, also check the *trend*. Plot the predictions against the actuals over time, and if the model gets the overall trend wrong, a good average score won't save it.

### The real lesson

Training a model isn't just hitting "Run" and watching the loss go down. It's about setting up a fair test the model can't cheat on. Give it a random split and a single metric, and it'll find the path of least resistance, which usually isn't real learning.

Think of a student who memorizes a practice test and aces it because they remember all the questions and answers. As soon as you give them the real test with shuffled questions and different wording, they're lost, because they never understood the concepts... they only memorized the practice test!
