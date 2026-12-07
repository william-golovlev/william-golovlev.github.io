---
layout: post
title: "The Radio Knobs of AI: Weights, Biases, and the Learning Loop"
date: 2026-01-26 00:00:00 -0800
description: "A score is useless if you don't know how to change it. Here are the only two things a model can actually move, and the loop that moves them."
image: /assets/blog-images/15.png
tags: ["Machine Learning", "Weights", "Biases", "AI Tutorial", "Neural Networks", "Model Training"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2026/01/26/ai-radio-knobs.html"
---

In my [last post]({% post_url 2026-01-25-ai-loss-functions %}) we found the scorecard (loss). But a score is useless if you don't know how to change it, right? So this post is about the only two things a model can actually move: weights and biases. Then we run the whole learning loop.

## What are we actually turning?

Think of a model like an old-school radio. To get the signal clear, you have to twist the knobs.

**Weights** decide how much each input matters. Predicting house prices? "Number of rooms" gets a big weight. The color of the mailbox? A tiny one.

**Biases** are the baseline, the starting value before any input is considered. If you remember `y = mx + b` from school, `m` is the weight and `b` is the bias.

### The code

My `init_coeffs` function sets up the knobs. `torch.rand` gives random numbers between 0 and 1, and the `- 0.5` shifts them to between -0.5 and 0.5, so every knob starts near zero without leaning either way.

```python
def init_coeffs(n_coeffs):
    # Creating our knobs and centering them at 0
    return (torch.rand(n_coeffs) - 0.5).requires_grad_()
```

*`requires_grad_()` tells the tensors to record every operation that touches these knobs. That recorded history is how the model later figures out which way to turn them.*

---

## The compass: gradients

If you had 1,000 knobs, you'd be guessing forever. You need a compass that says which way to turn each one, and that compass is the gradient.

### The mountain in the fog

Imagine you're standing on a foggy mountain (high loss) and want to get to the valley (low loss). You can't see the bottom, but you can feel the slope under your feet.

The gradient is that slope. Gradient descent is taking a step downhill.

### Step size (learning rate)

How big is each step? Too small and you'll never reach the valley. Too big and you jump right over it. In the code the step size is `lr`, the learning rate.

*Why `coeffs.grad.zero_()`? PyTorch adds new gradients on top of old ones. If you don't wipe them after each step, the model follows stale directions mixed with new ones and gets lost.*

I go deeper on gradients in [the next post]({% post_url 2026-01-26-ai-compass-gradients %}).

---

## The full loop

We've got the tensors, the scorecard, the knobs, and the compass. Now we put them all together.

From simple linear regression to ChatGPT, training follows the same basic 4-step loop:

1. **Predict:** the model makes a guess.
2. **Loss:** the scorecard says how far off it is.
3. **Backward:** the gradient finds the downhill direction.
4. **Step:** turn the knobs a little in that direction, then go again.

Here's the whole engine in a few lines of PyTorch:

```python
# 1. Start the game
coeffs = init_coeffs(n_coeffs)

# 2. Check the score
loss = calc_loss(coeffs, indeps, deps)

# 3. Find the way downhill
loss.backward()

# 4. Take the step
with torch.no_grad():
    coeffs.sub_(coeffs.grad * lr)
    coeffs.grad.zero_()
```

That's one pass. Training is just steps 2 to 4 repeated in a loop.

**The result:** I ran it 10 times, and the loss dropped from 0.51 to 0.02. The model didn't "think"- it just followed the compass until it stopped being wrong.

<div class="video-container">
  <iframe 
    width="560" 
    height="315" 
    src="https://www.youtube.com/embed/kfLRVfHFnmI" 
    title="The Radio Knobs of AI: Weights, Biases, and the Learning Loop" 
    frameborder="0" 
    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
    allowfullscreen>
  </iframe>
</div>

---

Tensors, loss, weights and biases, gradients... the same pieces show up whether the model is a tiny regression or a large language model. Next I zoom in on gradients, then build it all from scratch!

Let me know what you think on [LinkedIn](https://www.linkedin.com/in/william-golovlev/).
