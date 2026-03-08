#!/usr/bin/env python3
"""
Ждём полной загрузки формы Пикабу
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
        print("ЖДЁМ ЗАГРУЗКИ...")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/add")
        
        # Ждём, пока поле заголовка станет доступным
        print("Жду активации полей...")
        for i in range(20):
            await asyncio.sleep(1)
            
            # Проверяем состояние поля
            is_enabled = await page.evaluate("""() => {
                const el = document.querySelector('textarea[placeholder="Заголовок"]');
                return el ? !el.disabled : false;
            }""")
            
            if is_enabled:
                print(f"   Поле активно через {i+1} сек")
                break
            else:
                print(f"   [{i+1}] Поле ещё disabled...")
        
        if not is_enabled:
            print("   ⚠️ Поле так и не активировалось")
            await browser.close()
            return
        
        # Заполняем
        print("Заполняю...")
        await page.locator("textarea[placeholder='Заголовок']").fill(POST_TITLE)
        await page.locator("[contenteditable='true']").fill(POST_BODY)
        print("✅ Заполнено")
        
        await asyncio.sleep(2)
        
        # Ищем кнопку сохранения
        print("Ищу кнопку...")
        buttons = await page.query_selector_all("button[type='submit']")
        print(f"   Submit кнопок: {len(buttons)}")
        
        for i, btn in enumerate(buttons):
            text = await btn.inner_text()
            disabled = await btn.is_disabled()
            print(f"   [{i}] '{text}' disabled={disabled}")
            
            if not disabled:
                print(f"   Кликаю на [{i}]...")
                await btn.click()
                await asyncio.sleep(3)
                
                url = page.url
                print(f"   URL: {url}")
                
                if "draft" in url:
                    print("   ✅ СОХРАНЕНО!")
                    with open("/Users/malovnik/Desktop/pikabu_link.txt", "w") as f:
                        f.write(url)
                    break
        
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
