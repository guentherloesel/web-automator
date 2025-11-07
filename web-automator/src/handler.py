import sys
import os
import logging
from bs4 import BeautifulSoup
import base64
import time
import re

from webdriver import setup_driver
from consent_handler import handle_consent
from generate_simplified_html import generate_simplified_html, add_styling
from restructure_html_ai import (
    restructure_html_with_chatgpt,
    load_prompt_from_file,
    add_restructured_styling,
)
from convert_images_to_base64 import convert_images_to_base64

logging.basicConfig(stream=sys.stderr, level=logging.INFO)


def handle(event, context):

    url = event.query.get("URL", "").strip()
    output_format = event.query.get("OUT", "").strip().lower()
    ai_optimized = event.query.get("AI_OPTIMIZED", "").strip().lower() == "true"

    if not url:
        return {"statusCode": 200, "body": "No URL provided"}

    env_vars = [
        "CONSENT_IFRAME_SELECTOR",
        "USER_AGENT",
        "CHROME_BIN",  # "/usr/bin/chromium"
        "CHROMEDRIVER_PATH",  # "/usr/bin/chromedriver",
        "PROMPT_TEMPLATE_PATH",
    ]

    config = get_ENVs(env_vars)

    if not config["CHROME_BIN"] or not config["CHROMEDRIVER_PATH"]:
        raise EnvironmentError("CHROME_BIN and CHROMEDRIVER_PATH must be set.")

    driver = setup_driver(config)

    try:

        driver.get(url)

        handle_consent(config, driver)

        # Actions
        try:
            html = driver.page_source

            DOMdocument = BeautifulSoup(html, "html.parser")

            new_html = generate_simplified_html(DOMdocument, url)

            if ai_optimized:
                prompt_template = load_prompt_from_file(config["PROMPT_TEMPLATE_PATH"])
                restructured_html = restructure_html_with_chatgpt(
                    new_html, prompt_template
                )

                if restructured_html:
                    new_html = add_restructured_styling(restructured_html)
            else:
                new_html = add_styling(new_html)

            new_html = convert_images_to_base64(str(new_html))

            if output_format == "pdf":

                html_path = "/tmp/output.html"
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(str(new_html))
                time.sleep(1)
                driver.get(f"file://{html_path}")
                time.sleep(1)

                pdf = driver.execute_cdp_cmd(
                    "Page.printToPDF",
                    {
                        "printBackground": False,  # Hintergrundfarben NICHT drucken
                        "paperWidth": 8.27,  # A4 Breite
                        "paperHeight": 11.69,  # A4 Höhe
                        "marginTop": 0,  # Keine Ränder
                        "marginBottom": 0,
                        "marginLeft": 0,
                        "marginRight": 0,
                        "preferCSSPageSize": True,  # CSS @page Regeln verwenden
                    },
                )
                pdf_bytes = base64.b64decode(pdf["data"])

                # python3-http template specific response!
                return (
                    pdf_bytes,
                    200,
                    {
                        "Content-Type": "application/pdf",
                        "Content-Disposition": "inline; filename=output.pdf",
                    },
                )

            else:
                return {
                    "statusCode": 200,
                    "body": str(new_html),
                    "headers": {"Content-Type": "text/html; charset=utf-8"},
                }

        except Exception as e:
            print(f"Error while parsing page source: {e}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()


def get_ENVs(env_vars):
    config = {}

    for var in env_vars:
        value = os.getenv(var)
        if not value:
            logging.warning(f"Environment variable '{var}' is not set.")
        config[var] = value

    return config


def strip_base64_images(html: str):
    img_regex = re.compile(
        r'(<img[^>]+src=")(data:image/[^"]+)("[^>]*>)', re.IGNORECASE
    )
    images = {}

    def replacer(match):
        key = f"__IMAGE_PLACEHOLDER_{len(images)}__"
        images[key] = match.group(0)  # full <img ...>
        return key

    stripped_html = img_regex.sub(replacer, html)
    return stripped_html, images
