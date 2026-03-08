#!/usr/bin/env python3
"""
Скрипт для автоматизации публикации поста на Пикабу
С обходом DDoS-Guard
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
        # Запускаем браузер с параметрами чтобы выглядеть как реальный пользователь
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = await context.new_page()
        
        print("1. Открываю Пикабу...")
        await page.goto("https://pikabu.ru/add")
        
        # Ждём прохождения DDoS-Guard (до 30 секунд)
        print("2. Жду прохождения DDoS-Guard...")
        for i in range(30):
            await asyncio.sleep(1)
            title = await page.title()
            url = page.url
            print(f"   [{i+1}/30] Title: {title}")
            
            if "DDoS-Guard" not in title and "Checking" not in title:
                print("   ✅ DDoS-Guard пройден!")
                break
        
        # Делаем скриншот
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_after_ddos.png")
        print("   📸 Скриншот сохранён")
        
        # Ждём загрузки формы
        print("\n3. Ожидаю загрузку формы...")
        try:
            await page.wait_for_selector("input[name='title']", timeout=15000)
            print("   ✅ Форма загружена!")
        except Exception as e:
            print(f"   ⚠️ Форма не загрузилась: {e}")
            await browser.close()
            return
        
        # Заполняем заголовок
        print("4. Заполняю заголовок...")
        await page.fill("input[name='title']", POST_TITLE)
        print(f"   {POST_TITLE}")
        
        # Заполняем текст
        print("5. Заполняю текст поста...")
        await page.fill("textarea[name='body']", POST_BODY)
        print(f"   Текст ({len(POST_BODY)} символов)")
        
        # Заполняем теги
        print("6. Заполняю теги...")
        await page.fill("input[name='tags']", POST_TAGS)
        print(f"   {POST_TAGS}")
        
        # Делаем скриншот перед сохранением
        await page.screenshot(path="/Users/malovnik/Desktop/pikabu_filled.png")
        print("   📸 Скриншот заполненной формы")
        
        # Ищем и нажимаем кнопку сохранения черновика
        print("\n7. Ищу кнопку сохранения...")
        
        # Пробуем найти по тексту
        draft_btn = page.locator("button:has-text('Сохранить черновик')")
        if await draft_btn.count() > 0:
            print("   Найдена кнопка 'Сохранить черновик'")
            await draft_btn.click()
            print("   ✅ Кликнул")
        else:
            # Ищем по data-action
            draft_btn = page.locator("[data-action='save-draft']")
            if await draft_btn.count() > 0:
                print("   Найдена кнопка по data-action")
                await draft_btn.click()
                print("   ✅ Кликнул")
            else:
                print("   ⚠️ Кнопка не найдена, ищу все кнопки...")
                buttons = await page.query_selector_all("button")
                for btn in buttons:
                    text = await btn.inner_text()
                    print(f"      - '{text}'")
        
        # Ждём сохранения
        await asyncio.sleep(5)
        
        # Проверяем URL
        current_url = page.url
        print(f"\n8. Текущий URL: {current_url}")
        
        if "draft" in current_url or "drafts" in current_url:
            print("   ✅ Черновик сохранён!")
        else:
            print("   ⚠️ Проверьте страницу вручную")
            await page.screenshot(path="/Users/malovnik/Desktop/pikabu_result.png")
        
        print("\n9. Жду 30 секунд для проверки...")
        await asyncio.sleep(30)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
