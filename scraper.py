"""
Amazon product scraper using Selenium.
Scrapes product information from Amazon.in based on search keyword.

This version uses the proven working selectors from the CLI scraper,
adapted to return dictionaries for Flask integration.
"""

import re
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


def scrape_amazon_products(query, limit=40):
    """
    Scrapes Amazon.in results and returns product dictionaries:
    {
        "sponsored": "Yes"/"No",
        "title": str,
        "rating": float,
        "reviews": int,
        "selling_price": str,
        "mrp": str,
        "discount": str
    }
    """
    products = []

    # NOTE: Mirror the working CLI scraper as closely as possible:
    # no special options, just the default Chrome driver.
    driver = None

    try:
        # Using Chrome for the scraping session
        # Assumes chromedriver.exe is correctly installed / on PATH or in working dir.
        driver = webdriver.Chrome()
        
        wait = WebDriverWait(driver, 15)
        driver.maximize_window()
        
        driver.get("https://www.amazon.in")

        # Wait for and enter the search term
        search = wait.until(
            EC.presence_of_element_located((By.ID, "twotabsearchtextbox"))
        )
        search.clear()
        search.send_keys(query)
        search.send_keys(Keys.ENTER)

        # Allow time for initial results to load
        time.sleep(3)

        # Scroll down to load more items dynamically
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

        # Use the proven XPath selector from working CLI scraper
        product_elements = driver.find_elements(
            By.XPATH,
            "//div[contains(@class, 's-result-item') and @data-component-type='s-search-result']"
        )

        print(f"Found {len(product_elements)} search result containers.")

        # Iterate through the first 'limit' products
        for item in product_elements[:limit]:
            product = {
                "sponsored": "No",
                "title": None,
                "rating": None,
                "reviews": None,
                "selling_price": None,
                "mrp": None,
                "discount": None,
            }

            # 1. Sponsored Status
            try:
                sponsored_text = item.find_element(
                    By.XPATH, ".//span[contains(text(),'Sponsored')]"
                ).text
                if sponsored_text:
                    product["sponsored"] = "Yes"
            except:
                product["sponsored"] = "No"

            # 2. Product Title - using proven XPath from CLI scraper
            try:
                title_element = item.find_element(
                    By.XPATH,
                    ".//h2//span[contains(@class, 'a-text-normal') or contains(@class, 'a-color-base')]"
                )
                product["title"] = title_element.text.strip() if title_element.text else None
            except:
                product["title"] = None

            # 3. Rating Value - extract number from "4.2 out of 5 stars"
            try:
                rating_text = item.find_element(
                    By.CSS_SELECTOR, "span.a-icon-alt"
                ).get_attribute('innerHTML')
                
                if rating_text:
                    # Extract float from text like "4.2 out of 5 stars"
                    rating_match = re.search(r"(\d+\.?\d*)", rating_text)
                    if rating_match:
                        product["rating"] = float(rating_match.group(1))
            except:
                product["rating"] = None

            # 4. Rating Count - using proven selectors from CLI scraper
            rating_count = None
            try:
                # Attempt 1: Common class used for review count
                rating_count_element = item.find_element(
                    By.CSS_SELECTOR, "span.s-underline-text"
                )
                rating_count = rating_count_element.text
            except:
                try:
                    # Attempt 2: Fallback using href attribute method
                    rating_count_element = item.find_element(
                        By.CSS_SELECTOR, "a[href*='/product-reviews/'] span.a-size-base"
                    )
                    rating_count = rating_count_element.text
                except:
                    rating_count = None

            # Clean and convert rating count to integer
            if rating_count:
                # Remove parentheses and commas (e.g., "(1,234)" -> "1234")
                rating_count_clean = rating_count.strip('()').replace(',', '').strip()
                # Handle K and M suffixes
                try:
                    if 'K' in rating_count_clean:
                        product["reviews"] = int(float(rating_count_clean.replace('K', '')) * 1000)
                    elif 'M' in rating_count_clean:
                        product["reviews"] = int(float(rating_count_clean.replace('M', '')) * 1_000_000)
                    else:
                        # Extract only digits
                        product["reviews"] = int(re.sub(r"[^\d]", "", rating_count_clean))
                except:
                    product["reviews"] = None
            else:
                product["reviews"] = None

            # 5. Current Price (selling_price)
            try:
                price_text = item.find_element(
                    By.CSS_SELECTOR, "span.a-price-whole"
                ).text
                if price_text:
                    # Format as ₹{price}
                    product["selling_price"] = f"₹{price_text.replace(',', '').strip()}"
            except:
                product["selling_price"] = None

            # 6. MRP / Strikethrough Price (Old price)
            try:
                mrp_element = item.find_element(
                    By.CSS_SELECTOR, "span.a-text-price"
                )
                mrp_text = mrp_element.text.replace('M.R.P:', '').strip()
                if mrp_text:
                    # Clean and format
                    mrp_clean = mrp_text.replace('₹', '').strip()
                    product["mrp"] = f"₹{mrp_clean}" if mrp_clean else None
                else:
                    product["mrp"] = None
            except:
                product["mrp"] = None

            # 7. Discount (% off)
            try:
                discount_text = item.find_element(
                    By.XPATH, ".//span[contains(text(),'% off')]"
                ).text
                product["discount"] = discount_text.strip() if discount_text else None
            except:
                product["discount"] = None

            # Only add product if it has at least a title
            if product["title"]:
                products.append(product)
                print(f"Scraped product {len(products)}: {product['title'][:50]}...")

        print(f"Successfully scraped {len(products)} products.")
        return products

    except Exception as e:
        print(f"Scraper fatal error: {e}")
        import traceback
        traceback.print_exc()
        return []

    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass
