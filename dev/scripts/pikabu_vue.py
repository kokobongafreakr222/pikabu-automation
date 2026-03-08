#!/usr/bin/env python3
"""
Публикация на Пикабу — Vue.js aware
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
        print("ПУБЛИКАЦИЯ НА ПИКАБУ — Vue.js")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(3)
        
        # Заполняем заголовок через type (как реальный пользователь)
        print("1. Заполняю заголовок...")
        title_field = page.locator("textarea[placeholder='Заголовок']")
        await title_field.click()
        await title_field.fill(POST_TITLE)
        await page.keyboard.press("Tab")  # Уходим из поля
        await asyncio.sleep(0.5)
        
        # Заполняем текст
        print("2. Заполняю текст...")
        body_field = page.locator("[contenteditable='true']")
        await body_field.click()
        await body_field.fill(POST_BODY)
        await page.keyboard.press("Tab")
        await asyncio.sleep(0.5)
        
        print("✅ Поля заполнены")
        
        # Проверяем класс кнопки
        print("3. Проверяю состояние кнопки...")
        btn_class = await page.evaluate("""() => {
            const btn = Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Сохранить черновик'));
            return btn ? btn.className : 'not found';
        }""")
        print(f"   Класс кнопки: {btn_class[:100]}")
        
        if 'disabled' in btn_class:
            print("   ⚠️ Кнопка всё ещё disabled")
            print("   Возможно нужно заполнить теги...")
            
            # Пробуем найти и заполнить теги
            try:
                tag_input = page.locator("input[type='text']").last
                await tag_input.click()
                await tag_input.fill("работа, офис, юмор")
                await page.keyboard.press("Tab")
                await asyncio.sleep(1)
                
                # Проверяем снова
                btn_class2 = await page.evaluate("""() => {
                    const btn = Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Сохранить черновик'));
                    return btn ? btn.className : 'not found';
                }""")
                print(f"   Класс после тегов: {btn_class2[:100]}")
            except Exception as e:
                print(f"   Не удалось заполнить теги: {e}")
        
        # Ждём активации кнопки
        print("4. Жду 3 секунды...")
        await asyncio.sleep(3)
        
        # Кликаем
        print("5. Кликаю...")
        await page.click("button:has-text('Сохранить черновик')")
        
        await asyncio.sleep(5)
        
        url = page.url
        print(f"   URL: {url}")
        
        if "draft" in url:
            print("✅ СОХРАНЕНО!")
            with open("/Users/malovnik/Desktop/pikabu_link.txt", "w") as f:
                f.write(url)
            print(f"ССЫЛКА: {url}")
        else:
            print("⚠️ Не сохранилось")
            await page.screenshot(path="/Users/malovnik/Desktop/pikabu_vue.png")
        
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
