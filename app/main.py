from fastapi import FastAPI
from app.models import SearchRequest, SearchResult, SearchResponse
from app import exa_client

app = FastAPI()

@app.get("/health")
def health():
    # confirm that the service is up and running
    return {"status": "Running"}

@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest) -> SearchResponse:
    raw = exa_client.search(req.query, req.numResults, req.domains)
    seen_urls = set()

    search_results = []
    for item in raw["results"]:
        if item["url"] in seen_urls:
            continue
        seen_urls.add(item["url"])

        highlights = item.get("highlights", [])
        joined = " ".join(str(x) for x in highlights if x is not None and x!="")

        search_result = SearchResult(
            title=item["title"],
            url= item["url"],
            publishedDate = item.get("publishedDate"),
            snippet=joined
        )
        search_results.append(search_result)

    return SearchResponse(
        requestId=raw["requestId"],
        results = search_results
    )

