# agents/writer.py

from langchain_ollama import OllamaLLM
import markdown2
import os

def run_writer_agent_html_only(summary: str, output_dir: str = "output", filename: str = "output"):
    """
    Writer Agent to polish and save AI-generated summary as an HTML file.

    Args:
        summary (str): The combined summary from the summarizer agent.
        output_dir (str): Directory to save the HTML file.
        filename (str): Base name for the saved file (without extension).
    """

    # Initialize LLM to polish the summary
    llm = OllamaLLM(model="mistral")
    refined_summary = llm.invoke(f"Please polish the structure and formatting of this article:\n{summary}")

    # Convert Markdown summary to HTML
    html_content = markdown2.markdown(refined_summary)

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Save HTML file
    html_path = os.path.join(output_dir, f"{filename}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Writer agent saved polished summary as HTML:\n{html_path}")
