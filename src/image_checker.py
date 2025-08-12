from typing import List, Dict, Any
from playwright.sync_api import Page

def collect_images_dom(page: Page) -> List[Dict[str, Any]]:
    """
    Return list of dicts: {src, alt, complete, naturalWidth, naturalHeight}
    """
    images = page.query_selector_all("img")
    result = []
    for img in images:
        props = page.evaluate(
            "(img) => ({src: img.src, alt: img.alt, complete: img.complete, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight})",
            img
        )
        result.append(props)
    return result

def ensure_lazy_loaded(page: Page, scroll_pause: float = 0.2):
    """
    Scroll to bottom slowly to trigger lazy-load images.
    """
    pass

def check_image_network(page, src: str, timeout: int = 10000) -> dict:
    """
    Use Playwright's request API to fetch the image and return status.
    Returns {http_status: int or None, error: str or None}
    """
    try:
        response = page.request.get(src, timeout=timeout)
        return {"http_status": response.status, "error": None}
    except Exception as e:
        return {"http_status": None, "error": str(e)}
