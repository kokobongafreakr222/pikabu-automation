#!/usr/bin/env python3
"""
Автоматическая публикация поста на Пикабу - финальная версия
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

POST_TAGS = "работа, офис, юмор, история, коллеги, кондитер, бизнес"

async def main():
    async with async_playwright() as p:
        print("ПУБЛИКАЦИЯ НА ПИКАБУ")
        print("=" * 50)
        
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
        
        # Заголовок
        print("2. Заполняю заголовок...")
        await page.locator("textarea[placeholder='Заголовок']").fill(POST_TITLE)
        print("   ✅ Заголовок")
        
        # Текст (contenteditable)
        print("3. Заполняю текст...")
        await page.locator("[contenteditable='true']").fill(POST_BODY)
        print("   ✅ Текст")
        
        # Теги (пробуем через locator по placeholder)
        print("4. Пробую добавить теги...")
        try:
            # Ждём появления поля тегов
            await asyncio.sleep(1)
            tag_input = page.locator("input[placeholder*='тег'], input[placeholder*='tag']").first
            if await tag_input.count() > 0:
                await tag_input.fill(POST_TAGS)
                print("   ✅ Теги")
            else:
                print("   ⚠️ Поле тегов не найдено (пропускаем)")
        except Exception as e:
            print(f"   ⚠️ Теги не добавлены: {e}")
        
        # Скриншот
        print("5. Делаю скриншот...")
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_ready_to_save.png")
        
        # Сохраняем черновик
        print("6. Сохраняю в черновики...")
        save_btn = page.locator("button:has-text('Сохранить черновик')")
        await save_btn.click()
        await asyncio.sleep(3)
        
        current_url = page.url
        print(f"   URL: {current_url}")
        
        if "draft" in current_url or "edit" in current_url:
            print("   ✅ УСПЕШНО СОХРАНЕНО В ЧЕРНОВИКИ!")
            with open("/Users/malovnik/Desktop/pikabu_draft_link.txt", "w") as f:
                f.write(current_url)
            print(f"   📝 Ссылка сохранена")
            print()
            print(f"ССЫЛКА НА ЧЕРНОВИК:")
            print(current_url)
        else:
            print("   ⚠️ Проверьте страницу")
            await page.screenshot(path="/Users/malovnik/Desktop/pikabu_after_click.png")
        
        print()
        print("Жду 10 секунд...")
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
