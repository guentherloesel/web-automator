from bs4 import BeautifulSoup
import requests
import mimetypes
import base64
import logging
import sys

logging.basicConfig(stream=sys.stderr, level=logging.INFO)


def convert_images_to_base64(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for img in soup.find_all("img"):
        src = img.get("src")
        if src and src.startswith("http"):
            try:
                encoded_img = process_image(src)
                img["src"] = encoded_img
            except Exception as e:
                logging.warning(f"Could not convert image {src} to base64: {e}")
    new_html = str(soup)
    return new_html


def process_image(image_url: str) -> str:
    try:
        response = requests.get(image_url, stream=True)
        response.raise_for_status()

        mime_type, _ = mimetypes.guess_type(image_url)
        if not mime_type:
            mime_type = "image/png"

        image_data = base64.b64encode(response.content).decode("utf-8")
        data_uri = f"data:{mime_type};base64,{image_data}"
        return data_uri

    except Exception as e:
        print(f"Failed to embed image {image_url}: {e}")
        return None
