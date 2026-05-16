import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import re
import json

async def scrape_car_specs(vehicle_name: str):
    async with async_playwright() as p:
        # 1. Launch a full browser to handle anti-bot and complex layouts
        browser = await p.chromium.launch(headless=True)
        # Use a high-quality desktop context
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 800},
            extra_http_headers={"Accept-Language": "en-GB,en;q=0.9"}
        )
        page = await context.new_page()
        
        try:
            # Normalize user input for case-insensitivity
            clean_name = " ".join(vehicle_name.split()).lower()
            parts = clean_name.split()
            
            # Strategy: Find the correct CarWow specifications page
            success = False
            target_url = ""
            
            # A. Try direct URL prediction
            if len(parts) >= 2:
                make, model = parts[0], "-".join(parts[1:])
                target_url = f"https://www.carwow.co.uk/{make}/{model}/specifications"
                try:
                    res = await page.goto(target_url, wait_until="domcontentloaded", timeout=10000)
                    if res and res.status < 400: success = True
                except: pass

            # B. Search Fallback if direct failed
            if not success:
                search_url = f"https://www.carwow.co.uk/search?q={clean_name.replace(' ', '+')}"
                await page.goto(search_url, wait_until="networkidle", timeout=15000)
                try:
                    await page.wait_for_selector("a[href*='/specifications']", timeout=5000)
                    target_url = await page.eval_on_selector("a[href*='/specifications']", "el => el.href")
                    await page.goto(target_url, wait_until="networkidle")
                    success = True
                except:
                    # Try first general result
                    try:
                        await page.wait_for_selector(".search-result__title a", timeout=3000)
                        await page.click(".search-result__title a")
                        await page.wait_for_load_state("networkidle")
                        # Look for specifications tab on model page
                        if "specifications" not in page.url:
                            await page.click("a:has-text('Specifications')")
                            await page.wait_for_load_state("networkidle")
                        target_url = page.url
                        success = True
                    except: pass

            if not success:
                await browser.close()
                return {"success": False, "error": f"No data found for '{vehicle_name}'."}

            # 2. TRIGGER DATA RENDERING
            # Carwow's data is lazy-loaded. We MUST scroll and wait.
            await page.evaluate("window.scrollTo(0, 1500)")
            await asyncio.sleep(2.5) # Time for dynamic content to 'hydrate'

            # 3. EXTRACTION
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Basic Header Info
            title = soup.select_one("h1").get_text(strip=True) if soup.select_one("h1") else vehicle_name.title()
            price = soup.select_one(".model-header__price-rrp").get_text(strip=True) if soup.select_one(".model-header__price-rrp") else "Check deals"
            
            # Key Highlights
            features = []
            for item in soup.select(".specification-list__item, .key-specifications__item"):
                features.append(item.get_text(": ", strip=True))

            # Engine/Trim Breakdown
            engines = []
            # We look for the "Trims and Engines" carousel cards
            cards = soup.select(".engine-card, .trim-card")
            
            for card in cards:
                # Get the trim/engine name
                name_el = card.select_one(".engine-card__title, .trim-card__title, h4, h3")
                if not name_el: continue
                name = name_el.get_text(strip=True)
                
                # Technical specs inside the card
                specs = {}
                # Capture BHP/Size from the subtitle if present
                sub = card.select_one(".engine-card__subtitle, .trim-card__subtitle")
                if sub: specs["Configuration"] = sub.get_text(strip=True)
                
                # Capture the row-based specs (MPG, Acceleration, etc.)
                for row in card.select(".engine-card__spec-item, .spec-row"):
                    lbl = row.select_one(".engine-card__spec-label, .spec-label")
                    val = row.select_one(".engine-card__spec-value, .spec-value")
                    if lbl and val:
                        specs[lbl.get_text(strip=True)] = val.get_text(strip=True)
                
                # Specific pricing for this trim
                cw_p = card.select_one(".engine-card__carwow-price, .trim-card__price-carwow")
                if cw_p: specs["Carwow Price"] = cw_p.get_text(strip=True)

                if specs:
                    engines.append({"name": name, "specs": specs})

            await browser.close()
            
            return {
                "success": len(engines) > 0 or len(features) > 0,
                "vehicle": title,
                "price_range": price,
                "features": features[:8],
                "engines": engines,
                "url": target_url
            }
            
        except Exception as e:
            try: await browser.close()
            except: pass
            return {"success": False, "error": str(e)}

if __name__ == "__main__":
    # Test execution
    res = asyncio.run(scrape_car_specs("BMW M3"))
    print(json.dumps(res, indent=2))
