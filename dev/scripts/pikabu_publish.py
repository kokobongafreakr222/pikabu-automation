#!/usr/bin/env python3
"""
Автоматическая публикация поста на Пикабу с использованием сохранённой сессии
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
        
        # Загружаем сохранённую сессию
        print("1. Загружаю сохранённую сессию...")
        try:
            with open("/Users/malovnik/Desktop/pikabu_session.json", "r", encoding="utf-8") as f:
                storage_state = json.load(f)
            print("   ✅ Сессия загружена")
        except FileNotFoundError:
            print("   ❌ Файл сессии не найден! Сначала запустите pikabu_save_session.py")
            return
        
        # Запускаем браузер с сохранённой сессией
        print("2. Запускаю браузер с сохранённой сессией...")
        browser = await p.chromium.launch(headless=False)
        
        context = await browser.new_context(
            storage_state=storage_state,
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = await context.new_page()
        
        # Открываем форму создания поста
        print("3. Открываю форму создания поста...")
        await page.goto("https://pikabu.ru/add")
        await page.wait_for_load_state("networkidle")
        
        # Ждём загрузки формы
        print("4. Жду загрузки формы...")
        try:
            await page.wait_for_selector("input[name='title']", timeout=10000)
            print("   ✅ Форма загружена")
        except Exception as e:
            print(f"   ❌ Ошибка: {e}")
            await browser.close()
            return
        
        # Заполняем заголовок
        print("5. Заполняю заголовок...")
        await page.fill("input[name='title']", POST_TITLE)
        print(f"   {POST_TITLE}")
        
        # Заполняем текст
        print("6. Заполняю текст...")
        await page.fill("textarea[name='body']", POST_BODY)
        print(f"   Текст ({len(POST_BODY)} символов)")
        
        # Заполняем теги
        print("7. Заполняю теги...")
        await page.fill("input[name='tags']", POST_TAGS)
        print(f"   {POST_TAGS}")
        
        # Делаем скриншот
        print("8. Делаю скриншот...")
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_post_ready.png")
        print("   📸 Скриншот сохранён")
        
        # Ищем кнопку сохранения черновика
        print("9. Ищу кнопку 'Сохранить черновик'...")
        
        # Пробуем разные селекторы
        draft_button = await page.query_selector("button:has-text('Сохранить черновик')")
        
        if not draft_button:
            # Ищем по data-action
            draft_button = await page.query_selector("[data-action='save-draft']")
        
        if not draft_button:
            # Ищем по классу
            draft_button = await page.query_selector(".draft-save, .button-save-draft")
        
        if draft_button:
            print("   ✅ Кнопка найдена")
            
            # Кликаем
            print("10. Сохраняю в черновики...")
            await draft_button.click()
            await asyncio.sleep(3)
            
            # Проверяем URL
            current_url = page.url
            print(f"    Текущий URL: {current_url}")
            
            if "draft" in current_url or "edit" in current_url:
                print("    ✅ Пост сохранён в черновики!")
                print(f"    Ссылка: {current_url}")
                
                # Сохраняем ссылку в файл
                with open("/Users/malovnik/Desktop/pikabu_draft_url.txt", "w") as f:
                    f.write(current_url)
                
                print("    📝 Ссылка сохранена в pikabu_draft_url.txt")
            else:
                print("    ⚠️ Проверьте страницу вручную")
                await page.screenshot(path="/Users/malovnik/Desktop/pikabu_after_save.png")
        else:
            print("   ❌ Кнопка сохранения не найдена")
            print("   Все кнопки на странице:")
            buttons = await page.query_selector_all("button")
            for btn in buttons:
                text = await btn.inner_text()
                print(f"      - '{text}'")
        
        print()
        print("=" * 60)
        print("ГОТОВО!")
        print("=" * 60)
        
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
