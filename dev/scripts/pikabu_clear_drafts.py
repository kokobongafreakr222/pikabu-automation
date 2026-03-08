#!/usr/bin/env python3
"""
Удаление старых черновиков на Пикабу
"""

import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    async with async_playwright() as p:
        print("ОЧИСТКА ЧЕРНОВИКОВ")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        # Открываем страницу черновиков
        print("1. Открываю черновики...")
        await page.goto("https://pikabu.ru/drafts")
        await asyncio.sleep(3)
        
        print(f"   Title: {await page.title()}")
        
        # Ищем кнопки удаления
        print("2. Ищу кнопки удаления...")
        
        # Делаем скриншот
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_drafts.png")
        
        # Ищем кнопки/ссылки удаления
        delete_buttons = await page.query_selector_all("""
            button:has-text('Удалить'), 
            a:has-text('Удалить'),
            [class*='delete'],
            [class*='remove']
        """)
        
        print(f"   Найдено кнопок удаления: {len(delete_buttons)}")
        
        # Удаляем первые 5 черновиков
        for i in range(5):
            print(f"\n3.{i+1}. Удаляю черновик...")
            
            # Обновляем список кнопок
            delete_btns = await page.query_selector_all("""
                button:has-text('Удалить'), 
                a:has-text('Удалить'),
                [title*='Удалить'],
                .icon-delete,
                [class*='delete']
            """)
            
            if len(delete_btns) == 0:
                print("   Больше нет кнопок удаления")
                break
            
            # Кликаем на первую
            await delete_btns[0].click()
            await asyncio.sleep(2)
            
            # Ищем подтверждение
            confirm_btns = await page.query_selector_all("""
                button:has-text('Да'),
                button:has-text('Подтвердить'),
                button:has-text('Удалить')
            """)
            
            if len(confirm_btns) > 0:
                print("   Подтверждаю удаление...")
                await confirm_btns[0].click()
                await asyncio.sleep(2)
                print("   ✅ Удалено")
            else:
                print("   Подтверждение не найдено")
        
        print("\n4. Готово!")
        print("   Обновляю страницу...")
        await page.goto("https://pikabu.ru/drafts")
        await asyncio.sleep(3)
        
        # Считаем оставшиеся черновики
        drafts = await page.query_selector_all("[class*='draft'], article, .post")
        print(f"   Осталось черновиков: {len(drafts)}")
        
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
