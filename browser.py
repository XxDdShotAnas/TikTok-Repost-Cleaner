import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

TIKTOK = "https://www.tiktok.com"

class RepostCleaner:
    """
    Conservative Selenium helper.
    It only clicks known repost controls and stops when it cannot identify them.
    TikTok may change its page structure; selectors are not guaranteed.
    """
    REPOST_SELECTORS = [
        "[data-e2e='repost-action-tag']",
        "[data-e2e='video-share-repost'][aria-label='Remove repost']",
        "#icon-element-repost[aria-label='Remove repost']",
        "button[aria-label='Remove repost']",
        "[role='button'][aria-label='Remove repost']",
    ]

    def __init__(self, emit):
        self.emit = emit
        self.driver = None
        self.links = []

    def log(self, message):
        self.emit("log", message)

    def open(self, username):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        # Uses Selenium Manager to locate/download a compatible driver.
        self.driver = webdriver.Chrome(options=options)
        self.driver.get(f"{TIKTOK}/@{username}")
        self.log("Opened your profile. Sign in manually if TikTok asks.")

    def scan_current_reposts(self):
        if not self.driver:
            raise RuntimeError("Browser is not open.")
        self.log("Checking the current page for video links...")
        time.sleep(2)
        # The user must manually select the Reposts tab first.
        anchors = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/video/']")
        found = []
        for anchor in anchors:
            try:
                href = anchor.get_attribute("href")
                if href and "/video/" in href and href not in found:
                    found.append(href)
            except WebDriverException:
                continue
        self.links = found
        if not found:
            self.log("No video links found. Make sure you are logged in and the Reposts tab is open.")
        else:
            self.log("Review the candidate count before starting. This scan only sees links loaded on the page.")
            self.log("If your profile has more posts, scroll the Reposts tab down and scan again.")
        return len(self.links)

    def _find_remove_control(self):
        for selector in self.REPOST_SELECTORS:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        return element
            except WebDriverException:
                continue
        return None

    def _remove_one(self, url):
        self.driver.get(url)
        time.sleep(2.5)
        control = self._find_remove_control()
        if control is None:
            return False, "No recognized Remove Repost control on this video."

        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", control)
            time.sleep(0.3)
            control.click()
        except WebDriverException:
            try:
                self.driver.execute_script("arguments[0].click();", control)
            except WebDriverException:
                return False, "Could not activate the repost control."

        # Only confirm a dialog if its button clearly says remove/undo.
        time.sleep(1)
        try:
            buttons = self.driver.find_elements(By.XPATH, "//button")
            for button in buttons:
                if not button.is_displayed() or not button.is_enabled():
                    continue
                label = (button.text or "").strip().lower()
                if label in ("remove", "remove repost", "undo repost"):
                    button.click()
                    time.sleep(1.2)
                    break
        except WebDriverException:
            pass

        # Verify by checking that the same known remove control is no longer present.
        time.sleep(1)
        if self._find_remove_control() is None:
            return True, "Repost control is no longer visible (best-effort verification)."
        return False, "Could not verify removal; stopped on this item."

    def remove_all(self):
        if not self.driver:
            raise RuntimeError("Browser is not open.")
        links = list(self.links)
        total = len(links)
        removed = 0
        self.log(f"Starting on {total} scanned link(s).")
        for index, url in enumerate(links, start=1):
            self.log(f"[{index}/{total}] Checking {url}")
            try:
                success, reason = self._remove_one(url)
            except WebDriverException as exc:
                success, reason = False, f"Browser error: {exc}"
            if success:
                removed += 1
                self.log(f"  REMOVED: {reason}")
            else:
                self.log(f"  NOT CONFIRMED: {reason}")
                self.log("Stopping to avoid clicking an uncertain control. Review TikTok in Chrome.")
                self.links = links[index-1:]
                self.emit("progress", (index, total))
                self.log(f"Finished: {removed} confirmed out of {index} attempted.")
                return
            self.emit("progress", (index, total))
        self.links = []
        self.log(f"Finished: {removed}/{total} removal(s) confirmed.")
        self.log("Note: the scan only covered links loaded when you pressed Scan.")

    def close(self):
        if self.driver:
            self.driver.quit()
            self.driver = None
