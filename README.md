# Agentic Research Assistant

This project implements an **Agentic Framework for Autonomous Research** based on the Sense–Think–Act–Reflect cycle.  
It is designed to assist with research tasks by breaking down topics, retrieving sources, summarizing content, and producing structured HTML reports.

---

## 📌 Features

- **Planner Agent**: Breaks down a topic into sub-questions.
- **Researcher Agent**: Fetches resources using Google Custom Search API.
- **Summarizer Agent**: Condenses and merges text into concise summaries.
- **Writer Agent**: Refines output and generates clean HTML reports.
- Modular pipeline design – each agent can be independently updated or replaced.

---

## 🚀 Requirements

- Python 3.9+
- Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 🔑 API Key Setup

This project requires a **Google Custom Search API key** and a **Custom Search Engine (CSE) ID**.

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create an API key.
2. Set up a **Custom Search Engine (CSE)** and note down the `CX` ID.
3. Replace the placeholder values in your `.env` file:

```env
GOOGLE_API_KEY=REPLACE_WITH_YOUR_API_KEY
GOOGLE_CSE_ID=REPLACE_WITH_YOUR_CSE_ID
```

⚠️ **Important**: You must replace `REPLACE_WITH_YOUR_API_KEY` and `REPLACE_WITH_YOUR_CSE_ID` with your own valid credentials.

---

## ▶️ Running the Project

Execute the pipeline with:

```bash
python controller.py
```

- The program will prompt for a topic.
- The pipeline will generate sub-questions, retrieve resources, summarize results, and save a final HTML report inside the `output/` folder.

---

## 📂 Project Structure

```
.
├── controller.py        # Main orchestrator for the pipeline
├── planner.py           # Planner Agent (Sense stage)
├── researcher.py        # Researcher Agent (Think stage)
├── summarizer.py        # Summarizer Agent (Act stage)
├── writer.py            # Writer Agent (Reflect stage)
├── requirements.txt     # Python dependencies
├── .env                 # Store API keys here
└── output/              # Generated HTML reports
```

---

## ⚠️ Notes

- Some websites may block automated requests (403 errors). These are skipped automatically.
- The summarization step is the most time-consuming; expect ~1–2 minutes runtime per topic.
- Agents are modular; you can replace Mistral with other LLMs (e.g., LLaMA) by updating configurations.

---

## 📖 License

This project is developed as part of **CS7050NI Agentic Framework for Autonomous Research** coursework (Summer 2025).  
Use for educational purposes only.
