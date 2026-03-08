#!/usr/bin/env python3
"""
Работа с dropdown меню на Пикабу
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
        print("РАБОТА С DROPDOWN МЕНЮ")
        print("=" * 60)
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(3)
        
        # Заполняем поля
        await page.locator("textarea[placeholder='Заголовок']").fill(POST_TITLE)
        await page.locator("[contenteditable='true']").fill(POST_BODY)
        await asyncio.sleep(2)
        
        print("✅ Поля заполнены")
        
        # Кликаем на dropdown кнопку (index 1)
        print("1. Кликаю на dropdown кнопку [1]...")
        await page.evaluate("""() => {
            const btn = document.querySelectorAll('button')[1];
            if (btn) {
                btn.click();
                return 'Clicked: ' + btn.textContent;
            }
            return 'Not found';
        }""")
        
        await asyncio.sleep(2)
        print("   Меню открыто")
        
        # Делаем скриншот
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_dropdown.png")
        
        # Ищем кнопки в открытом меню
        print("2. Ищу кнопки в меню...")
        buttons_after = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('button')).map((b, i) => ({
                index: i,
                text: b.textContent.trim(),
                className: b.className
            }));
        }""")
        
        print(f"   Всего кнопок теперь: {len(buttons_after)}")
        
        # Показываем кнопки с сохранением
        for btn in buttons_after:
            if 'сохранить' in btn['text'].lower() or 'draft' in btn['text'].lower():
                print(f"   [{btn['index']}] '{btn['text']}' | {btn['className'][:50]}")
        
        # Пробуем кликнуть на новые кнопки
        for btn in buttons_after:
            if 'сохранить' in btn['text'].lower() and btn['index'] != 1:
                print(f"\n3. Кликаю на [{btn['index']}] '{btn['text']}'...")
                await page.evaluate(f"document.querySelectorAll('button')[{btn['index']}].click()")
                await asyncio.sleep(3)
                
                url = page.url
                print(f"   URL: {url}")
                
                if "draft" in url:
                    print("   ✅✅✅ УСПЕХ! ✅✅✅")
                    with open("/Users/malovnik/Desktop/pikabu_link.txt", "w") as f:
                        f.write(url)
                    print(f"   ССЫЛКА: {url}")
                    break
        
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
