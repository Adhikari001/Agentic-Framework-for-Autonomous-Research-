from agents.writer import run_writer_agent_html_only
from agents.summarizer import summarize_subquestion


query = "How does data binding work in Grails?"
urls = [
    "https://grails.org/doc/latest/guide/theWebLayer.html",
    "https://docs.grails.org/latest/guide/single.html#dataBinding"
]

final_summary = summarize_subquestion(query, urls)
run_writer_agent_html_only(final_summary)