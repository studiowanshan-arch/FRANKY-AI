import urllib.request
import urllib.parse
import json
import re
from html import unescape

def search_web(question):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "format": "json",
        "srlimit": 5,
        "srsearch": question
    })

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "FRANKY-AI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=25) as response:
        data = json.loads(response.read().decode("utf-8"))

    results = data.get("query", {}).get("search", [])

    return [
        {
            "title": item["title"],
            "snippet": re.sub(
                r"<[^>]+>", "", unescape(item.get("snippet", ""))
            ),
            "url": "https://en.wikipedia.org/wiki/" +
                   urllib.parse.quote(item["title"].replace(" ", "_"))
        }
        for item in results
    ]

if __name__ == "__main__":
    question = input("FRANKY AI - Kaei phi kwah ban tip? ")

    try:
        results = search_web(question)

        if not results:
            print("Ym shym la shem jingtip.")
        else:
            for i, item in enumerate(results, 1):
                print(f"\n{i}. {item['title']}")
                print(item["snippet"])
                print("Source:", item["url"])

    except Exception as error:
        print("Search error:", error)
