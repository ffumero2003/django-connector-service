import time                                      # pause between retries
import requests                                  # call GitHub upstream
from rest_framework.views import APIView         # base class for the view
from rest_framework.response import Response      # = jsonify
from rest_framework import status                # named status codes (404, 503...)
from django.core.cache import cache              # ← THIS is the missing one (Redis)

class GitHubUserView(APIView):
    # A `get` method = "what to do on a GET request to this endpoint."
    # `username` arrives from the URL (see proxy/urls.py next).
    def get(self, request, username):
        cache_key = f"github_user:{username}"

        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)  
            
            # Reaching this line means the cache was empty = a MISS.
        print(f"CACHE MISS → calling GitHub for {username}")           

        upstream_url = f"https://api.github.com/users/{username}"

        # Try up to 3 times, waiting LONGER each time (backoff).
        for attempt in range(3):
            try:
                github_response = requests.get(upstream_url, timeout=5)
            except requests.RequestException:
                # GitHub didn't answer at all (timeout/network). Wait + retry.
                if attempt < 2:
                    time.sleep(2 ** attempt)   # waits 1s, then 2s
                    continue
                # Out of tries → tell the caller upstream is down.
                return Response(
                    {"error": "GitHub is unavailable, try again later."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            # GitHub answered. Was the username real?
            if github_response.status_code == 404:
                return Response(
                    {"error": f"User '{username}' not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Any other non-200 = something else went wrong upstream.
            if github_response.status_code != 200:
                return Response(
                    {"error": "Upstream error from GitHub."},
                    status=status.HTTP_502_BAD_GATEWAY,
                )

            # Success — build the contract, cache it, return it.
            data = github_response.json()
            clean = {
                "username": data.get("login"),
                "name": data.get("name"),
                "public_repos": data.get("public_repos"),
                "followers": data.get("followers"),
                "profile_url": data.get("html_url"),
            }
            cache.set(cache_key, clean, timeout=60)
            return Response(clean)

