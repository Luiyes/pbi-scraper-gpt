from playwright.sync_api import sync_playwright
import time, os
from utils import extract_numbers_from_text

def _find_page_tabs(page):
    """Intenta encontrar pestañas del reporte."""
    selectors = [
        '[data-automation-id="pageTab"]',
        '[role="tab"]',
        'div.pbi-pageTab'
    ]
    for sel in selectors:
        elems = page.query_selector_all(sel)
        if elems:
            return elems
    return []

def scrape_dashboard(url: str, output_dir: str = "outputs", wait_time: int = 4):
    os.makedirs(output_dir, exist_ok=True)
    results = {"url": url, "pages": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(wait_time)

        tabs = _find_page_tabs(page)

        if not tabs:
            text = page.inner_text("body")
            results["pages"].append({
                "title": "Main",
                "text": text[:3000],
                "numbers": extract_numbers_from_text(text)
            })
        else:
            for i in range(len(tabs)):
                tabs_now = _find_page_tabs(page)
                tab = tabs_now[i]
                title = tab.get_attribute("title") or f"Page {i+1}"
                tab.click(force=True)
                time.sleep(wait_time)

                text = page.inner_text("body")
                screenshot_path = os.path.join(output_dir, f"{title}.png")
                page.screenshot(path=screenshot_path, full_page=True)

                results["pages"].append({
                    "title": title,
                    "text": text[:3000],
                    "numbers": extract_numbers_from_text(text),
                    "screenshot": screenshot_path
                })

        browser.close()
    return results
