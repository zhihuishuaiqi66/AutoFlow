from __future__ import annotations
import httpx

async def web_search(query: str, num_results: int = 5) -> list[dict]:
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                "https://api.search.brave.com/res/v1/web/search",
                params={"q": query, "count": num_results},
                headers={"Accept": "application/json"}
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("web", {}).get("results", [])
        except Exception:
            pass

    return [{"title": query, "url": "", "description": "Search result placeholder"}]

async def http_get(url: str, headers: dict = None) -> dict:
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        response = await client.get(url, headers=headers or {})
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "content": response.text[:10000],
        }
