import logging
from bs4 import BeautifulSoup


def generate_simplified_html(DOMdocument, url):

    page_title = DOMdocument.title.string

    new_html = BeautifulSoup(
        f"<!DOCTYPE html><head><meta charset='UTF-8'><title>{page_title}</title></head><body><main><article></article></main></body></html>",
        "html.parser",
    )

    header = DOMdocument.find("header", {"data-area": "intro"})
    if header:
        logging.info("Header")
        headline = header.find("h2")
        sub_headline = header.find("div", class_="RichText")
        if sub_headline:
            if "class" in sub_headline.attrs:
                sub_headline["class"] = ["RichText"]

        wrapper_div = new_html.new_tag("div")
        wrapper_div["class"] = ["header"]
        wrapper_div.append(headline)
        wrapper_div.append(sub_headline)

        new_html.article.append(wrapper_div)

    presentational_image_container = DOMdocument.find(
        "div", {"data-area": "presentation_element>image"}
    )
    if presentational_image_container:
        logging.info("presentational_image_container")
        pres_img = presentational_image_container.find("img")

        if pres_img:
            wrapper_div = new_html.new_tag("div")
            wrapper_div["class"] = ["top-image-wrapper"]
            wrapper_div.append(pres_img)

            if pres_img.has_attr("title"):
                span = new_html.new_tag("span")
                span.string = pres_img["title"]
                wrapper_div.append(span)

            new_html.article.append(wrapper_div)

    # article
    article_top_image_container = DOMdocument.find(
        "div", {"data-area": "top_element>image"}
    )
    if article_top_image_container:
        logging.info("article_top_image_container")
        top_img = article_top_image_container.find("img")

        if top_img:
            wrapper_div = new_html.new_tag("div")
            wrapper_div["class"] = ["top-image-wrapper"]
            wrapper_div.append(top_img)

            if top_img.has_attr("title"):
                span = new_html.new_tag("span")
                span.string = top_img["title"]
                wrapper_div.append(span)

            new_html.article.append(wrapper_div)

    body_div = DOMdocument.find("div", {"data-area": "body"})

    # Start iterating from the first child
    current_element = body_div.find()  # Get the first child

    while current_element:
        # Check if the element is a targeted <div> or <section>
        if current_element.name == "div" and current_element.get("data-area") == "text":

            rich_text = current_element.find("div", class_="RichText")

            if rich_text:
                if "class" in rich_text.attrs:
                    rich_text["class"] = ["RichText"]

                new_html.article.append(rich_text)

        elif (
            current_element.name == "section"
            and current_element.get("data-area") == "image"
        ):

            img = current_element.find("img")

            if img:
                wrapper_div = new_html.new_tag("div")
                wrapper_div["class"] = ["img-wrapper"]

                if img.has_attr("data-src"):
                    new_img = new_html.new_tag("img")
                    new_img["src"] = img["data-src"]
                    wrapper_div.append(new_img)

                if img.has_attr("title"):
                    span = new_html.new_tag("span")
                    span.string = img["title"]
                    wrapper_div.append(span)

                new_html.article.append(wrapper_div)

        # todo: try later to get more images from gallery
        elif (
            current_element.name == "section"
            and current_element.get("data-area") == "gallery"
        ):

            img = current_element.find("img")

            if img:
                wrapper_div = new_html.new_tag("div")
                wrapper_div["class"] = ["img-wrapper"]

                if img.has_attr("data-src"):
                    new_img = new_html.new_tag("img")
                    new_img["src"] = img["data-src"]
                    wrapper_div.append(new_img)

                if img.has_attr("title"):
                    span = new_html.new_tag("span")
                    span.string = img["title"]
                    wrapper_div.append(span)

                new_html.article.append(wrapper_div)

        # Move to the next element in the document
        current_element = current_element.find_next_sibling()

    # link to source-page
    logging.info("link to source-page")
    wrapper_div = new_html.new_tag("div")
    wrapper_div["class"] = ["source"]
    source_link = new_html.new_tag("a", href=url)
    source_link.string = url
    wrapper_div.append(source_link)
    new_html.article.append(wrapper_div)

    return new_html


def add_styling(html):
    css = """
    /* Basic CSS Reset for Consistency Across Browsers */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: 'Inter', Arial, sans-serif;
        font-size: 16px;
        line-height: 1.6;
        color: #333;
        background-color: #f9f9f9;
        padding: 20px;
    }

    h1,
    h2,
    h3,
    h4,
    h5,
    h6 {
        font-weight: 700;
        margin-bottom: 1rem;
        color: #222;
    }

    h1 {
        font-size: 2rem;
        margin-top: 1.5rem;
    }

    h2 {
        font-size: 1.75rem;
    }

    h3 {
        font-size: 1.5rem;
    }

    p {
        margin-bottom: 1rem;
        line-height: 1.8;
    }

    a {
        color: #007bff;
        text-decoration: none;
    }

    a:hover {
        text-decoration: underline;
    }

    .container,
    main {
        max-width: 800px;
        margin: 0 auto;
        padding: 0 20px 20px 20px;
        background-color: #fff;
        /* White background for contrast */
        /* box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1); */
        /* Subtle shadow for elevation */
        /* border-radius: 8px; */
    }

    img {
        max-width: 100%;
        height: auto;
        display: block;
        margin-bottom: 0.5rem;
    }

    ul,
    ol {
        margin-bottom: 1rem;
        padding-left: 1.5rem;
    }

    li {
        margin-bottom: 0.5rem;
    }

    h2>span.text-primary-base {
        color: #d03d12;
        font-size: 1.125rem;
    }

    h2>span.brandUI {
        font-size: 2.75rem;
    }

    h2>span {
        display: block;
    }

    .top-image-wrapper>span,
    .img-wrapper>span {
        font-size: 0.9rem;
        color: #666
    }

    .source a {
        font-size: 0.9rem;
        color: #aaaaaa;
        width: 100%;
        display: block;

        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .source a::before {
        content: "Quelle: ";
    }

    @media print {
        body {
            background-color: white !important;
            background: white !important;
            padding: 0 !important;
            margin: 0 !important;
        }

        .container,
        main {
            background-color: white !important;
            background: white !important;
            box-shadow: none !important;
            border-radius: 0 !important;
            padding: 40px !important;
            margin: 0 !important;
            max-width: none !important;
        }

        ul,
        .RichText  {
            page-break-inside: avoid;
            break-inside: avoid;
        }

        * {
            background-color: white !important;
            background: white !important;
        }

    }
    """
    style_tag = html.new_tag("style")
    style_tag.string = css
    html.head.append(style_tag)

    return html
