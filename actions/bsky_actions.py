# actions/bsky_actions.py
import time
import random
from typing import List

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException


class BlueSkyActions:
    def __init__(self, gui, urls: List[str], limit: int):
        self.gui = gui
        self.urls = urls
        self.limit = limit
        self.driver = None
        self.running = True
        self.paused = False
        self.username = "twanyangu@gmail.com"
        self.password = "Wanyangu001!"

    # ---------------- Controls ----------------
    def toggle_pause(self, paused: bool):
        self.paused = paused

    def stop(self):
        self.running = False

    # ---------------- Main ----------------
    def run(self):
        try:
            self._start_driver()
            self._login_bsky()
            total_targets = len(self.urls) * self.limit
            processed = 0

            for creator_idx, creator_url in enumerate(self.urls, start=1):
                if not self.running:
                    break

                self._log(f"\n🔎 Creator {creator_idx}/{len(self.urls)}: {creator_url}")
                followers_page = creator_url.rstrip("/") + "/followers"

                try:
                    self.driver.get(followers_page)
                    time.sleep(random.uniform(2, 3))
                except Exception as e:
                    self._log(f"⚠️ Could not open followers page: {e}")
                    continue

                follower_urls = self._scrape_followers(self.limit)
                self._log(f"ℹ️ Found {len(follower_urls)} followers")

                for i, follower_url in enumerate(follower_urls, start=1):
                    if not self.running:
                        break

                    while self.paused and self.running:
                        time.sleep(0.5)

                    self._log(f"➡️ Follower {i}/{len(follower_urls)}: {follower_url}")
                    posts, comments = self._process_follower(follower_url)

                    if posts or comments:
                        self._log(f"✅ Liked {posts} posts, {comments} comments for {follower_url}")
                    else:
                        self._log(f"⏭ Skipped {follower_url} (no posts or comments)")

                    processed += 1
                    self._update_progress(processed, total_targets)

                    wait = random.uniform(15, 20)
                    self._log(f"⏳ Waiting {wait:.1f}s...")
                    time.sleep(wait)

            self._log("\n🎉 Completed all creators.")
        finally:
            self._stop_driver()
    def _login_bsky(self):
        try:
            self._log("Logging in to bsky.app..")
            self.driver.get("https://bsky.app/")
            time.sleep(random.uniform(2, 3))
            # Click Sign in
            sign_in_btn = self.driver.find_element(By.XPATH, "//button[@aria-label='Sign in']")
            sign_in_btn.click()
            time.sleep(random.uniform(1.5, 2.5))

            # Enter username/email
            username_input = self.driver.find_element(By.CSS_SELECTOR, "input[data-testid='loginUsernameInput']")
            username_input.clear()
            username_input.send_keys(self.username)
            time.sleep(random.uniform(0.5, 1.0))

            # Enter password
            password_input = self.driver.find_element(By.CSS_SELECTOR, "input[data-testid='loginPasswordInput']")
            password_input.clear()
            password_input.send_keys(self.password)
            time.sleep(random.uniform(0.5, 1.0))

            # Click Next
            next_btn = self.driver.find_element(By.CSS_SELECTOR, "button[data-testid='loginNextButton']")
            next_btn.click()
            time.sleep(random.uniform(3, 5))

            self._log("✅ Login successful (assuming credentials are correct)")
        except Exception as e:
            self._log(f"⚠️ Login failed: {e}")

    

    # ---------------- Internals ----------------
    def _start_driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self._log("✅ Browser started")

    def _stop_driver(self):
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None
        self._log("🛑 Browser stopped")

    def _scrape_followers(self, limit: int):
        urls = []
        try:
            for _ in range(5):
                self.driver.execute_script("window.scrollBy(0, 800);")
                time.sleep(random.uniform(0.5, 1.0))

            anchors = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/profile/']")
            for a in anchors:
                href = a.get_attribute("href")
                if href and "/profile/" in href:
                    if href not in urls:
                        urls.append(href)
                if len(urls) >= limit:
                    break
        except Exception as e:
            self._log(f"⚠️ Error scraping followers: {e}")
        return urls

    def _process_follower(self, url: str):
        """
    Visits follower_url, scrolls to load posts, and likes up to 3 posts.
    Returns tuple (posts_liked, comments_liked)
    """
        posts_liked = 0
        MAX_LIKES = 3

        try:
            if self.driver.current_url != url:
                self.driver.get(url)
                time.sleep(random.uniform(2, 3))

        # Scroll to load more posts
            for _ in range(2):  # scroll 3 times
                self.driver.execute_script("window.scrollBy(0, 800);")
                time.sleep(random.uniform(1, 1.5))

        # Find all like buttons
            like_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[data-testid='likeBtn']")

            if not like_buttons:
                return posts_liked, 0  # No buttons found

        # Click the first up to MAX_LIKES buttons
            for idx, btn in enumerate(like_buttons[:MAX_LIKES]):
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                    WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable((By.XPATH, btn.get_attribute("xpath") if btn.get_attribute("xpath") else "//button[@data-testid='likeBtn']")))
                    time.sleep(0.5)
                    btn.click()
                    posts_liked += 1
                    time.sleep(random.uniform(0.6, 1.2))
                except ElementClickInterceptedException:
                    self._log("⚠️ Like button was not clickable, retrying with JavaScript click...")
                    self.driver.execute_script("arguments[0].click();", btn)
                    posts_liked += 1

                except TimeoutException:
                    self._log("⚠️ Timeout waiting for like button.")
                    continue
                except Exception as e:
                    self._log(f"⚠️ Could not click like button: {e}")
                    continue

            return posts_liked, 0  # No separate comments count

        except Exception as e:
            self._log(f"⚠️ Error processing {url}: {e}")
            return posts_liked, 0


    # ---------------- GUI Hooks ----------------
    def _log(self, msg: str):
        try:
            self.gui.log(msg)
        except Exception:
            print(msg)

    def _update_progress(self, value, maximum):
        try:
            self.gui.update_progress(value, maximum)
        except Exception:
            pass

