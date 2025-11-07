import logging
from selenium.webdriver.common.by import By  # type: ignore[import]
from selenium.webdriver.support.ui import WebDriverWait  # type: ignore[import]
from selenium.webdriver.support import expected_conditions as EC  # type: ignore[import]


def handle_consent(config, driver):

    try:
        consent_iframe = get_iframe(driver, selector=config["CONSENT_IFRAME_SELECTOR"])

        if not consent_iframe:
            logging.warning("No consent iframe found.")
            return

        # switch to iframe
        driver.switch_to.frame(consent_iframe)

        # find and click the consent button
        try:
            WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "#notice button"))
            )
            consent_button = driver.find_element(By.ID, "notice").find_element(
                By.TAG_NAME, "button"
            )
            consent_button.click()
            logging.info("Consent button clicked.")
        except Exception as e:
            logging.error(f"Error clicking consent button in iframe: {e}")

        # return to main content
        driver.switch_to.default_content()

    except Exception as e:
        logging.error(f"Error handling consent iframe: {e}")


def get_iframe(driver, selector):

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
        )
        iframes = driver.find_elements(By.CSS_SELECTOR, selector)
        logging.debug(f"Found {len(iframes)} iframes")

        if iframes:
            logging.info(f"Selected iframe: id='{iframes[0].get_attribute('id')}'")
            return iframes[0]

    except Exception as e:
        logging.error(f"Error finding iframe: {e}")

    return None
