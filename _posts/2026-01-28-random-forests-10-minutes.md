---
layout: post
title: Random Forests in 10 Minutes - Wisdom of the Crowd
date: 2026-01-28 12:00:00 -0800
description: "Neural networks need a lot of babysitting. A Random Forest is 100 simple trees voting, and on tabular data it's kinda hard to beat."
image: /assets/blog-images/18.png
tags: ["Machine Learning", "Random Forest", "Decision Trees", "AI Tutorial", "PyTorch"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/27/random-forests-10-minutes.html"
  - "/ai/ml/2026/01/28/random-forests-10-minutes.html"
---

Last post we built a neural network from scratch. It worked, but it needed constant babysitting: learning rates, gradients, normalization. So what if there was an algorithm that's much harder to break and often does better on tabular data? That's the **Random Forest**.

<div style="text-align: center; margin: 2rem 0;">
  <iframe width="560" height="315" src="https://www.youtube.com/embed/KltwEHLvto4" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>

Still **Pandas** for the data and **PyTorch** logic for the mechanics, but the strategy has changed. Instead of one complex brain, we use a "committee" of 100 simple Decision Trees. If you missed how we prep the Titanic data, check out my full series here: [https://www.youtube.com/@WillGWithAI](https://www.youtube.com/@WillGWithAI)

---

### The Decision Tree 🌲

Before you have a forest, you need a tree. A Decision Tree is just a chain of yes/no questions.

**The logic:** Is the passenger male? If yes, was their ticket 3rd class?

**The problem:** A single tree is a perfectionist. It memorizes the training data so well that it falls apart on any passenger it hasn't seen before. That's **overfitting**.

> **Thought Provoker:** If you ask one person for medical advice, they might be wrong. If you ask 1,000 people and take the most common answer, you're tapping into the "Wisdom of the Crowd." At what point does a group of simple thinkers beat one genius expert?

---

### Bagging: Diversity Through Randomness 🎲

How do we make sure our 100 trees aren't all just clones of each other? **Bagging** (Bootstrap Aggregating), plus a bit of extra randomness.

Each tree gets a random subset of passengers. And at every split, the tree only gets to choose from a random subset of **features** (like Age, Sex or Fare). At one split, Tree A might only get to pick between Age and Siblings. At another, Tree B might only get Fare and Pclass.

The trees see different things, so they make different mistakes. Average their votes and the mistakes mostly cancel out.

**Challenge:** After watching the video, can you explain why we deliberately hide some columns at each split? What would happen if every tree got to split on "Sex" first?

---

### Why the Forest Is So Stable 🏛️

Random Forests don't really care if your data is noisy or you forgot to normalize your numbers.

A single passenger with a $500 ticket won't wreck a Random Forest the way it can throw off a neural network's gradients. And there's no babysitting- no exploding gradients, no hunting for a learning rate like exactly 2.0. You just grow the trees and let them vote.

> **Thought Provoker:** If Random Forests are more stable and easier to build, why did we spend so much time on neural networks? Are there some problems a forest simply can't "see"?

---

### Picking the Right Tool 🌐

I'm starting to realize that "AI" isn't one specific thing, it's a toolbox. Sometimes you want the precision of a neural network, other times you want a Random Forest that just works. We hit high accuracy again here, but traded mathematical elegance for logical voting.

My rule of thumb: for tabular data (rows and columns, like a spreadsheet), try a Random Forest first. It's a strong baseline with very little tuning. Reach for a neural network when the data or the problem actually needs it.

I'm still reeling from how much simpler this was than the NN training loop... is simpler always better? Not always, but it's a great place to start!
