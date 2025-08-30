# agents/summarizer.py

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate
from langchain.chains.summarize import load_summarize_chain
import requests
import logging
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import threading

def _run_with_timeout(fn, timeout_s: float, *args, **kwargs):
    """
    Run fn(*args, **kwargs) in a thread. If it doesn't finish within timeout_s,
    return (None, TimeoutError). Otherwise return (result, None).
    """
    res = {}
    err = {}

    def _target():
        try:
            res["v"] = fn(*args, **kwargs)
        except Exception as e:
            err["e"] = e

    th = threading.Thread(target=_target, daemon=True)
    th.start()
    th.join(timeout_s)
    if th.is_alive():
        return None, TimeoutError(f"LLM step exceeded {timeout_s}s")
    if "e" in err:
        raise err["e"]
    return res.get("v"), None

logger = logging.getLogger(__name__)

def looks_like_pdf(url: str) -> bool:
    path = urlparse(url).path.lower()
    return path.endswith(".pdf") or ".pdf" in path

def content_is_html(resp: requests.Response) -> bool:
    ctype = (resp.headers.get("Content-Type") or "").lower()
    return "text/html" in ctype or "application/xhtml+xml" in ctype

def load_web_page_content(url: str, timeout: int = 8, debug: bool = False, max_chars_per_page: int = 4000) -> str:
    
    if looks_like_pdf(url):
        if debug: print(f"[SKIP] PDF detected: {url}")
        return ""
    
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        resp = requests.get(url, timeout=timeout, headers=headers)
        resp.raise_for_status()
        # Better decoding for some sites
        if resp.encoding is None:
            resp.encoding = resp.apparent_encoding

        if not content_is_html(resp):
            if debug:
                ctype = resp.headers.get("Content-Type", "unknown")
                print(f"[SKIP] Non-HTML content ({ctype}) from {url}")
            return ""
        
        soup = BeautifulSoup(resp.text, "html.parser")
         # Remove unwanted elements
        for tag in soup(["script", "style", "noscript", "header", "footer", "meta", "link"]):
            tag.decompose()

        # Extract text, stripping whitespace
        text = soup.get_text(separator="\n")
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())
    except requests.RequestException as e:
        if debug:
            logger.exception("Request failed for %s", url)
        return ""

def fetch_content(research_link, debug=False):
    url = research_link.get("link")
    try:
        if debug:
            print(f"[INFO] Fetching content from: {url}")
        content = load_web_page_content(url, debug=debug)
        if content and content.strip():
            cleaned = " ".join(content.split())
            if debug:
                print(f"[OK] Content length: {len(cleaned)} chars")
            return url, cleaned
        else:
            if debug:
                print(f"[WARN] No content retrieved from {url}")
            return url, None
    except Exception as e:
        if debug:
            print(f"[ERROR] Failed to fetch {url}: {e}")
        return url, None

def run_summarizer_agent(
    research_links,
    model="mistral",
    debug=False,
    # ✨ MODIFIED defaults tuned for speed:
    chunk_size=2048,
    chunk_overlap=80,
    max_workers=5,
    # ✨ New budgets & caps:
    link_budget=8,
    per_url_timeout=8,            # forwarded to fetch (kept if you wire it)
    max_chars_per_page=3000,
    global_char_budget=30000,
    llm_timeout_s=120             # hard cap for chain.invoke
):
    """
    Summarizes content from a list of research link dicts ({'link': ...}).

    Speed-ups:
      - Cap links, per-page chars, and total global chars.
      - Use larger chunks to reduce # of LLM calls.
      - Use 'stuff' chain when small; 'map_reduce' otherwise.
      - Enforce a hard timeout on the LLM combine step.
    """
    if not research_links:
        return {"summary": "No links provided.", "failed_links": []}

    # ✨ Keep at most N links (defensive in case upstream didn't prune)
    filtered = []
    seen = set()
    for lk in research_links:
        url = (lk.get("link") or "").strip()
        if not url or looks_like_pdf(url):
            if debug and url:
                print(f"[SKIP] PDF/invalid: {url}")
            continue
        if url in seen:
            continue
        seen.add(url)
        filtered.append(lk)
        if len(filtered) >= link_budget:
            break

    if debug:
        print(f"[INFO] Using {len(filtered)} link(s) (budget={link_budget})")

    # ---- Fetch concurrently (reuse your existing fetch_content) ----
    combined_texts = []
    failed_links = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_content, link, debug): link for link in filtered}
        for future in as_completed(futures):
            url, content = future.result()
            if content:
                # ✨ Enforce per-page cap
                trimmed = content[:max_chars_per_page]
                combined_texts.append(trimmed)
                # ✨ Stop early if global budget reached
                total_chars = sum(len(t) for t in combined_texts)
                if total_chars >= global_char_budget:
                    if debug:
                        print(f"[INFO] Global char budget reached ({global_char_budget}).")
                    break
            else:
                failed_links.append(url)

    if not combined_texts:
        return {"summary": "No content retrieved from URLs.", "failed_links": failed_links}

    total_chars = sum(len(t) for t in combined_texts)
    if debug:
        print(f"[INFO] Collected {len(combined_texts)} pages, {total_chars} chars (cap {global_char_budget}).")

    # ---- Prepare docs with fewer, larger chunks ----
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    docs = text_splitter.create_documents(combined_texts)
    if debug:
        print(f"[INFO] Chunking → {len(docs)} chunks @ {chunk_size}/{chunk_overlap}")

    # ---- Initialize LLM (try lower temperature if supported) ----
    try:
        llm = OllamaLLM(model=model, temperature=0.2)  # ✨ MODIFIED (falls back if unsupported)
    except TypeError:
        llm = OllamaLLM(model=model)

    # ---- Prompts ----
    prompt_template = """You are an expert summarizer.
        Write a clear, concise, and informative synthesis of the following text.
        Focus on key ideas, avoid repetition, and provide a cohesive narrative.

        Text:
        {text}

        Summary:"""
    prompt = PromptTemplate.from_template(prompt_template)

    # ---- Choose chain type based on size: 'stuff' is faster for small inputs ----
    if len(docs) <= 6 and total_chars <= 15000:
        chain_type = "stuff"
    else:
        chain_type = "map_reduce"

    if debug:
        print(f"[INFO] Using chain='{chain_type}', model='{model}'")

    chain = load_summarize_chain(
        llm,
        chain_type=chain_type,
        map_prompt=prompt if chain_type == "map_reduce" else None,
        combine_prompt=prompt
    )

    # ---- Hard-timeout the LLM combine step ----
    if debug:
        print(f"[INFO] Starting LLM; timeout={llm_timeout_s}s ...")
    summary, to_err = _run_with_timeout(chain.invoke, llm_timeout_s, docs)
    if to_err is not None:
        if debug:
            print(f"[WARN] LLM timed out after {llm_timeout_s}s. Returning fallback.")
        # quick fallback: take a few leading snippets
        sample = []
        for t in combined_texts[:3]:
            lines = t.split(". ")
            sample.append("• " + ". ".join(lines[:3]).strip())
        return {
            "summary": "Summary unavailable within time budget. Key snippets:\n" + "\n".join(sample),
            "failed_links": failed_links,
            "sources": [link.get("link") for link in filtered]
        }

    if debug:
        out_txt = summary.get('output_text', '')
        print(f"[INFO] Generated summary ({len(out_txt)} chars)")

    return {
        "summary": summary['output_text'].strip(),
        "failed_links": failed_links,
        "sources": [link.get("link") for link in filtered]
    }

def main():
    urls = [
        {"link": "https://en.wikipedia.org/wiki/Artificial_intelligence"},
        {"link": "https://en.wikipedia.org/wiki/Natural_language_processing"},
        {"link": "https://en.wikipedia.org/wiki/Machine_learning"},
        {"link": "https://en.wikipedia.org/wiki/Deep_learning"},
        {"link": "https://en.wikipedia.org/wiki/Neural_network"},
        {"link": "https://en.wikipedia.org/wiki/Reinforcement_learning"},
        {"link": "https://en.wikipedia.org/wiki/Computer_vision"},
        {"link": "https://en.wikipedia.org/wiki/Big_data"},
        {"link": "https://en.wikipedia.org/wiki/Data_science"},
        {"link": "https://en.wikipedia.org/wiki/Knowledge_representation_and_reasoning"},
    ]

    result = run_summarizer_agent(
        urls
    )

    print("\n--- SUMMARY OUTPUT ---")
    print(result["summary"][:1000])   # print only the first 1000 chars
    print("\nSources used:", result["sources"])
    print("Failed links:", result["failed_links"])

    assert "summary" in result
    assert isinstance(result["summary"], str)
    assert result["summary"].strip() != ""

if __name__ == "__main__":
    main()