#!/usr/bin/env python3
"""
Активация полей перед заполнением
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
        print("АКТИВАЦИЯ ПОЛЕЙ")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(5)  # Ждём дольше
        
        # Проверяем состояние поля
        disabled = await page.evaluate("""() => {
            const textarea = document.querySelector('textarea[placeholder="Заголовок"]');
            return textarea ? textarea.disabled : 'not found';
        }""")
        print(f"Поле disabled: {disabled}")
        
        if disabled:
            print("Пытаюсь активировать...")
            # Кликаем на body чтобы снять фокус
            await page.click("body")
            await asyncio.sleep(1)
            
            # Пробуем через JavaScript включить поле
            await page.evaluate("""() => {
                const textarea = document.querySelector('textarea[placeholder="Заголовок"]');
                if (textarea) textarea.disabled = false;
            }""")
        
        # Пробуем заполнить через JavaScript
        print("Заполняю через JavaScript...")
        await page.evaluate(f"""() => {{
            const title = document.querySelector('textarea[placeholder="Заголовок"]');
            const body = document.querySelector('[contenteditable="true"]');
            
            if (title) {{
                title.disabled = false;
                title.value = "{POST_TITLE}";
                title.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
            
            if (body) {{
                body.innerText = "{POST_BODY.replace(chr(10), '\\n').replace(chr(13), '')}";
                body.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }}
        }}""")
        
        await asyncio.sleep(2)
        
        # Кликаем на кнопку сохранения
        print("Кликаю на сохранение...")
        await page.click("span:has-text('Сохранить черновик')")
        
        await asyncio.sleep(5)
        
        url = page.url
        print(f"URL: {url}")
        
        if "draft" in url:
            print("✅ СОХРАНЕНО!")
            with open("/Users/malovnik/Desktop/pikabu_link.txt", "w") as f:
                f.write(url)
        else:
            await page.screenshot(path="/Users/malovnik/Desktop/pikabu_js_fill.png")
        
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
