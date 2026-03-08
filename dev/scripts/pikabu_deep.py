#!/usr/bin/env python3
"""
Глубокий анализ кнопок на Пикабу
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
        print("=" * 70)
        print("ГЛУБОКИЙ АНАЛИЗ КНОПОК ПИКАБУ")
        print("=" * 70)
        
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
        
        # Получаем детальную информацию о всех кнопках
        buttons_info = await page.evaluate("""() => {
            const buttons = Array.from(document.querySelectorAll('button'));
            return buttons.map((btn, i) => ({
                index: i,
                text: btn.textContent.trim(),
                className: btn.className,
                disabled: btn.disabled,
                type: btn.type,
                id: btn.id,
                dataAction: btn.getAttribute('data-action'),
                ariaLabel: btn.getAttribute('aria-label'),
                rect: btn.getBoundingClientRect()
            }));
        }""")
        
        print(f"\nВсего кнопок: {len(buttons_info)}")
        
        # Ищем кнопки с "Сохранить"
        print("\n" + "=" * 70)
        print("КНОПКИ С 'СОХРАНИТЬ':")
        print("=" * 70)
        
        save_buttons = [b for b in buttons_info if 'сохранить' in b['text'].lower()]
        print(f"Найдено: {len(save_buttons)}")
        
        for btn in save_buttons:
            print(f"\n   [{btn['index']}] '{btn['text']}'")
            print(f"       class: {btn['className']}")
            print(f"       disabled: {btn['disabled']}")
            print(f"       type: {btn['type']}")
            print(f"       id: {btn['id']}")
            print(f"       data-action: {btn['dataAction']}")
            print(f"       aria-label: {btn['ariaLabel']}")
            print(f"       position: x={btn['rect'].x}, y={btn['rect'].y}")
        
        # Показываем первые 15 кнопок
        print("\n" + "=" * 70)
        print("ПЕРВЫЕ 15 КНОПОК:")
        print("=" * 70)
        
        for btn in buttons_info[:15]:
            text = btn['text'][:50] if btn['text'] else '(empty)'
            print(f"   [{btn['index']:2}] '{text}' | disabled={btn['disabled']} | type={btn['type']}")
        
        # Кликаем на все кнопки "Сохранить" по очереди
        if save_buttons:
            print("\n" + "=" * 70)
            print("ПРОБУЮ КЛИКАТЬ:")
            print("=" * 70)
            
            for btn in save_buttons:
                print(f"\nКликаю на [{btn['index']}] '{btn['text']}'...")
                
                # Используем JavaScript клик
                result = await page.evaluate(f"""() => {{
                    const btn = document.querySelectorAll('button')[{btn['index']}];
                    if (btn) {{
                        // Создаём полноценное событие
                        const mousedown = new MouseEvent('mousedown', {{ bubbles: true }});
                        const mouseup = new MouseEvent('mouseup', {{ bubbles: true }});
                        const click = new MouseEvent('click', {{ bubbles: true }});
                        
                        btn.dispatchEvent(mousedown);
                        btn.dispatchEvent(mouseup);
                        btn.dispatchEvent(click);
                        
                        return 'Clicked ' + btn.textContent.trim();
                    }}
                    return 'Button not found';
                }}""")
                
                print(f"   Результат: {result}")
                await asyncio.sleep(3)
                
                url = page.url
                print(f"   URL: {url}")
                
                if "draft" in url:
                    print("   ✅✅✅ СОХРАНЕНО! ✅✅✅")
                    with open("/Users/malovnik/Desktop/pikabu_success_url.txt", "w") as f:
                        f.write(url)
                    break
        
        await asyncio.sleep(5)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
