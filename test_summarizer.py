# test_summarizer.py

from agents.summarizer import summarize_subquestion

query = "How does data binding work in Grails?"
urls = [
    "https://grails.org/doc/latest/guide/theWebLayer.html",
    "https://docs.grails.org/latest/guide/single.html#dataBinding"
]

summary = summarize_subquestion(query, urls)
print("\n🔎 Summary:\n", summary)
