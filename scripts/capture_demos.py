import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sources=json.loads((root/"assets/demos.json").read_text())
out=root/"media/demo-previews"
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for name,url in sources.items():
        page=browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
        try:
            response=page.goto(url,wait_until="domcontentloaded",timeout=45000)
            page.wait_for_timeout(3500)
            # Hide the public site cookie notice for clean marketing screenshots.
            try:
                page.get_by_role("button",name="OK",exact=True).click(timeout=1200)
                page.wait_for_timeout(300)
            except Exception:
                pass
            if not response or response.status>=400 or not page.url.startswith("https://onebound.ch/"):
                raise RuntimeError("Unexpected response or redirect")
            print(name, response.status, page.title(), page.url)
            # Screenshots are temporary until reviewed for public demo content.
            page.screenshot(path=str(out/(name+".png")))
        finally:
            page.close()
    browser.close()
