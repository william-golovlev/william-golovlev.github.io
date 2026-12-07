---
layout: post
title: "The AI Compass: Gradients & The Mountain of Loss"
date: 2026-01-26 12:00:00 -0800
description: "With 1,000 knobs you can't just guess which way to turn them. The gradient is the compass that points the model downhill."
image: /assets/blog-images/16.png
tags: ["Machine Learning", "Gradients", "AI Tutorial", "Neural Networks", "Optimization"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/26/ai-compass-gradients.html"
---

So we have our radio knobs (weights) and our scorecard (loss). But what if you have 1,000 knobs? You can't just guess which way to turn each one, you need a compass. That's the gradient- it tells the model which direction is downhill toward a better score.

## The mountain in the fog

Picture yourself on a foggy mountain peak, trying to reach a warm cabin down in the valley.

You can't see the cabin (the perfect answer), but you can feel the tilt of the ground under your boots. The gradient is a measurement of that tilt. It tells you which way is up, so you know to step the other way.

## Step size (learning rate)

Even with a compass, you still have to pick how big a stride to take. In AI that's the learning rate (`lr`).

Too small and you're taking baby steps, you'll be on that mountain forever. Too big and you're leaping blindly, maybe right over the valley and onto a different mountain entirely!

<div class="video-container">
  <iframe 
    width="560" 
    height="315" 
    src="https://www.youtube.com/embed/4MvNlbuj4v8" 
    title="The AI Compass: Gradients & The Mountain of Loss" 
    frameborder="0" 
    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
    allowfullscreen>
  </iframe>
</div>

## Back to the code

Remember `requires_grad` from the [tensors post]({% post_url 2026-01-25-tensors-explained %})? This is where it pays off. Because PyTorch tracked the history of our tensors, it can calculate the gradient for us automatically.

```python
# The "Magic" button
loss.backward()

# Now our coeffs have a "compass" attached to them!
print(coeffs.grad)
```

Each knob gets its own gradient. If a knob's gradient is positive, turning that knob up would make the loss worse, so we turn it down. That's why the update step is `coeffs.sub_(coeffs.grad * lr)`: subtract the gradient, scaled by the step size.

### The "zero grad" mystery

You'll see `coeffs.grad.zero_()` in my code. Why? Gradients accumulate- each `backward()` call adds to whatever is already there. If you don't wipe the compass after every step, the model follows directions from your last position and your current one at the same time. Kinda like trying to go north and south at once...

## Why this matters

The gradient is the difference between guessing and optimizing. We're not changing numbers at random, every adjustment moves the loss downhill, step by step, until it's as low as it'll go.

Next, we put it all together in the complete training loop and follow this compass to the valley.

---

This is part 4 of my AI fundamentals series. If you missed the earlier posts on [tensors]({% post_url 2026-01-25-tensors-explained %}), [loss functions]({% post_url 2026-01-25-ai-loss-functions %}), and [weights and biases]({% post_url 2026-01-26-ai-radio-knobs %}), start there.

Let me know what you think on [LinkedIn](https://www.linkedin.com/in/william-golovlev/), and stay tuned for the final video in this series where we run the complete training loop!
