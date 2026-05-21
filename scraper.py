import re
import asyncio
import logging
import requests
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)

# Regex pattern to match emails on websites
EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

async def find_email_on_website(url: str) -> str:
    """Attempts to find contact email on the business website"""
    if not url:
        return ""
        
    if not url.startswith("http"):
        url = "http://" + url
        
    try:
        # Quick request with low timeout
        loop = asyncio.get_event_loop()
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        
        # Run synchronous request in executor to avoid blocking the asyncio event loop
        response = await loop.run_in_executor(
            None, 
            lambda: requests.get(url, headers=headers, timeout=5, verify=False)
        )
        
        if response.status_code != 200:
            return ""
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. Search in mailto: links
        for a in soup.find_all('a', href=True):
            if a['href'].startswith('mailto:'):
                email = a['href'].replace('mailto:', '').split('?')[0].strip()
                if re.match(r'^' + EMAIL_REGEX + r'$', email):
                    return email
                    
        # 2. Search in raw text using regex
        emails = re.findall(EMAIL_REGEX, response.text)
        if emails:
            # Exclude image extensions that could match regex
            valid_emails = [e for e in emails if not e.endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg'))]
            if valid_emails:
                return list(set(valid_emails))[0] # Return first unique email
                
    except Exception as e:
        logger.debug(f"Could not parse email from website {url}: {e}")
        
    return ""

async def scrape_google_maps(query: str, max_results: int = 20) -> list:
    """Scrapes Google Maps search results using Playwright"""
    logger.info(f"Launching Playwright to scrape Google Maps for: '{query}'")
    
    results = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Create context with en-US locale
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="en-US",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()
        
        search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
        await page.goto(search_url)
        await page.wait_for_timeout(4000)
        
        logger.info("Scrolling search results panel...")
        scrollable_div_selector = 'div[role="feed"]'
        
        has_results = await page.query_selector(scrollable_div_selector)
        if not has_results:
            logger.warning("Search results feed not found. Attempting to parse single business details.")
            single_lead = await parse_single_card(page)
            if single_lead:
                results.append(single_lead)
            await browser.close()
            return results

        prev_count = 0
        no_change_count = 0
        
        while len(results) < max_results:
            links = await page.query_selector_all('a[href*="/maps/place/"]')
            current_count = len(links)
            
            logger.info(f"Found elements in list: {current_count} (target: {max_results})")
            
            if current_count >= max_results:
                break
                
            if current_count == prev_count:
                no_change_count += 1
                if no_change_count >= 5:
                    logger.info("Reached end of list (or no more results available).")
                    break
            else:
                no_change_count = 0
                
            prev_count = current_count
            
            try:
                await page.evaluate(
                    f"document.querySelector('{scrollable_div_selector}').scrollBy(0, 1000)"
                )
            except Exception as e:
                logger.error(f"Error scrolling feed: {e}")
                break
                
            await page.wait_for_timeout(1500)
            
        # Get final list of unique place links
        links = await page.query_selector_all('a[href*="/maps/place/"]')
        urls = []
        for link in links:
            url = await link.get_attribute("href")
            if url and url not in urls:
                urls.append(url)
                
        logger.info(f"Total unique places to process: {len(urls[:max_results])}")
        
        # Scrape details for each business card
        for idx, url in enumerate(urls[:max_results]):
            logger.info(f"Processing lead #{idx+1} of {len(urls[:max_results])}...")
            try:
                await page.goto(url)
                await page.wait_for_timeout(2000)
                
                lead_data = await parse_single_card(page)
                if lead_data:
                    lead_data["maps_url"] = url
                    # Search email on the website if available
                    if lead_data.get("website"):
                        logger.info(f"Searching email on website: {lead_data['website']}...")
                        email = await find_email_on_website(lead_data["website"])
                        lead_data["email"] = email
                        if email:
                            logger.info(f"Found email: {email}")
                    else:
                        lead_data["email"] = ""
                        
                    results.append(lead_data)
                    logger.info(f"Successfully added lead: {lead_data['name']}")
            except Exception as e:
                logger.error(f"Error parsing business card {url}: {e}")
                
        await browser.close()
        
    return results

async def parse_single_card(page) -> dict:
    """Parses data from the currently opened business details panel in Google Maps"""
    data = {}
    
    # 1. Company Name (H1)
    try:
        h1 = await page.query_selector('h1')
        data["name"] = await h1.inner_text() if h1 else "Not specified"
    except Exception:
        data["name"] = "Not specified"
        
    # 2. Phone number
    try:
        phone_elem = await page.query_selector('button[data-item-id^="phone:tel:"]')
        if phone_elem:
            data["phone"] = await phone_elem.get_attribute("data-item-id")
            data["phone"] = data["phone"].replace("phone:tel:", "").strip()
        else:
            data["phone"] = "Not specified"
    except Exception:
        data["phone"] = "Not specified"
        
    # 3. Website
    try:
        web_elem = await page.query_selector('a[data-item-id="authority"]')
        data["website"] = await web_elem.get_attribute("href") if web_elem else ""
    except Exception:
        data["website"] = ""
        
    # 4. Address
    try:
        addr_elem = await page.query_selector('button[data-item-id="address"]')
        data["address"] = await addr_elem.inner_text() if addr_elem else "Not specified"
    except Exception:
        data["address"] = "Not specified"
        
    # 5. Rating and Reviews Count
    try:
        rating_elem = await page.query_selector('div.F7nice span[aria-hidden="true"]')
        data["rating"] = await rating_elem.inner_text() if rating_elem else "0"
        data["rating"] = data["rating"].replace(",", ".")
        
        # Support both Russian and English UI elements for robust parsing
        reviews_elem = await page.query_selector('div.F7nice button[aria-label*="reviews"], div.F7nice button[aria-label*="review"], div.F7nice button[aria-label*="отзыв"]')
        if reviews_elem:
            reviews_text = await reviews_elem.get_attribute("aria-label")
            # Extract digits from string (e.g. "124 reviews")
            reviews_count = re.findall(r'\d+', reviews_text.replace('\xa0', ''))
            data["reviews"] = int(reviews_count[0]) if reviews_count else 0
        else:
            data["reviews"] = 0
    except Exception:
        data["rating"] = "0"
        data["reviews"] = 0
        
    return data
