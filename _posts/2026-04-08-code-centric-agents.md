---
layout: post
title: "Beyond the JSON Bridge: The Rise of Code-Centric Agents"
date: 2026-04-08 12:00:00 -0800
category: "AI Engineering"
tags: ["AI Agents", "Code Agents", "ReAct", "Tool Calling", "Claude", "Gemini", "AI Architecture"]
image: /assets/blog-images/20.png
description: "Agents are going from asking to use a tool to writing the code that uses it- here's when that's worth it, and when it's a chainsaw for a grape."
author: "William Golovlev"
redirect_from:
  - "/ai engineering/2026/04/08/code-centric-agents.html"
---

## Two ways an agent can act

There are two main ways to let an AI agent actually do things: have it fill out a structured tool call, or have it write code. Most agents so far use the first one. The second is catching on fast, and knowing when to use which will save you a lot of pain.

### ReAct (JSON): the classic approach

"Reason + Act" (ReAct) has been the workhorse of agentic AI. The model outputs a structured JSON block, the system runs it, and the result gets fed back:

```json
{"tool": "weather", "args": {"city": "NYC"}}
```

It's predictable, safe and easy to debug. The model basically asks permission to use a tool, waits for the result, then decides what to do next.

### Code agents: the newer approach

Instead of filling in a fixed schema, the model writes a snippet of code that gets the job done. Rather than asking to use a weather tool, it might write:

```python
import requests
weather_data = requests.get(f"https://api.weather.com/v1/weather?city=NYC").json()
temperature = weather_data['current']['temp']
print(f"The temperature in NYC is {temperature}°F")
```

### The core shift: from asking to doing

**We're moving from models that ask to use a tool to models that write the logic to use those tools.** It's the difference between asking someone to pass you a screwdriver and just building the damn thing yourself.

---

## How the frontier models do it

### Claude (Anthropic): hybrid

For broad interactions like web search, Claude sticks with **Tool Calling** (structured JSON). On top of that, harnesses like Claude Code and the Claude Agent SDK can spin up **sub-agents** for multi-step work. That's a feature of the harness, not something hidden inside the model, but it works like a manager handing specific tasks to specialists.

### Gemini (Google): the thinking agent

Gemini leans on **"Thinking" as Chain-of-Thought (CoT)**, a hidden reasoning layer where it runs a Think -> Act -> Observe loop before giving you the final answer. Google emphasizes "native" tool use, where reasoning and execution are tightly coupled inside the model.

The Thinking block is kinda like an internal monologue that keeps the messy trial-and-error out of view. You see the chef's plated dish, not the burnt attempts and spilled ingredients.

---

## Rule of thumb: don't overengineer

If you just need the current temperature, a JSON tool call is perfect. It's fast, predictable and cheap.

Using a full code agent (VM spin-up, extra logic) for a basic API fetch is like using a chainsaw to cut a grape. You add complexity, security risk and latency for nothing.

### So when do code agents win?

1. **Ambiguity.** When the workflow isn't a straight line. "Clean this messy CSV and find the outliers" needs judgment, conditionals and iteration that are painful to express in JSON.
2. **Complex data types.** JSON can't carry non-serializable objects. Try passing a live database connection, a PyTorch model object or a big binary blob through it- you end up with 20 tool definitions for something code does in one line.
3. **Logic density.** Code lets the agent run if/else, loops and data transformations locally, without a round trip to the LLM for every tiny step. That matters a lot for speed and cost.

---

## Frameworks at a glance

| Framework | Primary Logic | Philosophy |
|-----------|---------------|------------|
| Hugging Face smolagents | Code-First | Minimalist; the agent writes Python. Extremely high efficiency for complex tasks. |
| LangGraph | State-First | Focuses on "cycles" and controlled graphs. Great for complex, repeatable business logic. |
| LlamaIndex ReAct | JSON-First | Optimized for RAG; uses tool-calling to fetch data and reason over documents. |

---

## The security elephant in the room

### The risk

A code agent is, by definition, an arbitrary code execution engine. Sooner or later it will try something you didn't want, either by mistake or through prompt injection. Plan for it.

### The fix: sandbox everything

Never run agent code on your host machine. EVER.

Use micro-VMs (Firecracker) or hardened containers with strict import controls. Allow only the libraries the agent actually needs (e.g., pandas, requests) and block `os`, `sys` and `subprocess` entirely.

Think of a chemistry lab: you don't let interns mix whatever they want in the main building. You give them a fume hood and a shelf of approved reagents.

---

## Choosing your architecture

Which one is "better"? Neither really, it depends on the job.

**Use ReAct/JSON** for rigid, predictable tool use and simple API calls, in high-security environments, or anywhere you need maximum control and observability.

**Use code agents** for open-ended data science work, complex tasks with real ambiguity, cases where using the tools takes actual logic, and heavy data processing.

My opinion as of writing: start with JSON tool calls, and switch to a code agent only when you catch yourself writing a pile of tools to work around what a few lines of code would do. Keep it simple until it can't be simple anymore!
