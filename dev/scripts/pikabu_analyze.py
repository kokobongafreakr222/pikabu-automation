#!/usr/bin/env python3
"""
Проверка структуры DOM на Пикабу
"""

import asyncio
from playwright.async_api import async_playwright
import json

async def main():
    async with async_playwright() as p:
        print("АНАЛИЗ СТРУКТУРЫ ПИКАБУ")
        
        with open("/Users/malovnik/Desktop/pikabu_session.json", "r") as f:
            storage_state = json.load(f)
        
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()
        
        await page.goto("https://pikabu.ru/add")
        await asyncio.sleep(5)
        
        # Проверяем наличие iframe
        frames = page.frames
        print(f"Количество фреймов: {len(frames)}")
        for i, frame in enumerate(frames):
            url = frame.url
            print(f"   [{i}] {url[:60]}...")
        
        # Проверяем shadow DOM
        shadow_info = await page.evaluate("""() => {
            const allElements = document.querySelectorAll('*');
            let shadowHosts = [];
            for (const el of allElements) {
                if (el.shadowRoot) {
                    shadowHosts.push(el.tagName + (el.id ? '#' + el.id : ''));
                }
            }
            return shadowHosts.slice(0, 10);
        }""")
        print(f"\nShadow DOM hosts ({len(shadow_info)}): {shadow_info}")
        
        # Ищем форму
        form_info = await page.evaluate("""() => {
            const forms = document.querySelectorAll('form');
            return forms.length;
        }""")
        print(f"\nФорм на странице: {form_info}")
        
        # Ищем React/Vue компоненты
        react_info = await page.evaluate("""() => {
            const hasReact = typeof __REACT_DEVTOOLS_GLOBAL_HOOK__ !== 'undefined' || 
                            document.querySelector('[data-reactroot], [data-reactid]');
            const hasVue = typeof __VUE__ !== 'undefined' || 
                          document.querySelector('[data-v-]');
            return { react: !!hasReact, vue: !!hasVue };
        }""")
        print(f"\nReact/Vue: {react_info}")
        
        # Ищем обработчики событий на кнопке
        btn_info = await page.evaluate("""() => {
            const btn = Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Сохранить черновик'));
            if (!btn) return 'Button not found';
            
            // Проверяем data-атрибуты
            const attrs = {};
            for (const attr of btn.attributes) {
                if (attr.name.startsWith('data-')) {
                    attrs[attr.name] = attr.value;
                }
            }
            
            return {
                tagName: btn.tagName,
                type: btn.type,
                className: btn.className,
                dataAttrs: attrs,
                onclick: !!btn.onclick,
                hasEventListeners: btn._eventListeners !== undefined
            };
        }""")
        print(f"\nИнформация о кнопке: {btn_info}")
        
        await asyncio.sleep(10)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
