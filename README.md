# Broken Image Detector

Automatically scan a web page for broken images using Playwright and Python.

## Quick Start

```sh
python setup.py
python run_checker.py --url https://example.com --output reports
```

## Outputs
- JSON report in `reports/`
- Console summary

## Prompt Workflows
See `docs/prompt-flows.md` for all prompts used to generate this project.

## Validation
- Run `pytest -q` to validate.

## Limitations
- Only scans a single page.
- No deep retry/backoff for network issues.
- No visual pixel comparison.
