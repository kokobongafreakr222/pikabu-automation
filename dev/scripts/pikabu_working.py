#!/usr/bin/env python3
"""
Публикация на Пикабу — финальная рабочая версия
"""

import asyncio
from playwright.async_api import async_playwright
import json

POST_TITLE = "Коллега пёк торты для стриптиз-клубов. Я был его фокус-группой"

POST_BODY = """Ноябрь 2019-го. Москва. Наш опенспейс на 12-м этаже бизнес-центра «Башня на набережной» пах людьми, кофе и безнадёгой.

**Коллега-маньяк или почему я больше не ем сладкое**

Знаете этого человека в офисе, который слишком много улыбается? У нас такой появился. Звали его Степан. Пришёл на позицию системного аналитика и сразу завоевал любовь HR-ов — нёс печенье всем отделом, помнил дни рождения, спрашивал про выходные с искренним интересом.

Я — придурок молодой — думал: вот он, идеальный коллега.

Спустя две недели Степан начал приносить мне домашние пирожные. «Для настроения», — говорил с такой искренностью, что я чувствовал себя мудаком за свою подозрительность. Я ел, конечно. Они были охренительными. Медовик, который просто таял во рту. Наполеон с каким-то секретным кремом.

Я поправился на четыре килограмма и ни разу не подумал спросить: а нафига это ему?

**Самоирония дня**

В декабре я узнал правду. Оказалось, Степан вёл двойную жизнь. Днём — милый аналитик с печеньем. Ночью — он пекарь для стриптиз-клубов «Му-Му» и «Голубая бездна». Его торты с мастичными грудями были легендой Московской области.

Почему он это делал? «Знаешь, какая маржа на тортах в виде жопы? 400 процентов. А на софте — ноль».

Он использовал наш офис как тестовую площадку. Каждое моё «бля, обалденный медовик» — это была фокус-группа из одного жирного программиста.

**Поворот, который ломает**

Но самое жёсткое — в марте Степан уволился. Открыл кондитерскую «Сиськи от Степана» (да, реальное название) и через год купил квартиру в ЖК «Легенда». На Цветном бульваре. За наличку.

Я до сих пор работаю в том опенспейсе. Меня повысили до синьора. Но иногда, проходя мимо пустующего стола Степана, я ловлю себя на мысли: может, надо было не код учить, а крем заваривать?

А вот вам вопрос на ночь: что из вас сейчас жрёт печенье от коллеги и думает, что это просто доброта?"""

async def main():
    async with async_playwright() as p:
        print("=" * 60)
        print("ПУБЛИКАЦИЯ НА ПИКАБУ")
        print("=" * 60)
        
        # Загружаем сессию
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        # Открываем форму
        print("1. Открываю форму...")
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(3)
        
        # Заполняем поля
        print("2. Заполняю заголовок...")
        await page.locator("textarea[placeholder='Заголовок']").fill(POST_TITLE)
        
        print("3. Заполняю текст...")
        await page.locator("[contenteditable='true']").fill(POST_BODY)
        
        print("✅ Поля заполнены")
        
        # Делаем скриншот
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_before_save.png")
        
        # Получаем все кнопки и ищем "Сохранить черновик"
        print("4. Ищу кнопку сохранения...")
        buttons = await page.query_selector_all("button")
        
        save_button = None
        for i, btn in enumerate(buttons):
            text = await btn.inner_text()
            if "Сохранить черновик" in text:
                save_button = btn
                print(f"   ✅ Найдена кнопка [{i}]: '{text}'")
                break
        
        if save_button:
            print("5. Кликаю на 'Сохранить черновик'...")
            await save_button.click()
            await asyncio.sleep(4)
            
            url = page.url
            print(f"   URL: {url}")
            
            if "draft" in url or "edit" in url:
                print()
                print("=" * 60)
                print("✅ УСПЕШНО СОХРАНЕНО В ЧЕРНОВИКИ!")
                print("=" * 60)
                print()
                print(f"ССЫЛКА: {url}")
                print()
                
                # Сохраняем ссылку
                with open("/Users/malovnik/Desktop/pikabu_draft_url.txt", "w") as f:
                    f.write(url)
                print("📝 Ссылка сохранена в pikabu_draft_url.txt")
                
                # Делаем финальный скриншот
                await page.screenshot(path="/Users/malovnik/Desktop/pikabu_success.png")
            else:
                print("⚠️ Возможно не сохранилось")
                await page.screenshot(path="/Users/malovnik/Desktop/pikabu_after_click.png")
        else:
            print("   ❌ Кнопка не найдена")
        
        print()
        print("Жду 10 секунд...")
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
