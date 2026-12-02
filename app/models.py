from pydantic import BaseModel, Field, field_validator

MAX_CHARS = 2000
SNIPPET_SUFFIX = "..."

class SearchRequest(BaseModel):
    # Each line is one field the caller can send:
    #     name: type = default
    #     name: type = Field(default=..., <limits>)
    query: str = Field(min_length=1, max_length=500)
    numResults: int = Field(default = 5, ge=1, le=20)
    domains: list[str] = []

    @field_validator("query")
    @classmethod
    def check_query(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Query cannot be empty.")

        return cleaned

class SearchResult(BaseModel):
    # Cleaned result of search result with the same four fields from the input
    title: str
    url: str
    publishedDate: str | None = None
    snippet: str

    @field_validator("title")
    @classmethod
    def clean_title(cls, title:str) -> str:
        return " ".join(title.split())

    @field_validator("snippet")
    @classmethod
    def clean_snippet(cls, snippet: str) -> str:
        cleaned = " ".join(snippet.split())
        limit = MAX_CHARS-len(SNIPPET_SUFFIX)
        if len(cleaned) <= MAX_CHARS:
            return cleaned

        cutoff = cleaned.rfind(" ", 0, limit)
        if cutoff == -1:
            return cleaned[:limit] + SNIPPET_SUFFIX

        return cleaned[:cutoff] + SNIPPET_SUFFIX

class SearchResponse(BaseModel):
    requestId: str
    results: list[SearchResult]