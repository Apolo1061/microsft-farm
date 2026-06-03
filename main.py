import asyncio
import os
import random
import subprocess
from playwright.async_api import async_playwright

async def moltecra():
    try:
        subprocess.run(["taskkill", "/F", "/IM", "msedge.exe", "/T"], 
                       capture_output=True, check=False)
        await asyncio.sleep(2)
    except Exception:
        pass

async def pronhub(page, selector, text):
    await page.wait_for_selector(selector)
    await page.focus(selector)
    for char in text:
        await page.type(selector, char, delay=random.randint(50, 150))
    await asyncio.sleep(random.uniform(0.5, 1.0))

async def moltecra_scroll(page, timeout):
    end_time = asyncio.get_event_loop().time() + timeout
    while asyncio.get_event_loop().time() < end_time:
        scroll_amount = random.randint(200, 600)
        await page.mouse.wheel(0, scroll_amount)
        await asyncio.sleep(random.uniform(0.5, 1.5))
        
        if random.random() < 0.3:
            await page.mouse.wheel(0, -random.randint(100, 300))
            await asyncio.sleep(random.uniform(0.3, 0.8))

async def main_flow():
    await moltecra()

    try:
        with open('msg.txt', 'r', encoding='utf-8') as f:
            search_terms = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("Error: Sin msg.txt")
        return

    user_data_dir = os.path.join(os.getenv('LOCALAPPDATA'), r'Microsoft\Edge\User Data')
    profile_name = "Default"

    async with async_playwright() as p:
        try:
            context = await p.chromium.launch_persistent_context(
                user_data_dir,
                channel="msedge",
                headless=False,
                no_viewport=True,
                ignore_default_args=["--enable-automation"],
                args=[
                    f"--profile-directory={profile_name}",
                    "--disable-blink-features=AutomationControlled",
                ]
            )
            
            await context.add_init_script("Object.defineProperty(navigator, 'webdriver', { get: () => undefined });")

            page = context.pages[0] if context.pages else await context.new_page()

            async def moltecra_blocker(route):
                if route.request.resource_type in ["image", "media", "font"]:
                    await route.abort()
                else:
                    await route.continue_()
            await page.route("**/*", moltecra_blocker)

            max_searches = 30 
            count = 0
            random.shuffle(search_terms)

            for term in search_terms[:max_searches]:
                count += 1
                await page.goto("https://www.bing.com", wait_until="domcontentloaded")
                await asyncio.sleep(random.uniform(1.0, 2.5))

                search_selector = 'textarea[name="q"], input[name="q"]'
                await pronhub(page, search_selector, term)
                await page.keyboard.press("Enter")
                
                print(f"[{count}/{max_searches}] {term[:30]}...")
                await moltecra_scroll(page, random.uniform(7.0, 12.0))

            print(f"Hecho: {count} busquedas.")
            await context.close()
            
        except Exception as e:
            print(f"Err: {e}")

if __name__ == "__main__":
    asyncio.run(main_flow())
