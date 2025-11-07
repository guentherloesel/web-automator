# Web Automator Function

A serverless Python function for OpenFaaS that loads a given web page using Selenium, handles cookie consent, simplifies the HTML structure, optionally enhances it via OpenAI, and returns the result either as HTML or a PDF.

## Features

- Headless Chromium browser via Selenium
- Optional AI-based HTML restructuring (using OpenAI API)
- Generates simplified, styled HTML or A4-sized PDF
- Handles cookie consent modals

## Usage

**Invoke via OpenFaaS with query parameters:**

```
URL=<target-url>
AI_OPTIMIZED=true|false
out=html|pdf
```

Example:

```bash
curl "http://gateway:8080/function/web-automator?URL=https://example.com&AI_OPTIMIZED=true&OUT=pdf
```
