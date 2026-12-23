import asyncio
import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timezone

# -------------------------------------------------------------------
# 1. DATA CONTRACT (Pydantic Schema)
# -------------------------------------------------------------------
class DiscoveredProfile(BaseModel):
    platform: str
    profile_url: str
    status: str
    title_text: Optional[str] = None
    http_status_code: int

class OSINTReport(BaseModel):
    target_username: str
    scan_timestamp: datetime
    found_profiles: List[DiscoveredProfile]
    total_sites_checked: int

# -------------------------------------------------------------------
# 2. PLATFORM DIRECTORY (Expandable list of 100+ site templates)
# -------------------------------------------------------------------
TARGET_PLATFORMS = {
    "GitHub": "https://github.com/{username}",
    "Reddit": "https://www.reddit.com/user/{username}/about.json",
    "Dev.to": "https://dev.to/{username}",
    "DockerHub": "https://hub.docker.com/v2/users/{username}/",
    "Medium": "https://medium.com/@{username}",
    "Pypi": "https://pypi.org/user/{username}/"
}

# -------------------------------------------------------------------
# 3. ASYNCHRONOUS ENGINE
# -------------------------------------------------------------------
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

async def check_platform(client: httpx.AsyncClient, platform: str, url_template: str, username: str) -> Optional[DiscoveredProfile]:
    target_url = url_template.format(username=username)
    try:
        response = await client.get(target_url, headers=headers, timeout=5.0, follow_redirects=True)
        
        # 200 OK typically indicates the profile exists
        if response.status_code == 200:
            extracted_title = None
            
            # If the response is HTML, parse the page title for extra metadata
            if "text/html" in response.headers.get("content-type", ""):
                soup = BeautifulSoup(response.text, "html.parser")
                if soup.title and soup.title.string:
                    extracted_title = soup.title.string.strip()

            return DiscoveredProfile(
                platform=platform,
                profile_url=target_url,
                status="FOUND",
                title_text=extracted_title,
                http_status_code=response.status_code
            )
        elif response.status_code == 404:
            return None
    except httpx.RequestError:
        return None
    return None

async def run_osint_scan(username: str) -> OSINTReport:
    print(f"[*] Starting OSINT Footprint Scan for handle: '{username}'...")
    found_results = []
    
    # Run requests concurrently using HTTP/2 async client
    async with httpx.AsyncClient(http2=True) as client:
        tasks = [
            check_platform(client, platform, template, username)
            for platform, template in TARGET_PLATFORMS.items()
        ]
        results = await asyncio.gather(*tasks)

        for res in results:
            if res is not None:
                found_results.append(res)

    return OSINTReport(
        target_username=username,
        scan_timestamp=datetime.now(timezone.utc),
        found_profiles=found_results,
        total_sites_checked=len(TARGET_PLATFORMS)
    )

# -------------------------------------------------------------------
# 4. EXECUTION
# -------------------------------------------------------------------
if __name__ == "__main__":
    target = input("Enter username to trace: ").strip()
    report = asyncio.run(run_osint_scan(target))

    print("\n" + "="*60)
    print(f"OSINT DISCOVERY REPORT: {report.target_username}")
    print(f"Checked: {report.total_sites_checked} platforms | Found: {len(report.found_profiles)}")
    print("="*60)

    for profile in report.found_profiles:
        print(f"\n[+] Platform : {profile.platform}")
        print(f"    URL      : {profile.profile_url}")
        if profile.title_text:
            print(f"    Title    : {profile.title_text[:60]}...")
    print("\n" + "="*60)
