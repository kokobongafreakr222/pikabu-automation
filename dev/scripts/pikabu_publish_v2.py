#!/usr/bin/env python3
"""
Автоматическая публикация поста на Пикабу с использованием сохранённой сессии
Версия 2 - с правильными селекторами
"""

import asyncio
from playwright.async_api import async_playwright
import json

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
        print("=" * 60)
        print("ПУБЛИКАЦИЯ ПОСТА НА ПИКАБУ")
        print("=" * 60)
        print()
        
        # Загружаем сессию
        print("1. Загружаю сессию...")
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        # Открываем форму
        print("2. Открываю форму...")
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(3)
        
        print(f"   Title: {await page.title()}")
        
        # Заполняем заголовок (по placeholder)
        print("3. Заполняю заголовок...")
        title_field = page.locator("textarea[placeholder='Заголовок']")
        await title_field.fill(POST_TITLE)
        print(f"   {POST_TITLE}")
        
        # Заполняем текст поста (ищем textarea без placeholder или contenteditable)
        print("4. Заполняю текст...")
        # Ищем вторую textarea или contenteditable div
        textareas = await page.query_selector_all("textarea")
        if len(textareas) >= 2:
            await textareas[1].fill(POST_BODY)
            print(f"   Текст ({len(POST_BODY)} символов)")
        else:
            # Ищем contenteditable
            contenteditable = await page.query_selector("[contenteditable='true']")
            if contenteditable:
                await contenteditable.fill(POST_BODY)
                print(f"   Текст через contenteditable")
            else:
                print("   ⚠️ Не найдено поле для текста")
        
        # Заполняем теги (третий input type='text')
        print("5. Заполняю теги...")
        text_inputs = await page.query_selector_all("input[type='text']")
        if len(text_inputs) >= 1:
            # Пробуем последний текстовый input для тегов
            await text_inputs[-1].fill(POST_TAGS)
            print(f"   {POST_TAGS}")
        
        # Скриншот
        print("6. Делаю скриншот...")
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_filled_v2.png")
        print("   📸 Сохранён")
        
        # Ищем кнопку сохранения
        print("7. Ищу кнопку 'Сохранить черновик'...")
        save_button = page.locator("button:has-text('Сохранить черновик')")
        
        if await save_button.count() > 0:
            print("   ✅ Найдена")
            print("8. Сохраняю в черновики...")
            await save_button.click()
            await asyncio.sleep(3)
            
            current_url = page.url
            print(f"   URL: {current_url}")
            
            if "draft" in current_url or "edit" in current_url:
                print("   ✅ Сохранено в черновики!")
                with open("/Users/malovnik/Desktop/pikabu_draft_url.txt", "w") as f:
                    f.write(current_url)
                print(f"   📝 Ссылка: {current_url}")
            else:
                print("   ⚠️ Проверьте вручную")
        else:
            print("   ❌ Кнопка не найдена")
        
        print()
        print("Готово!")
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
