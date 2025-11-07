import os
from openai import OpenAI
import logging
import re
import time
import json


def load_prompt_from_file(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def get_secret(key):
    with open("/var/openfaas/secrets/{}".format(key)) as f:
        return f.read().strip()


def debug_string_content(html_string):
    logging.info(f"String type: {type(html_string)}")
    logging.info(f"String length: {len(html_string)}")

    # Erste 100 Zeichen anzeigen
    sample = html_string[:100] if len(html_string) > 100 else html_string
    logging.info(f"First 100 chars: {repr(sample)}")

    # Nach problematischen Zeichen suchen
    null_count = html_string.count("\x00")
    if null_count > 0:
        logging.warning(f"Found {null_count} null bytes")

    # Memory usage checken
    import sys

    size_mb = sys.getsizeof(html_string) / 1024 / 1024
    logging.info(f"String size in memory: {size_mb:.2f} MB")


def clean_html_string(html_string):
    logging.info("start cleaning")
    if not html_string:
        logging.info("not string")
        return html_string

    # Alle Arten von Zeilenwechseln und Whitespace normalisieren
    html_string = re.sub(r"[\r\n\t]+", " ", html_string)
    logging.info("Zeilenwechseln und Whitespace")

    # Null-Bytes und Control-Characters entfernen
    html_string = html_string.replace("\x00", "")
    html_string = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", html_string)
    logging.info(" Null-Bytes und Control-Charactersg")

    # Nicht-druckbare Unicode-Zeichen entfernen
    html_string = re.sub(r"[\u200B-\u200D\uFEFF]", "", html_string)
    logging.info("Nicht-druckbare Unicode-Zeichen")

    # Mehrfache Leerzeichen zu einem zusammenfassen
    html_string = re.sub(r" +", " ", html_string)
    logging.info("Mehrfache Leerzeichen")

    # Führende und nachfolgende Leerzeichen entfernen
    html_string = html_string.strip()
    logging.info("strip")

    return html_string


def replace_images_with_placeholders(soup):
    logging.info("Replacing images with div placeholders")

    images = {}

    # Alle img-Tags mit data:image src finden
    img_tags = soup.find_all("img", src=lambda x: x and x.startswith("data:image/"))

    logging.info(f"Found {len(img_tags)} base64 images")

    for i, img in enumerate(img_tags):
        # Platzhalter-ID erstellen
        placeholder_id = f"image_placeholder_{i}"

        # Original img-Tag speichern
        images[placeholder_id] = str(img)

        # Neues div-Element erstellen
        placeholder_div = soup.new_tag(
            "div", id=placeholder_id, **{"class": "image-placeholder"}
        )
        placeholder_div.string = f"[Image Placeholder {i}]"

        # img durch div ersetzen
        img.replace_with(placeholder_div)

        logging.info(f"Replaced image {i} with div#{placeholder_id}")

    return soup, images


def restore_images_from_placeholders(html_string, images):
    logging.info("Restoring images from placeholders")

    for placeholder_id, original_img in images.items():
        # div-Platzhalter suchen und ersetzen
        placeholder_pattern = f'<div class="image-placeholder" id="{placeholder_id}">[Image Placeholder \\d+]</div>'
        html_string = re.sub(placeholder_pattern, original_img, html_string)

        logging.info(f"Restored {placeholder_id}")

    return html_string


def restructure_html_with_chatgpt(html_input, prompt_template: str) -> str:
    logging.info("restructure_html_with_chatgpt")
    api_key = get_secret("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)

    # soup_cleaned, image_dict = replace_images_with_placeholders(html_input)
    # logging.info(f"Processing complete. Found {len(image_dict)} images")

    html_string = str(html_input)

    html_string = clean_html_string(html_string)
    logging.info("after cleaning")

    logging.info("Prompt")
    prompt = prompt_template.replace("{html_input}", html_string)

    try:
        logging.info("requests OpenAI (Modell: gpt-4o)...")
        start = time.time()

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )

        elapsed = time.time() - start
        logging.info("OpenAI call took %.2f seconds", elapsed)

        # Vollständige Response als JSON (vorsichtig mit großen Antworten)
        logging.debug(
            "Raw OpenAI response: %s", json.dumps(response.model_dump(), indent=2)
        )

        content = response.choices[0].message.content.strip()

        content = clean_html_string(content)

        if content.startswith("```html"):
            content = content[len("```html") :].strip()
        if content.endswith("```"):
            content = content[:-3].strip()

        # final_output = restore_images_from_placeholders(content, image_dict)

        return content

    except Exception as e:
        logging.exception("ChatGPT API error")
        return None


def add_restructured_styling(html: str) -> str:
    css = """
        * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
        }

        body {
        font-family: "Inter", Arial, sans-serif;
        font-size: 16px;
        line-height: 1.6;
        color: #333;
        background-color: #f9f9f9;
        padding: 20px;
        }

        main {
        max-width: 800px;
        margin: 0 auto;
        padding: 0 20px 20px 20px;
        background-color: #fff;
        border-radius: 8px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }

        h1,
        h2,
        h3 {
        font-weight: 700;
        margin-bottom: 1rem;
        color: #222;
        }

        h1 {
        font-size: 2rem;
        }

        h2 {
        color: #d03d12;
        font-size: 1.75rem;
        }

        h3 {
        font-size: 1.5rem;
        color: #333;
        margin-top: 2rem;
        }

        p {
        margin-bottom: 1rem;
        line-height: 1.8;
        }

        .intro {
        text-align: left;
        padding: 2rem 0 0;
        margin-bottom: 1rem;
        }

        .intro .title {
        font-size: 1.125rem;
        font-weight: bold;
        color: #d03d12;
        margin-bottom: 0.5rem;
        }

        .intro .subtitle {
        font-size: 2.2rem;
        color: #222;
        line-height: 1.3;
        margin-bottom: 1rem;
        }

        .intro .description {
        font-size: 1.1rem;
        color: #666;
        font-style: italic;
        }

        .image {
        margin: 2rem 0;
        }

        .image img {
        max-width: 100%;
        height: auto;
        }

        figcaption {
        font-size: 0.9rem;
        color: #666;
        font-style: italic;
        }

        .ingredients {
        margin: 2rem 0;
        }

        .preparation {
        background-color: #fafafa;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 2rem 0;
        }

        .ingredients h3,
        .preparation h3 {
        margin-top: 0;
        margin-bottom: 1.5rem;
        }

        .ingredients ul {
        list-style: disc;
        padding-left: 1.5rem;
        background-color: #fafafa;
        padding: 1.5rem;
        padding-left: 2rem;
        }

        .ingredients li {
        margin-bottom: 0.5rem;
        padding-left: 0.3rem;
        }

        .preparation ol {
        counter-reset: step-counter;
        list-style: none;
        padding-left: 0;
        }

        .preparation li {
        background-color: #fff;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        position: relative;
        padding-left: 3.5rem;
        counter-increment: step-counter;
        }

        .preparation li::before {
        content: counter(step-counter);
        position: absolute;
        left: 1rem;
        top: 1rem;
        background-color: #f4f3f3;
        color: #333;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        font-size: 0.9rem;
        }

        .preparation strong {
        color: #333;
        }

        .ingredients p {
        margin-top: 1.5rem;
        }

        .content {
        margin: 2rem 0;
        }

        .content p {
        margin-bottom: 1.5rem;
        }

        a {
        color: #007bff;
        text-decoration: none;
        }

        a:hover {
        text-decoration: underline;
        }

        .notes {
        color: #333;
        font-size: smaller;
        padding: 1rem;
        border-radius: 8px;
        font-style: italic;
        }

        .meta {
        text-align: center;
        }

        .source {
        text-align: left;
        }

        .source a {
        font-size: 0.9rem;
        color: #aaa;
        }

        .source a::before {
        content: "Quelle: ";
        }

        @media print {
        body {
            background-color: white !important;
            padding: 0 !important;
        }

        main {
            background-color: white !important;
            box-shadow: none !important;
            border-radius: 0 !important;
            padding: 20px !important;
            margin: 0 !important;
            max-width: none !important;
        }

        .ingredients,
        .preparation,
        .image {
            page-break-inside: avoid;
        }

        h3 {
            page-break-after: avoid;
        }
        }
    """

    style_tag = f"<style>{css}</style>"

    if "</head>" in html:
        html = html.replace("</head>", f"{style_tag}\n</head>")
    elif "<head>" in html:
        html = html.replace("<head>", f"<head>\n{style_tag}")
    elif "<body>" in html:
        html = html.replace("<body>", f"<head>\n{style_tag}\n</head>\n<body>")
    else:
        html = f"<style>{css}</style>\n{html}"

    return html
