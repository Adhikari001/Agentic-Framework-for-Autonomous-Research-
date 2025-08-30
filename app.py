from agents.planner import run_planner_agent
from agents.researcher import run_researcher_agent
from agents.summarizer import run_summarizer_agent
from agents.writer import run_writer_agent_html_only

def main():
    debug = True  # Set to True for debug mode
    print("Agentic Research Assistant Pipeline Started")

    # STEP 1: Get user topic input
    topic = input("Enter a topic you want to research: ").strip()

    # STEP 2: Planner Agent - breaks topic into sub-questions
    print("Running Planner Agent...")
    sub_questions = run_planner_agent(topic=topic, questionLimit=4)
    print(f"Generated {len(sub_questions)} sub-questions.\n\n\n")

    # STEP 3: Researcher Agent - retrieves links for each sub-question
    print("Running Researcher Agent...")
    research_links = run_researcher_agent(queries=sub_questions)
    print(f"Retrieved research links:\n{research_links} \n\n\n")

    # STEP 4: Summarizer Agent - summarizes content from the links
    print("Running Summarizer Agent...")
    combined_summary = run_summarizer_agent(research_links, debug=debug)
    print("Combined summary generated.")

    # STEP 5: Writer Agent - saves final HTML
    print("Running Writer Agent...")
    run_writer_agent_html_only(combined_summary['summary'])

    print("Done! Output saved in the output/ directory.")

if __name__ == "__main__":
    main()
