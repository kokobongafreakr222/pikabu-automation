#!/usr/bin/env python3
"""
🚀 Pikabu Poster - Автоматизация публикации постов
Сохраняет пост в черновики с заботой о пользователе
"""

import asyncio
import sys
from datetime import datetime
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

# ═══════════════════════════════════════════════════════════════
# ⚙️  КОНФИГУРАЦИЯ ПОСТА
# ═══════════════════════════════════════════════════════════════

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

# ═══════════════════════════════════════════════════════════════
# 🎨 ЦВЕТНОЙ ВЫВОД В ТЕРМИНАЛ (Emotional Design)
# ═══════════════════════════════════════════════════════════════

class Colors:
    """Цвета для эмоционального вывода в терминал"""
    GOLD = '\033[38;5;222m'      # Золотой
    GREEN = '\033[38;5;84m'     # Успех
    RED = '\033[38;5;203m'      # Ошибка
    BLUE = '\033[38;5;81m'      # Информация
    YELLOW = '\033[38;5;229m'   # Предупреждение
    GRAY = '\033[38;5;245m'     # Вторичный
    RESET = '\033[0m'
    BOLD = '\033[1m'

class Emoji:
    """Эмодзи для эмоционального контекста"""
    ROCKET = '🚀'
    SPARKLES = '✨'
    CHECK = '✓'
    CROSS = '✗'
    WARNING = '⚠️'
    CAMERA = '📸'
    HOURGLASS = '⏳'
    LOCK = '🔒'
    PAGE = '📄'
    TAG = '🏷️'
    SAVE = '💾'
    PARTY = '🎉'
    THINKING = '🤔'
    COFFEE = '☕'

# ═══════════════════════════════════════════════════════════════
# 📝 КРАСИВЫЙ ВЫВОД
# ═══════════════════════════════════════════════════════════════

def print_header(text: str):
    """Заголовок раздела"""
    print(f"\n{Colors.GOLD}{'─' * 60}{Colors.RESET}")
    print(f"{Colors.GOLD}{Emoji.SPARKLES} {text}{Colors.RESET}")
    print(f"{Colors.GOLD}{'─' * 60}{Colors.RESET}")

def print_step(number: int, text: str):
    """Шаг процесса"""
    print(f"\n{Colors.BLUE}{number}. {text}...{Colors.RESET}")

def print_success(text: str):
    """Успешное действие"""
    print(f"   {Colors.GREEN}{Emoji.CHECK} {text}{Colors.RESET}")

def print_warning(text: str):
    """Предупреждение"""
    print(f"   {Colors.YELLOW}{Emoji.WARNING} {text}{Colors.RESET}")

def print_error(text: str):
    """Ошибка"""
    print(f"   {Colors.RED}{Emoji.CROSS} {text}{Colors.RESET}")

def print_info(text: str):
    """Информация"""
    print(f"   {Colors.GRAY}{text}{Colors.RESET}")

def print_progress(current: int, total: int, text: str = "Ожидание"):
    """Прогресс-бар"""
    width = 30
    filled = int(width * current / total)
    bar = '█' * filled + '░' * (width - filled)
    percent = int(100 * current / total)
    print(f"\r   {Colors.BLUE}{Emoji.HOURGLASS} {text}: [{bar}] {percent}%{Colors.RESET}", end='', flush=True)

# ═══════════════════════════════════════════════════════════════
# 🤖 ОСНОВНАЯ ЛОГИКА
# ═══════════════════════════════════════════════════════════════

async def wait_for_ddos_guard(page, max_seconds: int = 30):
    """Ожидание прохождения DDoS-Guard с прогрессом"""
    print_step(2, "Жду прохождения защиты DDoS-Guard")
    print_info("Это займёт несколько секунд, подождите...")
    
    for i in range(max_seconds):
        await asyncio.sleep(1)
        title = await page.title()
        
        print_progress(i + 1, max_seconds, "Проверка")
        
        if "DDoS-Guard" not in title and "Checking" not in title:
            print()  # Новая строка после прогресс-бара
            print_success("Защита пройдена! Добро пожаловать на Пикабу")
            return True
    
    print()
    print_error(f"Таймаут после {max_seconds} секунд")
    return False

async def fill_form_with_emotion(page):
    """Заполнение формы с эмоциональной обратной связью"""
    
    # Заголовок
    print_step(3, "Заполняю заголовок поста")
    try:
        await page.fill("input[name='title']", POST_TITLE)
        print_success(f"Заголовок готов: {POST_TITLE[:50]}...")
    except Exception as e:
        print_error(f"Не удалось заполнить заголовок: {e}")
        raise
    
    # Текст
    print_step(4, "Заполняю текст поста")
    try:
        await page.fill("textarea[name='body']", POST_BODY)
        word_count = len(POST_BODY.split())
        char_count = len(POST_BODY)
        print_success(f"Текст загружен: {word_count} слов, {char_count} символов")
        print_info("История Степана готова к публикации")
    except Exception as e:
        print_error(f"Не удалось заполнить текст: {e}")
        raise
    
    # Теги
    print_step(5, "Добавляю теги")
    try:
        await page.fill("input[name='tags']", POST_TAGS)
        tags_count = len(POST_TAGS.split(','))
        print_success(f"Теги добавлены: {tags_count} штук")
    except Exception as e:
        print_error(f"Не удалось добавить теги: {e}")
        raise

async def save_draft_with_feedback(page):
    """Сохранение черновика с обратной связью"""
    
    print_step(6, "Ищу кнопку сохранения черновика")
    
    # Пробуем разные селекторы
    selectors = [
        "button:has-text('Сохранить черновик')",
        "[data-action='save-draft']",
        "button[type='submit']:not([disabled])"
    ]
    
    draft_btn = None
    for selector in selectors:
        btn = page.locator(selector).first
        if await btn.is_visible():
            draft_btn = btn
            print_success(f"Кнопка найдена: {selector}")
            break
    
    if not draft_btn:
        print_error("Не удалось найти кнопку сохранения")
        return False
    
    print_step(7, "Сохраняю черновик")
    print_info("Это может занять несколько секунд...")
    
    try:
        await draft_btn.click()
        await asyncio.sleep(3)
        
        # Проверяем результат
        current_url = page.url
        
        if "draft" in current_url or "drafts" in current_url:
            print_success("Черновик успешно сохранён!")
            print()
            print(f"{Colors.GOLD}{'=' * 60}{Colors.RESET}")
            print(f"{Colors.GREEN}{Emoji.PARTY} УСПЕХ!{Colors.RESET}")
            print(f"{Colors.GOLD}Ваш пост сохранён в черновиках{Colors.RESET}")
            print(f"{Colors.BLUE}🔗 Ссылка: {current_url}{Colors.RESET}")
            print(f"{Colors.GOLD}{'=' * 60}{Colors.RESET}")
            return True
        else:
            print_warning("URL не изменился, проверьте вручную")
            return False
            
    except Exception as e:
        print_error(f"Ошибка при сохранении: {e}")
        return False

async def main():
    """Главная функция с эмоциональным UX"""
    
    # Приветствие
    print()
    print(f"{Colors.GOLD}{'=' * 60}{Colors.RESET}")
    print(f"{Colors.GOLD}{Emoji.ROCKET} Pikabu Poster v2.0{Colors.RESET}")
    print(f"{Colors.GRAY}Автоматизация публикации с заботой о пользователе{Colors.RESET}")
    print(f"{Colors.GOLD}{'=' * 60}{Colors.RESET}")
    print()
    
    start_time = datetime.now()
    
    async with async_playwright() as p:
        # Запуск браузера
        print_step(1, "Запускаю браузер")
        print_info("Настраиваю окружение для обхода защиты...")
        
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.0.36'
        )
        
        page = await context.new_page()
        print_success("Браузер готов к работе")
        
        # Открываем Пикабу
        print()
        print(f"{Colors.BLUE}{Emoji.PAGE} Открываю страницу создания поста...{Colors.RESET}")
        
        try:
            await page.goto("https://pikabu.ru/add", timeout=30000)
        except PlaywrightTimeout:
            print_error("Таймаут при загрузке страницы")
            await browser.close()
            return
        
        # Ждём DDoS-Guard
        if not await wait_for_ddos_guard(page):
            print_error("Не удалось пройти защиту DDoS-Guard")
            print_info("Попробуйте запустить скрипт позже")
            await browser.close()
            return
        
        # Заполняем форму
        print_header("Заполнение формы")
        
        try:
            await fill_form_with_emotion(page)
        except Exception as e:
            print_error(f"Ошибка при заполнении формы: {e}")
            
            # Делаем скриншот для диагностики
            debug_path = "/Users/malovnik/Desktop/pikabu_error_debug.png"
            await page.screenshot(path=debug_path)
            print_info(f"Скриншот ошибки сохранён: {debug_path}")
            
            await browser.close()
            return
        
        # Сохраняем черновик
        print_header("Сохранение")
        
        success = await save_draft_with_feedback(page)
        
        if not success:
            # Делаем скриншот для диагностики
            debug_path = "/Users/malovnik/Desktop/pikabu_debug.png"
            await page.screenshot(path=debug_path)
            print()
            print_warning(f"Скриншот сохранён для диагностики: {debug_path}")
        
        # Финальная статистика
        elapsed = (datetime.now() - start_time).total_seconds()
        
        print()
        print(f"{Colors.GRAY}{'─' * 60}{Colors.RESET}")
        print(f"{Colors.GRAY}⏱️  Время выполнения: {elapsed:.1f} секунд{Colors.RESET}")
        print(f"{Colors.GRAY}{'─' * 60}{Colors.RESET}")
        print()
        
        # Прощаемся
        if success:
            print(f"{Colors.GREEN}{Emoji.COFFEE} Отличная работа! Пост готов к публикации.{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}{Emoji.THINKING} Что-то пошло не так. Проверьте скриншот.{Colors.RESET}")
        
        print()
        print(f"{Colors.GRAY}Браузер остаётся открытым для проверки...{Colors.RESET}")
        print(f"{Colors.GRAY}Закройте окно браузера, когда закончите{Colors.RESET}")
        
        # Держим браузер открытым
        await asyncio.sleep(60)
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print()
        print(f"\n{Colors.YELLOW}{Emoji.WARNING} Прервано пользователем{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print()
        print(f"\n{Colors.RED}{Emoji.CROSS} Критическая ошибка: {e}{Colors.RESET}")
        sys.exit(1)
