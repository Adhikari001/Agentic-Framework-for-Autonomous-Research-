import time
import csv
from agents.planner import run_planner_agent
from agents.researcher import run_researcher_agent
from agents.summarizer import run_summarizer_agent

def evaluate_agentic_system(topics):
    debug = True
    """Run the full pipeline on a list of topics and record evaluation metrics."""
    metrics = []
    for topic in topics:
        run_data = {"topic": topic}
        # Planner
        start = time.perf_counter()
        sub_questions = run_planner_agent(topic=topic)
        run_data["num_subquestions"] = len(sub_questions)
        run_data["planner_time"] = time.perf_counter() - start
        # Researcher
        start = time.perf_counter()
        research_links = run_researcher_agent(queries=sub_questions)
        run_data["num_links"] = len(research_links)
        run_data["researcher_time"] = time.perf_counter() - start
        # Summariser
        start = time.perf_counter()
        result = run_summarizer_agent(research_links, debug=True)
        summary_text = result.get("summary", "")
        run_data["num_failed_links"] = len(result.get("failed_links", []))
        run_data["summary_word_count"] = len(summary_text.split())
        run_data["summariser_time"] = time.perf_counter() - start
        run_data["total_time"] = run_data["planner_time"] + run_data["researcher_time"] + run_data["summariser_time"]
        metrics.append(run_data)
    # Optionally write to CSV
    fieldnames = list(metrics[0].keys())
    with open("evaluation_metrics.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(metrics)
    return metrics

# Example usage:
topics = [
    "Impact of artificial intelligence on healthcare",
    "Renewable energy sources and their future",
    "History of quantum computing",
]
evaluate_agentic_system(topics)
