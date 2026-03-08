#!/usr/bin/env python3
"""
Диагностика формы Пикабу с сохранённой сессией
"""

import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    async with async_playwright() as p:
        print("Диагностика формы Пикабу...")
        print()
        
        # Загружаем сессию
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        print("1. Открываю pikabu.ru/add...")
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(5)
        
        # Сохраняем HTML
        html = await page.content()
        with open("/Users/malovnik/Desktop/pikabu_form_debug.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("   HTML сохранён")
        
        # Скриншот
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_form_debug.png")
        print("   Скриншот сохранён")
        
        # Ищем все элементы
        print("\n2. Анализирую страницу...")
        print(f"   URL: {page.url}")
        print(f"   Title: {await page.title()}")
        
        # Ищем input
        inputs = await page.query_selector_all("input, textarea")
        print(f"\n   Найдено полей ввода: {len(inputs)}")
        for i, inp in enumerate(inputs[:10]):
            tag = await inp.evaluate("el => el.tagName")
            name = await inp.evaluate("el => el.name || el.getAttribute('name') || 'no-name'")
            input_type = await inp.evaluate("el => el.type || 'textarea'")
            placeholder = await inp.evaluate("el => el.placeholder || ''")
            print(f"      [{i}] {tag} name='{name}' type='{input_type}' placeholder='{placeholder[:40]}'")
        
        # Ищем кнопки
        buttons = await page.query_selector_all("button, [role='button']")
        print(f"\n   Найдено кнопок: {len(buttons)}")
        for i, btn in enumerate(buttons[:10]):
            text = await btn.evaluate("el => el.textContent.trim()")
            print(f"      [{i}] '{text[:50]}'")
        
        print("\n3. Жду 15 секунд для проверки...")
        await asyncio.sleep(15)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
