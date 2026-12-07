---
layout: post
title: What is Retrieval-Augmented Generation (RAG)?
date: 2025-09-08 10:00:00 -0800
description: "LLMs make stuff up and are stuck in the past. RAG is how you fix that, here's the quick version."
image: /assets/blog-images/1.png
tags: ["AI/ML", "RAG", "Retrieval-Augmented Generation", "LLM", "AI Architecture"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2025/09/08/what-is-rag.html"
---

I'm planning to go deep on RAG in future posts, but here's the quick version to get you started.

Models like GPT-4 can write code and answer questions, but they have two big problems: they hallucinate (make stuff up), and they're stuck in the past, with no knowledge beyond their training date. So how do we fix that without building a whole new model? That's where **RAG** (Retrieval-Augmented Generation) comes in, and it helps with both.

### What RAG actually does

Picture an LLM as a brilliant student who read every book in the library up to their training cutoff. RAG hands that student a library card and says "look it up before you answer."

It works in two steps:

1. **Search first:** when you ask something, the system searches your documents (or the web) for relevant passages.
2. **Answer second:** it passes those passages to the LLM along with your question, so the model answers from real, current data instead of memory.

Say you ask "what's our refund window?"- a RAG bot pulls the paragraph from your policy doc and answers from that, instead of guessing.

### Why it's worth using

The big one is accuracy. Give the model the facts and it hallucinates less, which matters a lot for business use. It also keeps things current: the model is frozen at its training cutoff, and RAG connects it to today's data (news, stock prices, whatever you index).

A couple more perks:

- RAG can show its sources, so you can actually check what it's saying.
- It's cheap to customize. Want an AI that knows your products? Point it at your docs instead of retraining a model (which costs thousands).

RAG isn't magic though. If the search step pulls the wrong passages, the answer will be wrong too... retrieval quality is most of the work.

### RAG in the real world

Companies are already shipping it: customer service bots that actually know company policy, medical tools that read the latest research, legal assistants that reference case law, you name it.

If you want to work in AI, RAG is one of the first things worth understanding, so go play with it!
