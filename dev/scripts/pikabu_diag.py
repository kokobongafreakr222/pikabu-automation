#!/usr/bin/env python3
"""
Диагностика страницы Пикабу после DDoS-Guard
"""

import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        
        page = await context.new_page()
        
        print("Открываю Пикабу...")
        await page.goto("https://pikabu.ru/add")
        
        # Ждём прохождения DDoS-Guard
        print("Жду DDoS-Guard...")
        for i in range(30):
            await asyncio.sleep(1)
            title = await page.title()
            if "DDoS-Guard" not in title and "Checking" not in title:
                print(f"Пройден! Title: {title}")
                break
        
        # Сохраняем HTML
        html = await page.content()
        with open("/Users/malovnik/Desktop/pikabu_diag.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("HTML сохранён в pikabu_diag.html")
        
        # Выводим первые 2000 символов
        print("\n=== Первые 2000 символов HTML ===")
        print(html[:2000])
        
        # Ищем все элементы формы
        print("\n=== Все input элементы ===")
        inputs = await page.query_selector_all("input, textarea, [contenteditable]")
        for inp in inputs:
            tag = await inp.evaluate("el => el.tagName")
            name = await inp.evaluate("el => el.name || el.getAttribute('name') || 'no-name'")
            placeholder = await inp.evaluate("el => el.placeholder || ''")
            print(f"  {tag}: name={name}, placeholder={placeholder[:50]}")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
