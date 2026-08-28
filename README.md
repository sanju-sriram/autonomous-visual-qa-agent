# 🤖 Autonomous Visual Web Scraper & E2E Test Generator

An AI-driven testing agent that dynamically explores web applications using visual perception (**Ollama / LLaVA**) and browser automation (**Playwright**). The agent analyzes the DOM, injects visual element bounding markers, makes autonomous navigation decisions, and exports executable **pytest** test suites.

---

## 🌟 Key Features

* **Visual Element Injection**: Scans interactive DOM elements (buttons, inputs, links) and overlays indexed bounding boxes for visual AI parsing.
* **Autonomous Decision Engine**: Uses vision-language models (LLaVA via Ollama) to decide screen actions based on user goals.
* **Automated Code Generation**: Automatically outputs clean, runnable `pytest` + Playwright scripts based on recorded agent flows.
* **Interactive UI**: Lightweight control center powered by Streamlit for monitoring live execution, screenshots, and reasoning logs.

---

## 🛠️ Project Structure

```text
qa-agent-fresh/
├── dom_extractor.py   # DOM parsing & visual bounding box rendering via Playwright
├── agent_engine.py    # Vision LLM prompt logic & pytest code generator
├── app.py             # Streamlit web UI dashboard
├── requirements.txt   # Python dependency tracking
└── .gitignore         # Exclusion rules for virtual environments & cache
