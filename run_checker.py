import json
import sys
import argparse
from datetime import datetime
from playwright.sync_api import sync_playwright
from src.image_checker import collect_images_dom, ensure_lazy_loaded, check_image_network
import os

def verify_setup():
    if not os.path.exists(".setup_done"):
        print("ERROR: Setup not completed. Please run: python setup.py")
        sys.exit(2)

def run(url: str, output_dir: str = "reports"):
    verify_setup()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()
        page.goto(url, wait_until="networkidle")
        ensure_lazy_loaded(page)
        images = collect_images_dom(page)
        results = []
        broken_count = 0
        for img in images:
            src = img.get("src")
            net = check_image_network(page, src)
            reason = None
            if not img.get("complete", False) or img.get("naturalWidth", 0) == 0:
                reason = "dom_broken"
            if net.get("http_status") and not (200 <= net["http_status"] < 300):
                reason = (reason + ";") if reason else ""
                reason = (reason or "") + f"net_status_{net['http_status']}"
            if net.get("error"):
                reason = (reason + ";") if reason else ""
                reason = (reason or "") + f"network_error:{net['error']}"
            status = False if reason else True
            record = {**img, **net, "reason": reason, "status": status}
            results.append(record)
            if reason:
                broken_count += 1
        report = {
            "page_url": url,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "total_images": len(images),
            "broken_images": broken_count,
            "images": results
        }
        # write report file
        os.makedirs(output_dir, exist_ok=True)
        fname = f"{output_dir}/broken-images-{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.json"
        with open(fname, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
        print(f"Report written: {fname}")
        browser.close()
    return broken_count

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True, help="Page URL to scan")
    parser.add_argument("--output", default="reports", help="Output directory")
    args = parser.parse_args()
    code = run(args.url, args.output)
    sys.exit(1 if code > 0 else 0)