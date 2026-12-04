---
layout: post
title: "AI Loss Functions: How a Model Knows It Is Wrong"
date: 2026-01-25 12:00:00 -0800
description: "Understanding how AI models measure their mistakes and learn from them."
image: /assets/blog-images/14.png
tags: ["Machine Learning", "Loss Functions", "AI Tutorial", "Neural Networks", "Model Training"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/25/ai-loss-functions.html"
---

In my [last post]({% post_url 2026-01-25-tensors-explained %}) I covered tensors, the "memory" of a machine learning model. This one is about the scorecard that tells the model whether it's getting better or just guessing. That scorecard is the loss function.

<div class="video-container">
  <iframe 
    width="560" 
    height="315" 
    src="https://www.youtube.com/embed/ISFBiGgdIYY" 
    title="AI Loss Functions: How a Model Knows It Is Wrong" 
    frameborder="0" 
    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
    allowfullscreen>
  </iframe>
</div>

### The dartboard analogy

You're throwing darts. You remember exactly how you threw each one (angle, speed, release), but there's a catch: you can't see where the bullseye is.

You'll never improve that way. You hit the wall, but you don't know how far off you were, so you can't adjust the next throw. The loss fixes that. It's a single number for how far your throw landed from the bullseye.

### Watching it learn

To see this in action I used [TensorFlow Playground](https://playground.tensorflow.org/), which shows a model classifying points in real time.

A fresh model is neutral. It doesn't know which areas are "blue" and which are "orange," so it starts with a failing grade of around 0.5 loss. As it runs through epochs (loops over the training data), the colored regions on screen get sharper. That's the loss dropping as the model gets more confident.

### Learning too fast

You might think you should crank the learning rate to the max so the model learns instantly. Don't. If it learns too fast, the math blows up: the numbers get huge and stop making sense.

A moderate learning rate lets the model settle into the right "shape" for the data instead of overshooting and crashing. If your loss suddenly jumps or turns into `NaN`, a too-high learning rate is the first thing to check.

### How it all collapses into one number

Data passes through the network's layers, and each layer has weights. I think of those weights as radio knobs.

The input (say, coordinates on a graph) gets multiplied and shifted by those knobs. At the end, all of that gets boiled down to a single number, the loss. In my example:

1. Take the model's prediction.
2. Subtract the correct answer.
3. Take the absolute value, because we only care how far off we were, not whether we were too high or too low.
4. Average those errors across all the data points.

That recipe has a name: mean absolute error (MAE). Other loss functions square the error instead, but the idea is the same: one number, lower is better.

### The rewind button

Because tensors remember their history, we can hit a rewind button called `backward()`. It carries the error back through every operation and works out how much each knob (weight) contributed to the mistake.

[Next up]({% post_url 2026-01-26-ai-radio-knobs %}): how the model actually turns those knobs to fix itself.

---

**Check out the interactive tool mentioned in the video:** [TensorFlow Playground](https://playground.tensorflow.org/)

Let me know what you think on [LinkedIn](https://www.linkedin.com/in/william-golovlev/), and stay tuned for the next video in this series!
