# Learn LangChain by building

**English** · [Español](README.es.md) · 🎮 [**Play the game**](https://xcerox.github.io/lang-framework-course-game/game.html) · 🌐 [Interactive guide](https://xcerox.github.io/lang-framework-course-game/)

A hands-on book for learning the LangChain ecosystem **in Python** (LangChain, LangGraph,
LangSmith and Deep Agents) with the current API (LangChain 1.x, LangGraph 1.x). It follows the
order of the [LangChain Academy](https://academy.langchain.com/) courses. Every chapter ends
with a project you build yourself, and every model it uses is **free**.

> 📘 **The chapters are written in Spanish.** This README, the [game](https://xcerox.github.io/lang-framework-course-game/game.html) and the
> [interactive guide](https://xcerox.github.io/lang-framework-course-game/) are available in English and Spanish.

> Written against `langchain 1.7.1`, `langchain-core 1.9.6`, `langgraph 1.3.5`,
> `langchain-openai 1.8.11` and `langchain-openrouter 0.3.1` (December 2026). Before it was
> written, every piece of code was checked against the official docs (via Context7), so you
> don't learn deprecated APIs: `LLMChain`, `initialize_agent` and LCEL-as-the-center-of-everything
> are no longer the recommended path.

---

## The ecosystem at a glance

"LangChain" today is a family of pieces stacked on each other:

```mermaid
flowchart TB
    DA["<b>Deep Agents</b><br/>harness for long-running agents"]
    LC["<b>langchain</b><br/>init_chat_model · messages · @tool · create_agent"]
    LG["<b>LangGraph</b><br/>stateful graph runtime"]
    CORE["<b>langchain-core</b><br/>messages · runnables · tools"]
    INT["<b>Integrations</b><br/>langchain-openai · langchain-openrouter · …"]
    LS["<b>LangSmith</b><br/>observe · evaluate · deploy"]

    DA --> LC --> LG --> CORE
    LC --> INT
    LS -. traces .- DA
    LS -. traces .- LC
    LS -. traces .- LG
```

## One codebase, two free engines

Every chapter creates its model with `book.create_model()`
([src/book/models.py](src/book/models.py)). A single environment variable, `PROFILE`,
decides where the call goes. The chapter code never changes:

```mermaid
flowchart LR
    code["Your chapter code"] --> cm["create_model()"]
    cm --> icm["init_chat_model"]
    icm -- "PROFILE=lmstudio" --> oa["ChatOpenAI"] --> lms["LM Studio<br/>localhost:1234 · your Mac"]
    icm -- "PROFILE=openrouter" --> orr["ChatOpenRouter"] --> orapi["OpenRouter<br/>:free models"]
```

| Engine | Where it runs | Good for |
|--------|---------------|----------|
| **LM Studio** | Locally, on a MacBook Pro M4 Pro (24 GB) | Iterating freely: no internet, no rate limits |
| **OpenRouter** | Remote models with the `:free` suffix | Validating against bigger models and a real external API |

## How each chapter works

```text
chapters/NN-topic/
├── README.md        ← the reading (short theory + annotated code)
├── examples/        ← scripts you run while reading
└── exercise/
    ├── TASK.md ← what you have to build
    ├── *.py         ← template with TODOs (you write the code here)
    └── tests/       ← tests that check your solution (no tokens spent)
```

```mermaid
flowchart LR
    R["📖 Read<br/>README.md"] --> X["▶️ Run<br/>examples/"] --> S["✍️ Solve<br/>fill the TODOs"] --> T["✅ Test<br/>uv run pytest"] --> V["🔍 Review<br/>REVIEW.md"]
    V -. next chapter .-> R
```

1. **Read** the chapter's `README.md`.
2. **Run** the examples: `uv run chapters/01-models-and-messages/examples/01_hello_model.py`
   (LM Studio by default, or prefix it with `PROFILE=openrouter`).
3. **Solve** the exercise by filling in the `TODO`s.
4. **Test**: `uv run pytest chapters/01-models-and-messages/exercise`. The tests use
   `GenericFakeChatModel`, so they make no real calls.
5. **Get a review**: ask Claude to *"review the chapter 1 exercise"*. The review covers
   correctness, idiomatic use of the current API and design, and its notes go in
   `exercise/REVIEW.md`.

## Setup (once)

Full guide in [Chapter 0](chapters/00-setup/README.md). In short:

```bash
uv sync                      # creates .venv with Python 3.12 and every dependency
cp .env.example .env         # pick PROFILE and set your OPENROUTER_API_KEY
lms server start             # with a model loaded in LM Studio
uv run check-connection all # checks invoke, stream, tools and structured output
```

`uv` manages Python for you, so you don't need to install it separately. Add packages with
`uv add package` (never `pip install`). To use the other engine for a single command:
`PROFILE=openrouter uv run ...`

<details>
<summary><b>Which local model fits in 24 GB?</b></summary>

| `LMSTUDIO_MODEL` | Download | Use |
|------------------|---------:|-----|
| `google/gemma-4-12b` | ~7.4 GB | **Default.** Good balance: tools, vision and reasoning |
| `google/gemma-4-e4b` | ~5.9 GB | The fastest; great for iterating on exercises |
| `google/gemma-4-26b-a4b` | ~15.6 GB | The highest-quality model that fits (MoE). Tight on memory: use context ≤ 16k |

</details>

<details>
<summary><b>Free OpenRouter models</b></summary>

| `OPENROUTER_MODEL` | Notes |
|--------------------|-------|
| `z-ai/glm-5.3:free` | **Default.** Large and capable, 1M context |
| `google/gemma-4-31b-it:free` | Big sibling of the local model, useful for comparing |
| `openrouter/free` | OpenRouter picks an available free model |

Free models have per-minute and daily limits. A `429` means wait a moment.
Free providers may train on your prompts, so don't send them personal or work data.

</details>

---

## Roadmap

Status: ✅ written · 🚧 in progress · ⬜ planned

### Part I — LangChain: the agent (≈ *Introduction to LangChain – Python*)

| # | Chapter | Chapter project | Status |
|---|---------|-----------------|--------|
| 0 | [Setup: uv, LM Studio on the Mac, free OpenRouter](chapters/00-setup/README.md) | `check-connection` green with both profiles | ✅ |
| 1 | [Models and messages: `init_chat_model`, `invoke`, `stream`, `batch`](chapters/01-models-and-messages/README.md) | Terminal chat with history and token counter | ✅ |
| 2 | Tools (`@tool`) and your first agent with `create_agent` | Assistant with a calculator and a clock | ⬜ |
| 3 | Structured output (Pydantic, `ToolStrategy`, `with_structured_output`) | Invoice / email data extractor | ⬜ |
| 4 | Short-term memory: checkpointers and `thread_id` | Chat with per-user memory | ⬜ |
| 5 | Multimodal messages (images, PDF) | Receipt reader from an image | ⬜ |
| 6 | **Capstone:** Personal chef | Agent that plans recipes from what's in your fridge | ⬜ |

### Part II — Advanced agents

| # | Chapter | Project | Status |
|---|---------|---------|--------|
| 7 | MCP: connecting external tools | Agent that uses an MCP server | ⬜ |
| 8 | Agent context and state (`context_schema`, custom state) | Agent that knows the user | ⬜ |
| 9 | Multi-agent systems (subagents as tools, handoffs) | Multi-agent **wedding planner** | ⬜ |

### Part III — Production-ready agents

| # | Chapter | Project | Status |
|---|---------|---------|--------|
| 10 | Middleware: what it is and how to write your own | Logging and limits middleware | ⬜ |
| 11 | Long conversations (summarization, trimming) | — | ⬜ |
| 12 | Human-in-the-loop (interrupts and approvals) | — | ⬜ |
| 13 | Dynamic agents (model / prompt / tools by context) | **Email assistant** with human approval | ⬜ |

### Part IV — LangGraph: full control (≈ *Introduction to LangGraph – Python*)

| # | Chapter | Project | Status |
|---|---------|---------|--------|
| 14 | Graphs: state, nodes, edges, router | Ticket classifier | ⬜ |
| 15 | State and reducers, multiple schemas | — | ⬜ |
| 16 | Streaming, breakpoints, editing state, time travel | — | ⬜ |
| 17 | Parallelism, subgraphs, map-reduce | **Research assistant** | ⬜ |
| 18 | Long-term memory with `Store` | Agent that remembers preferences | ⬜ |

### Part V — LangSmith and Deep Agents

| # | Chapter | Project | Status |
|---|---------|---------|--------|
| 19 | Observability: traces and Studio | Debug the chapter 13 agent | ⬜ |
| 20 | Evaluation: datasets, experiments, evaluators | An eval suite for your agent | ⬜ |
| 21 | Deep Agents: planning, filesystem, subagents | Long-running **sales assistant** | ⬜ |
| 22 | Deployment (Agent Server) | Deploy one of your agents | ⬜ |

The roadmap is alive: it adapts to how each chapter goes.

---

## Learn by playing

**▶ [Play *Context Window* in your browser](https://xcerox.github.io/lang-framework-course-game/game.html)**. There is nothing to install.

It is a short RPG that teaches chapter 1. Café Cloud opens in an hour and its assistant, Nimbo, is
broken: it forgets what customers say, and it leaves people without an answer when there is a queue.
You start at home and cross the city to a school where each floor is a chapter of the book. Floor 1 is
ready, with a classroom, your office, a kitchen, a living room, an archive and a server room.

- **Learn first.** Each member of the team teaches one idea with something to try: connecting a model,
  `invoke`, messages and roles, why the model has no memory, `stream` and `batch`.
- **Keep a notebook.** Every lesson becomes a page you can open at any time, even in the middle of a battle.
- **Then face the bosses.** To beat **Amnesia** you choose which messages to send to the model. To beat
  **Error 429** you tune `max_concurrency`.
- **Write real code.** The practice PC, which you can open from anywhere, has an editor and a console, with six practices guided step by
  step. When something fails, you see the line and an explanation.

It works on phones too, best in landscape: a joystick to walk and a red button to talk and act. On a
computer, everything can be done with the keyboard:

| Key | What it does |
|-----|--------------|
| Arrows / WASD | Walk, or move between options |
| Enter | Talk, choose |
| N | Open or close the notebook |
| M | Map with the rooms and your next goal |
| P | Practice PC |
| E | Lift: change floor or go out to the city |
| Esc | Title screen (reset, language, theme), or leave the code editor |
| Ctrl+Enter | Run your code on the practice PC |

The practice PC runs a simulator, not a real model: it understands the small part of Python these
practices need, and makes no network calls. The game complements the
[chapter 1 exercise](chapters/01-models-and-messages/exercise/TASK.md), it does not replace it.

## The interactive guide

**[Open the guide](https://xcerox.github.io/lang-framework-course-game/)**: an explorable ecosystem map, the two-engine switch, a token-growth
simulator for chat history, live `invoke` / `stream` / `batch` demos, the roadmap and a self-check quiz.

The guide and the game are single self-contained files ([`docs/index.html`](docs/index.html) and
[`docs/game.html`](docs/game.html)) with no dependencies and no build step. They are in English by
default and switch to Spanish with one click (or `?lang=es`). To use them offline, clone the repo and
open the files in any browser.
