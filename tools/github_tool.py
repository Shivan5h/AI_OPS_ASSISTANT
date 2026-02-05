import os
import requests
import time
from typing import Optional, List, Dict
from dotenv import load_dotenv

load_dotenv()


class GitHubTool:

    def __init__(self, token: Optional[str] = None):
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.timeout = 10
        self.max_retries = 3

    def _make_request(
        self, method: str, url: str, **kwargs
    ) -> Optional[Dict]:
        for attempt in range(self.max_retries):
            try:
                kwargs.setdefault("timeout", self.timeout)
                response = self.session.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    print(f"GitHub API error after {self.max_retries} attempts: {e}")
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff

    def search_repositories(
        self, query: str, sort: str = "stars", max_results: int = 5
    ) -> List[Dict]:
        url = f"{self.base_url}/search/repositories"
        params = {
            "q": query,
            "sort": sort,
            "order": "desc",
            "per_page": max_results,
        }

        data = self._make_request("GET", url, params=params)
        if not data or "items" not in data:
            return []

        results = []
        for repo in data["items"]:
            results.append(
                {
                    "name": repo.get("name"),
                    "full_name": repo.get("full_name"),
                    "description": repo.get("description"),
                    "url": repo.get("html_url"),
                    "stars": repo.get("stargazers_count"),
                    "forks": repo.get("forks_count"),
                    "language": repo.get("language"),
                    "updated_at": repo.get("updated_at"),
                }
            )

        return results

    def get_trending_repositories(
        self, language: str = "", max_results: int = 5
    ) -> List[Dict]:
        # Search for recently updated popular repos
        query = "sort:stars" if not language else f"language:{language} sort:stars"
        query += " pushed:>2024-01-01"  # Recently active

        return self.search_repositories(query, sort="stars", max_results=max_results)

    def get_repository_details(self, owner: str, repo: str) -> Optional[Dict]:
        url = f"{self.base_url}/repos/{owner}/{repo}"

        data = self._make_request("GET", url)
        if not data:
            return None

        return {
            "name": data.get("name"),
            "full_name": data.get("full_name"),
            "description": data.get("description"),
            "url": data.get("html_url"),
            "stars": data.get("stargazers_count"),
            "forks": data.get("forks_count"),
            "watchers": data.get("watchers_count"),
            "language": data.get("language"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "license": data.get("license", {}).get("name") if data.get("license") else None,
            "topics": data.get("topics"),
        }

    def search_users(self, query: str, max_results: int = 5) -> List[Dict]:
        url = f"{self.base_url}/search/users"
        params = {"q": query, "per_page": max_results}

        data = self._make_request("GET", url, params=params)
        if not data or "items" not in data:
            return []

        results = []
        for user in data["items"]:
            results.append(
                {
                    "login": user.get("login"),
                    "profile_url": user.get("html_url"),
                    "avatar_url": user.get("avatar_url"),
                    "type": user.get("type"),
                }
            )

        return results
