# **Broken Image Detector: Prompt Flows, Blockers, and Copilot Outcomes**

## **Project Summary**

This project automates the detection of broken images on web pages using Playwright and Python. The workflow was generated and iterated using Copilot and ChatGPT, starting from a detailed PRD and prompt-driven development.

---

## **Prompt Flows**

### **1) Scaffold project (repo + basic files)**

```markdown
# Broken Image Detector — PRD

## 1. Overview

**Name:** Broken Image Detector
**Goal:** Automatically scan a given web page, find all `<img>` elements, and verify images are not broken. Produce a machine-readable report (JSON) and a human-friendly summary (console/HTML). Entire project should be scaffolded and implemented primarily via prompt workflows (Copilot / ChatGPT) so it’s demonstrably “AI-generated”.

## 2. Objectives

* Detect broken images quickly and reliably.
* Provide evidence (page URL, image `src`, alt text, naturalWidth/naturalHeight, HTTP status, failure reason).
* Integrate as a runnable Playwright Python script/test that can be run locally or in CI.
* Document prompt usage in README and produce a short PDF summary of prompts → outcomes.

## 3. Scope (MVP)

* Input: single URL (CLI arg or test fixture).
* Action: load page, scroll to load lazy images, collect all `<img>` tags, test each for:

  * DOM health check: `complete` and `naturalWidth > 0`.
  * Network check: HTTP status for image resource (200–299).
* Output:

  * JSON report `reports/broken-images-<timestamp>.json`.
  * Console summary (counts: total, broken, warnings).
* Bonus (if time): small HTML report and GitHub Actions CI that runs the script for a configured URL.

## 4. Success metrics / Acceptance criteria

* Running `pytest` or `python run_checker.py --url https://example.com` produces JSON report and exit code 0 if zero broken images, non-zero exit code if any broken image found.
* JSON report contains: `page_url`, `timestamp`, and a list of `{src, alt, naturalWidth, naturalHeight, complete, http_status, reason}`.
* CI workflow runs on PR and publishes the JSON report as artifact.
* README documents the prompt workflow used to produce the code.

## 5. Non-goals

* Full site crawl (just single page).
* Deep retry/backoff for transient network issues (only simple retry logic).
* Visual pixel-comparison of images.

## 6. Constraints & assumptions

* Images loaded via data URLs or blobs will be evaluated using DOM checks only.
* Cross-origin fetches are permitted by Playwright `request` context (the script will use Playwright’s request API, not browser fetch).
* Target pages are publicly accessible (no auth required). If auth is needed, bit of extra work to add cookie/session support.

# Functional requirements

1. **CLI / entrypoint**

   * `run_checker.py --url <URL> [--output reports/] [--timeout 30]`
2. **Playwright loader**

   * Launch browser (headless default), navigate to URL, wait for network idle, set viewport.
   * Scroll page slowly (or `page.evaluate` to scroll to bottom) to trigger lazy loading.
3. **Image collector**

   * Collect every `<img>` element and extract: `src`, `alt`, `complete`, `naturalWidth`, `naturalHeight`.
4. **Network verifier**

   * For each `src` that is not data: URL, use `page.request.get(src)` and record HTTP status. If request fails record error.
5. **Heuristic for broken**

   * Broken if `complete == False` OR `naturalWidth == 0` OR network status not in 200–299.
6. **Report generation**

   * JSON with page metadata and per-image records. Optionally simple HTML summary.
7. **Exit codes**

   * 0 if no broken images; 1 if any broken images; 2 for script failures.
8. **CI integration**

   * GitHub Actions job to run the script on push/PR and upload the report artifact.

# Architecture & file layout (recommended)

```
broken-image-detector
├── README.md
├── requirements.txt
├── run_checker.py
├── setup.py
├── src
│   ├── image_checker.py
│   └── __pycache__
│       └── image_checker.cpython-311.pyc
├── summary.md
└── tests
    ├── __pycache__
    │   └── test_checker.cpython-311-pytest-8.4.1.pyc
    └── test_checker.py
```

# Reporting format (JSON example)

```json
{
  "page_url": "https://example.com",
  "timestamp": "2025-08-11T12:34:56Z",
  "total_images": 3,
  "broken_images": 1,
  "images": [
    {
      "src": "https://example.com/images/logo.png",
      "alt": "Company logo",
      "complete": true,
      "naturalWidth": 200,
      "naturalHeight": 60,
      "http_status": 200,
      "error": null,
      "reason": null
    },
    {
      "src": "https://example.com/images/missing.png",
      "alt": "Missing",
      "complete": true,
      "naturalWidth": 0,
      "naturalHeight": 0,
      "http_status": 404,
      "error": null,
      "reason": "dom_broken;net_status_404"
    }
  ]
}
``
```

**Prompt:**

```markdown
You are an expert Python QA automation engineer. Generate a minimal Playwright Python project scaffold for a "Broken Image Detector". Include:
- requirements.txt with playwright and pytest
- src/image_checker.py stub with function signatures for collect_images_dom, ensure_lazy_loaded, check_image_network
- run_checker.py CLI wrapper stub
- tests/test_checker.py minimal pytest invoking the CLI
- .github/workflows/ci.yml to run the checker on push/PR
Return only file paths with contents, no extra commentary.

```

Notes: ask Copilot to include type hints and docstrings.

---

### **2) Implement DOM collector & lazy load helper**

**Prompt:**

```
Implement the function collect_images_dom(page: Page) -> List[Dict] and ensure_lazy_loaded(page: Page) in src/image_checker.py.
Requirements:
- collect_images_dom evaluates a JS snippet to return src/currentSrc, alt, complete, naturalWidth, naturalHeight for each <img>.
- ensure_lazy_loaded should scroll the page slowly to bottom to trigger lazy loading, with a short pause between scroll steps.
- Add proper comments and type hints.
Output only the updated src/image_checker.py file.

```

---

### **3) Implement network verifier and heuristics**

**Prompt:**

```
Add a check_image_network(page: Page, src: str, timeout: int = 10000) function that uses page.request.get(src) to obtain HTTP status. It should:
- Skip data: URLs (return http_status=200)
- Return {"http_status": int or None, "error": str or None}
- Perform one retry on transient exceptions
Also add a small helper `is_broken(dom_record, network_record)` which returns (bool, reason).
Update src/image_checker.py and include unit tests/comments.

```

---

### **4) Create run_checker.py (CLI + reporting)**

**Prompt:**

```
Create run_checker.py which:
- Accepts --url and --output args
- Launches Playwright browser, navigates to URL, calls ensure_lazy_loaded and collect_images_dom
- For each image, calls check_image_network and compiles results
- Writes a JSON report to the output folder, with filename broken-images-<timestamp>.json
- Exits with code 0 if no broken images, 1 otherwise
Include helpful console prints and type hints. Output only the file content.

```

---

### **5) Add pytest that runs the CLI**

**Prompt:**

```
Write a pytest test in tests/test_checker.py that runs the CLI on https://example.com with a temp output directory, asserts return code is 0 and that the produced JSON has broken_images == 0.
Keep the test robust and self-contained.

```

---

### **6) CI workflow**

**Prompt:**

```
Provide a GitHub Actions workflow (.github/workflows/ci.yml) to:
- Install Python and dependencies
- Install Playwright browsers
- Run `python run_checker.py --url https://example.com --output reports`
- Upload reports/ as artifact
Return only the YAML content.

```

---

### **7) README and prompt documentation**

**Prompt:**

```
Write README.md for this project including:
- Quick start (venv, pip install -r requirements.txt, playwright install, run sample)
- Example command to run the checker
- Expected outputs and where to find reports
- A 'Prompt Workflows' section listing the exact ChatGPT/Copilot prompts used to generate each file (paste the prompts used, redacting secrets)
- Notes about validation and known limitations
Output only README.md content.

```

---

### **8) Ask Copilot to add logging, retries, and types**

**Prompt (refinement):**

```
Refactor the existing code to add:
- structured logging (using the logging module)
- at least one retry for network calls
- type hints and clearer error messages
Show only modified files.

```

---

### **9) Optional polish: HTML summary**

**Prompt:**

```
Generate a small reporter.py that reads the JSON report and writes a simple HTML summary listing broken images with links and reasons.

```

---

## **QA / Debugging Prompts**

- If images show up as `naturalWidth == 0` but visually look fine (lazy load), prompt:
    
    ```
    Suggest robust ways to trigger lazy-loaded images on a page when using Playwright so naturalWidth reflects true values.
    
    ```
    
- If some image `src` is relative, prompt:
    
    ```
    Add logic to normalize relative image URLs to absolute using page.url as base.
    
    ```
    

---

## **Blockers & Copilot Outcomes**

- Initial stub functions returned None, causing TypeErrors. Fixed by implementing correct return values.
- Playwright browser binaries missing: resolved by running `playwright install`.
- Added setup.py to automate environment setup and added setup verification in run_checker.py.
- Added `status` key to each image in the report for easy broken/healthy flag.
- README.md updated to reflect latest setup and usage.

---

## **Outcome**

All major features were implemented via prompt-driven development. Copilot and ChatGPT were used to scaffold, implement, debug, and polish the project, resulting in a robust broken image detector with automated setup, reporting, and CI.