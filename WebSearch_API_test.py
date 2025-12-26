# testing the websearch tool functionality
from duckduckgo_search import DDGS

def duckduckgo_search(query: str, max_results: int = 3):
    """
    Performs a DuckDuckGo search and returns top results (title, snippet, url).
    Requires `pip install duckduckgo-search`.
    """
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title"),
                    "snippet": r.get("body"),
                    "url": r.get("href"),
                })
    except Exception as e:
        print(f"❌ Search failed: {e}")
        return []

    return results

if __name__ == "__main__":
    query = input("🔍 Enter your search query: ")
    results = duckduckgo_search(query, max_results=3)

    if not results:
        print("⚠️ No results found or search not working")
    else:
        print("\n✅ Top Search Results:\n")
        for i, r in enumerate(results, start=1):
            print(f"{i}. {r['title']}")
            print(f"   {r['snippet']}")
            print(f"   🔗 {r['url']}\n")
