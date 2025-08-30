# test_researcher.py

from agents.researcher import search_google

query = "How does data binding work in Grails?"
results = search_google(query)

for idx, r in enumerate(results, 1):
    print(f"{idx}. {r['title']}\n{r['link']}\n{r['snippet']}\n")
