#!/usr/bin/env python3
"""
Скрипт для автоматизации публикации поста на Пикабу
"""

import asyncio
from playwright.async_api import async_playwright

# Данные для поста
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

POST_TAGS = "работа, офис, юмор, история, коллеги, кондитер, бизнес"

async def main():
    async with async_playwright() as p:
        # Запускаем браузер
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        print("1. Открываю Пикабу...")
        await page.goto("https://pikabu.ru/add")
        await page.wait_for_load_state("networkidle")
        
        # Делаем скриншот для диагностики
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_page1.png")
        print("   📸 Скриншот сохранён: /Users/malovnik/Desktop/pikabu_page1.png")
        
        # Выводим HTML для анализа
        html = await page.content()
        with open("/Users/malovnik/Desktop/pikabu_page.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("   📄 HTML сохранён: /Users/malovnik/Desktop/pikabu_page.html")
        
        # Ищем все input поля
        inputs = await page.query_selector_all("input, textarea")
        print(f"\n2. Найдено {len(inputs)} полей ввода:")
        for i, inp in enumerate(inputs[:10]):  # Показываем первые 10
            tag = await inp.evaluate("el => el.tagName")
            name = await inp.evaluate("el => el.name || el.placeholder || el.className || 'unnamed'")
            input_type = await inp.evaluate("el => el.type || 'textarea'")
            print(f"   [{i}] {tag}: name='{name}', type='{input_type}'")
        
        # Ищем все кнопки
        buttons = await page.query_selector_all("button")
        print(f"\n3. Найдено {len(buttons)} кнопок:")
        for i, btn in enumerate(buttons[:10]):
            text = await btn.evaluate("el => el.textContent.trim()")
            print(f"   [{i}] '{text}'")
        
        print("\n4. Жду 30 секунд для ручной проверки...")
        await asyncio.sleep(30)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
