#!/usr/bin/env python3
"""
Поиск кнопки сохранения по классам и структуре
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
        print("ПОИСК ПО КЛАССАМ")
        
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
        
        # Ищем кнопки по CSS классам
        print("\nИщу кнопки по классам...")
        
        # Пробуем разные селекторы
        selectors = [
            "button[type='submit']",
            ".pkb-btn__host:not(.pkb-btn__host_disabled)",
            "[class*='save']",
            "[class*='draft']",
            ".pkb-editor__footer button",
            ".pkb-post-form__submit button"
        ]
        
        for selector in selectors:
            try:
                buttons = await page.query_selector_all(selector)
                print(f"   {selector}: найдено {len(buttons)}")
                for i, btn in enumerate(buttons[:3]):
                    text = await btn.inner_text()
                    print(f"      [{i}] '{text[:40]}'")
            except Exception as e:
                print(f"   {selector}: ошибка - {e}")
        
        # Пробуем найти по структуре DOM
        print("\nИщу кнопки в footer...")
        footer_buttons = await page.evaluate("""() => {
            // Ищем footer или нижнюю часть формы
            const footers = document.querySelectorAll('footer, [class*="footer"], [class*="bottom"], [class*="submit"]');
            let results = [];
            for (const footer of footers) {
                const btns = footer.querySelectorAll('button');
                for (const btn of btns) {
                    results.push({
                        text: btn.textContent.trim(),
                        className: btn.className,
                        parent: footer.className || footer.tagName
                    });
                }
            }
            return results;
        }""")
        
        print(f"   Найдено в footer: {len(footer_buttons)}")
        for btn in footer_buttons:
            print(f"      '{btn['text']}' | {btn['className'][:40]} | parent: {btn['parent'][:30]}")
        
        # Пробуем кликнуть на кнопку с type='submit'
        print("\nПробую кликнуть на button[type='submit']...")
        submit_buttons = await page.query_selector_all("button[type='submit']")
        print(f"   Найдено submit кнопок: {len(submit_buttons)}")
        
        for i, btn in enumerate(submit_buttons):
            text = await btn.inner_text()
            print(f"   Кликаю на [{i}] '{text}'...")
            await btn.click()
            await asyncio.sleep(3)
            
            url = page.url
            print(f"   URL: {url}")
            
            if "draft" in url:
                print("   ✅ УСПЕХ!")
                with open("/Users/malovnik/Desktop/pikabu_link.txt", "w") as f:
                    f.write(url)
                break
        
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
