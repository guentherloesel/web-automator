from selenium import webdriver  # type: ignore[import]
from selenium.webdriver.chrome.options import Options  # type: ignore[import]
from selenium.webdriver.chrome.service import Service  # type: ignore[import]


def setup_driver(config):

    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")

    # Add realistic user agent
    chrome_options.add_argument(f'--user-agent={config["USER_AGENT"]}')

    # Additional arguments to make it look more like a real browser
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.binary_location = config["CHROME_BIN"]

    service = Service(executable_path=config["CHROMEDRIVER_PATH"])
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # Hide webdriver property
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    return driver
