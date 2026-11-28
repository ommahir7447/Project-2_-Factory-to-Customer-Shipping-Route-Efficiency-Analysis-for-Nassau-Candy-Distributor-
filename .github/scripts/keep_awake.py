"""Open each Streamlit app in a headless browser so Streamlit Community Cloud doesn't put it to sleep.

If an app is already asleep, click its "wake up" button and wait for it to start.
"""
import sys

from playwright.sync_api import sync_playwright

APPS = [
    "https://project1-predictive-forecasting-of-care-load-and-placement-dem.streamlit.app/",
    "https://fhwreujasr7kav3gogvjhc.streamlit.app/",
]
WAKE_BUTTON = "Yes, get this app back up"


def visit(page, url: str) -> bool:
    page.goto(url, wait_until="domcontentloaded", timeout=90_000)
    page.wait_for_timeout(8_000)
    button = page.get_by_role("button", name=WAKE_BUTTON)
    if button.count():
        print(f"{url}: asleep, waking it up")
        button.first.click()
        page.wait_for_timeout(60_000)
    # Once the app is up, the sleep page (and its wake button) is gone.
    loaded = page.get_by_role("button", name=WAKE_BUTTON).count() == 0
    print(f"{url}: {'awake' if loaded else 'could not confirm the app loaded'}")
    return loaded


def main() -> int:
    ok = True
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for url in APPS:
            try:
                ok &= visit(page, url)
            except Exception as exc:  # keep going so one slow app doesn't block the other
                print(f"{url}: error {exc}")
                ok = False
        browser.close()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
