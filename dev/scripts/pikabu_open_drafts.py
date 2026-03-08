#!/usr/bin/env python3
"""
Открываем черновики для ручного удаления
"""

import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    async with async_playwright() as p:
        print("ОТКРЫВАЮ ЧЕРНОВИКИ")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/drafts")
        await asyncio.sleep(3)
        
        print(f"Title: {await page.title()}")
        print("\nУдали 2-3 старых черновика вручную")
        print("Закрой браузер когда закончишь")
        print("\nЖду...")
        
        await asyncio.sleep(60)  # Ждём минуту
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
