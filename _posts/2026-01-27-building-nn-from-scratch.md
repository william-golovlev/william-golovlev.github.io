---
layout: post
title: Turning the Key - Building a Neural Network From Scratch
date: 2026-01-27 12:00:00 -0000
description: "The finale of my series- no scikit-learn shortcuts, just PyTorch, a Titanic dataset and the 4-step loop that makes a model learn."
image: /assets/blog-images/17.png
tags: ["Neural Networks", "PyTorch", "Machine Learning", "Deep Learning", "Gradient Descent", "AI Tutorial"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/27/building-nn-from-scratch.html"
  - "/2026/01/27/building-nn-from-scratch.html"
---

Most people treat AI like a black box: data goes in, a prediction pops out. But how does it actually get there? This is the finale of my series and it's all code. We walk through the model that predicts Titanic survivors and watch it get smarter in real time.

<div style="text-align: center; margin: 2rem 0;">
  <iframe width="560" height="315" src="https://www.youtube.com/embed/DQdX1Xsgvg4" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>

No `scikit-learn` shortcuts here. It's **PyTorch Tensors**, manual **Gradient Descent** and our own **Matrix Multiplication**, so you can see exactly how a machine "learns." (If you don't know what any of these terms are, you should look them up before continuing. My series covers them on YouTube! [https://www.youtube.com/@WillGWithAI](https://www.youtube.com/@WillGWithAI))

---
### The Master Loop: 4 Steps ⚙️

Every neural network trains on the same cycle. Here's what my `train_model` function does, step by step:

1. **Forward pass.** Push the passenger data through the weights and wrap the result in a Sigmoid. Sigmoid squashes any number into the 0 to 1 range, so we can read the output as a probability.
2. **Loss.** Compare the model's prediction to the real survival records, using something like mean squared error or cross-entropy. Lower loss means a better model.
3. **Backward pass.** Call `loss.backward()` to get the downhill slope (gradient) for every weight. The loss is a tensor that remembers how it was computed. That's PyTorch's automatic differentiation, and it's the thing a numpy array, Pandas dataframe or plain list can't give you.
4. **Step.** Nudge the weights (our "radio knobs") to be a little less wrong: subtract gradient × learning rate from each one. Then reset the gradients with `layer.grad.zero_()` (more on that below).

> **Thought Provoker:** If an AI is just a series of matrix multiplications and subtractions, at what point does "math" become "intelligence"? Or is "intelligence" just a word we use for very complex statistics? As of writing this article, it feels crazy to me that some tabular data and basic linear algebra can predict survival on the Titanic this well.

---

### Why Sigmoid (and Normalization) Matter 🔄

You'll see the results wrapped in `torch.sigmoid()`. Without it, the model just spits out arbitrary, huge numbers.

- **Normalization:** We divide each input by its max value. Why? Because an Age of 80 shouldn't look 80x more important than a Class of 1 just because the number is bigger.
- **Sigmoid:** Turns the output into a clean 0 to 1 answer.

**Challenge:** Take a look at the `LogFare` column we created. After watching the video, can you explain in your own words why we took the log of the fare instead of using the raw dollar amount?

---

### The `zero_grad` Line 🧭

`layer.grad.zero_()` is one of the most confusing lines for beginners. In PyTorch, gradients *accumulate* across every `backward()` call. If you don't clear them after each step, the model follows directions from where it *used* to be, not where it is now. In the video I compare it to a GPS- you want it pointing from your current position, not from the last turn.

- **Delete that line and see what happens.** The model will likely blow up, taking huge erratic steps until the numbers turn into `NaN` (Not a Number). Computers have limits, just like you do.
- **A human parallel?** When you learn from a mistake, do you carry the old "bad" data with you, or start fresh? I'm making connections with our brain and AI here, but I'm not sure if I'm ready to answer that question personally...

---

### What's Next 🌐

The engine works. Loss went down and we hit 83% accuracy. But running the code (or watching the video) is only half the battle. The useful part is knowing *why* it works and *where* it breaks. I can't stress enough- if you watch the video, please deep dive into any terminology that's new to you.

- **Overfitting:** If we ran this loop 10,000 times, would the model get smarter, or just memorize who survived?
- **Bias in the data:** This data is from 1912. Can the model tell us anything about a shipwreck in 2026?

I have such a different perspective on AI now that I see how it works on a low level. I can't wait to see what I can build with this knowledge!
