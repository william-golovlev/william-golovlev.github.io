---
layout: post
title: What is Retrieval-Augmented Generation (RAG)?
date: 2025-09-08 10:00:00 -0800
description: An introduction to RAG, the AI technique that enhances large language models with external knowledge.
image: /assets/blog-images/1.png
tags: ["AI/ML", "RAG", "Retrieval-Augmented Generation", "LLM", "AI Architecture"]
category: "AI/ML"
author: "William Golovlev"
redirect_from:
  - "/ai/ml/2025/09/08/what-is-rag.html"
---

I'm planning to go deep on RAG in future posts, but here's the quick version to get you started.

Models like GPT-4 can write code and answer questions, but they have two big problems: they hallucinate (make stuff up), and they're stuck in the past, with no knowledge beyond their training date.

**RAG** helps with both.

### What RAG Actually Does

Picture an LLM as a brilliant student who read every book in the library up to their training cutoff. RAG hands that student a library card and says "look it up before you answer."

It works in two steps:

1. **Search first:** when you ask something, the system searches your documents (or the web) for relevant passages.

2. **Answer second:** it passes those passages to the LLM along with your question, so the model answers from real, current data instead of memory.

Example: ask "what's our refund window?" and a RAG bot pulls the paragraph from your policy doc, then answers from that, instead of guessing.

### Why It's Worth Using

- **More accurate.** Give the model the facts and it hallucinates less. That matters a lot for business use.

- **Current info.** The model is frozen at its training cutoff; RAG connects it to today's data. News, stock prices, whatever you index.

- **Transparent.** RAG can show its sources, so you can check what it's saying.

- **Cheap to customize.** Want an AI that knows your products? Point it at your docs instead of retraining a model (which costs thousands).

RAG isn't magic, though: if the search step pulls the wrong passages, the answer will be wrong too. Retrieval quality is most of the work.

### Real World RAG

Companies are already shipping it: customer service bots that actually know company policy, medical tools that read the latest research, legal assistants that reference case law.

If you want to work in AI, RAG is one of the first things worth understanding.
