---
layout: post
title: "The Atoms of AI: Understanding Tensors"
date: 2026-01-25 09:00:00 -0800
description: "Tensors sound like physics homework, but they're just numbers with a memory- and everything in machine learning is built on them."
image: /assets/blog-images/13.png
tags: ["Machine Learning", "Tensors", "PyTorch", "AI Tutorial", "Neural Networks"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/25/tensors-explained.html"
---

Start digging into how AI works and you hit the word "tensor" almost immediately. It sounds like some complex term from a physics textbook, right? The idea is actually simple, and everything else in machine learning is built on it.

In this first part of my learning series, I wanted to break down what a tensor actually is and why we use them instead of Python lists or Excel-style spreadsheets.

<div class="video-container">
  <iframe 
    width="560" 
    height="315" 
    src="https://www.youtube.com/embed/zzjUZ0q9J1c" 
    title="The Atoms of AI: Understanding Tensors" 
    frameborder="0" 
    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
    allowfullscreen>
  </iframe>
</div>

### What is a tensor?

A tensor is a block of numbers with any number of dimensions. A matrix is just the 2D case.

- A scalar (a single number like 99) is a rank zero tensor.
- A list of numbers is a rank one tensor.
- A grid, or matrix, is a rank two tensor.

And it keeps going from there. A batch of 32 color images, each 224 by 224 pixels, is a rank four tensor with shape `[32, 3, 224, 224]`: images, color channels, height, width.

We usually picture them as grids, but in ML libraries they do a lot more than just store data...

### Why not just use a DataFrame?

If you've done any data work in Python, you probably know Pandas DataFrames and NumPy arrays. So why not use those?

DataFrames are built for humans. The labels and indexes make them easy for us to read, but the computer doesn't care about labels- it wants raw numbers, fast. NumPy arrays are already just raw numbers though, so what do tensors add on top? GPU support and automatic gradient tracking (autograd). That second one is the important part.

### The secret sauce: tracking history

The most important thing I learned is that tensors in PyTorch or TensorFlow have a "memory."

When you do math on a tensor, you don't just get a result back. The library records every operation that led to it, in something called a computational graph.

In PyTorch that recording is controlled by `requires_grad`. When it's on, the tensor keeps its history, and that's what makes learning possible:

1. The model makes a prediction.
2. It measures the error.
3. It uses that recorded history to work backward and figure out which numbers (weights) to adjust for a better result next time.

Without that history, the model would have no way to learn from its mistakes.

### Turning the knobs

Think of a model like an old radio. Training means turning the knobs until the signal comes in clear, and tensors are what let the computer work out how much to turn each knob.

Sometimes you want to pause the recording though. When you're actually updating the knobs, you don't want that update tracked as part of the history. That's what `torch.no_grad` is for- it turns tracking off while you make the adjustment.

So tensors are fast, they're purely numbers, and they remember the path that produced a result. That memory is what lets a machine learn.

I'm still learning this as I go, and the jargon is kinda a lot at first (don't worry if it doesn't all click yet). But once you see a tensor as "a grid of numbers with a memory," the rest of ML gets way easier to follow. Next up: [loss functions]({% post_url 2026-01-25-ai-loss-functions %}), the scorecard that tells a model how wrong it is.

Let me know what you think on [LinkedIn](https://www.linkedin.com/in/william-golovlev/), and stay tuned for more videos in this series!
