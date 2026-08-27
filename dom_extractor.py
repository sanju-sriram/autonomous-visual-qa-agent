import asyncio
from playwright.async_api import async_playwright

class DOMExtractor:
    def __init__(self, headless=True):
        self.headless = headless

    async def get_page_state(self, url: str):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            page = await browser.new_page(viewport={"width": 1280, "height": 720})
            await page.goto(url, wait_until="networkidle")

            elements_data = await page.evaluate("""
                () => {
                    const interactive = document.querySelectorAll('a, button, input, select, textarea, [role="button"]');
                    let elementList = [];
                    
                    interactive.forEach((el, index) => {
                        const rect = el.getBoundingClientRect();
                        if (rect.width > 0 && rect.height > 0 && window.getComputedStyle(el).visibility !== 'hidden') {
                            el.setAttribute('data-ai-id', index);
                            el.style.border = '2px solid red';
                            
                            elementList.push({
                                id: index,
                                tag: el.tagName.toLowerCase(),
                                text: el.innerText.trim() || el.placeholder || el.getAttribute('aria-label') || '',
                                type: el.type || '',
                                bounds: { x: rect.left, y: rect.top, width: rect.width, height: rect.height }
                            });
                        }
                    });
                    return elementList;
                }
            """)

            screenshot_bytes = await page.screenshot(type="jpeg", quality=80)
            await browser.close()
            return screenshot_bytes, elements_data
