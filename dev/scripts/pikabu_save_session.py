#!/usr/bin/env python3
"""
Скрипт для сохранения сессии Пикабу после ручного логина
"""

import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    async with async_playwright() as p:
        # Запускаем браузер в обычном режиме (видимом)
        browser = await p.chromium.launch(headless=False)
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        )
        
        page = await context.new_page()
        
        print("=" * 60)
        print("СОХРАНЕНИЕ СЕССИИ ПИКАБУ")
        print("=" * 60)
        print()
        print("1. Открываю Пикабу...")
        await page.goto("https://pikabu.ru")
        
        print("2. Браузер открыт!")
        print()
        print("ИНСТРУКЦИЯ:")
        print("   a) Залогиньтесь на Пикабу (если нужно)")
        print("   b) Пройдите капчу/проверку DDoS-Guard")
        print("   c) Убедитесь, что вы на главной и залогинены")
        print("   d) Нажмите ENTER в терминале для сохранения сессии")
        print()
        print("Ожидаю...")
        
        # Ждём нажатия Enter
        input()
        
        print()
        print("3. Сохраняю состояние сессии...")
        
        # Сохраняем storage state (cookies, localStorage, sessionStorage)
        storage_state = await context.storage_state()
        
        # Сохраняем в файл
        state_file = "/Users/malovnik/Desktop/pikabu_session.json"
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(storage_state, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Сессия сохранена: {state_file}")
        
        # Проверяем куки
        cookies = storage_state.get("cookies", [])
        print(f"   📊 Сохранено cookies: {len(cookies)}")
        
        for cookie in cookies[:5]:  # Показываем первые 5
            print(f"      - {cookie.get('name', 'unknown')}: {cookie.get('domain', 'n/a')}")
        
        print()
        print("4. Проверка — открываю страницу создания поста...")
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(3)
        
        title = await page.title()
        print(f"   Title: {title}")
        
        if "Добавить пост" in title or "добавить" in title.lower():
            print("   ✅ Форма создания поста доступна!")
            
            # Делаем скриншот
            await page.screenshot(path="/Users/malovnik/Desktop/pikabu_form_ready.png")
            print("   📸 Скриншот сохранён")
        else:
            print("   ⚠️ Возможно нужно ещё раз пройти проверку")
        
        print()
        print("5. Сессия готова к использованию!")
        print("   Теперь можно запускать автоматизацию публикации.")
        print()
        print("Нажмите ENTER для закрытия браузера...")
        input()
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
