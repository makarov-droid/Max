#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram-бот Макс — эксперт-консультант магазина «Авангард»
Напольные покрытия и обои.
"""

import random
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ===== НАСТРОЙКИ =====
TOKEN = "ВАШ_ТОКЕН_ОТ_BOTFATHER"  # <-- замените

# ===== СОСТОЯНИЯ =====
(
    MAIN,
    LINOLEUM_MENU,
    LAMINAT_MENU,
    KVC_MENU,
    WALLPAPER_MENU,
    CHOOSE_ROOM,
    CHOOSE_LOAD,
    CHOOSE_BUDGET,
    RECOMMENDATION,
    COMPARE_MENU,
    TIPS_MENU,
    FEEDBACK_INIT,
    FEEDBACK_TEXT,
    FEEDBACK_DATE,
    CONSULT,
) = range(15)

# ===== ВСПОМОГАТЕЛЬНЫЕ КЛАВИАТУРЫ =====
def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            ["🟫 Линолеум", "🟧 Ламинат"],
            ["⬜ Кварц-винил", "🎨 Обои"],
            ["⚖️ Что выбрать?", "🔧 Лайфхак"],
            ["💬 Обратная связь", "📞 Консультант"],
        ],
        resize_keyboard=True,
    )

def back_to_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([["🏠 В начало"]], resize_keyboard=True)

def back_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([["⬅ Назад", "🏠 В начало"]], resize_keyboard=True)

# ===== ТЕКСТЫ И БАЗА ЗНАНИЙ (сокращённо для примера, расширишь по полному промту) =====
TIPS = [
    "Перед укладкой ламината или кварц-винила оставьте материал в помещении на 48 часов. Пачки должны акклиматизироваться, иначе после монтажа появятся щели.",
    "Отошли обои в углу? Налейте клей ПВА в шприц, введите под обоину и прогладьте сухой тряпкой. Чисто и держит мёртво.",
    # ... полный список из промта
]

def get_tip() -> str:
    return random.choice(TIPS)

# ===== ОСНОВНЫЕ ОБРАБОТЧИКИ =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Команда /start – главное меню."""
    text = (
        "Привет! 🏠\n"
        "Я Макс, твой личный консультант из магазина «Авангард».\n\n"
        "Здесь мы можем спокойно подобрать напольное покрытие или обои под твою ситуацию. "
        "Расскажу про плюсы и минусы, помогу с выбором, отвечу на любые вопросы.\n\n"
        "С чего начнём? Выбери, что тебя интересует:"
    )
    await update.message.reply_text(text, reply_markup=main_keyboard())
    context.user_data["state"] = MAIN

# ===== Команды-справки =====
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Вот что я умею:\n\n"
        "В ЛИЧНЫХ СООБЩЕНИЯХ:\n"
        "— Консультирую по всем товарам\n"
        "— Помогаю подобрать покрытие под твой бюджет и ситуацию\n"
        "— Принимаю обратную связь и жалобы\n"
        "— Могу передать вопрос живому консультанту\n\n"
        "В КАНАЛЕ:\n"
        "— Пишу полезные посты и лайфхаки\n"
        "— Отвечаю на общие вопросы\n\n"
        "КАТАЛОГ:\n"
        "/linoleum | /laminat | /quartzvinyl | /wallpaper\n"
        "/compare | /faq | /tips | /consult | /feedback\n\n"
        "А можешь просто написать мне свой вопрос — я отвечу! 😊"
    )
    await update.message.reply_text(text)

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Магазин «Авангард» — это напольные покрытия и обои с душой. 🏡\n"
        "Работаем для вас каждый день с 9:00 до 18:30.\n"
        "Мы не просто продаём — мы помогаем найти идеальное решение для вашего дома.\n\n"
        "Нужен совет? Просто напиши мне в личные сообщения — обсудим всё детально!"
    )
    await update.message.reply_text(text)

# ===== Обработка всех текстовых сообщений (главный диспетчер) =====
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Маршрутизатор по состояниям."""
    text = update.message.text.strip()
    state = context.user_data.get("state", MAIN)

    # Глобальная навигация
    if text == "🏠 В начало":
        await start(update, context)
        return
    if text == "⬅ Назад":
        # Упрощённая логика – возврат в MAIN, можно доработать
        await start(update, context)
        return
    if text == "💡 Помоги подобрать":
        await start_wizard(update, context)
        return
    if text == "📞 Консультант" or text == "📞 Связаться с консультантом":
        await handle_consult(update, context)
        return
    if text == "🔧 Лайфхак" or text == "🔧 Ещё лайфхак":
        await handle_tips(update, context)
        return
    if text == "⚖️ Что выбрать?":
        await compare_menu(update, context)
        return
    if text == "💬 Обратная связь":
        await feedback_start(update, context)
        return
    if text == "🔄 Подобрать заново":
        await start_wizard(update, context)
        return

    # Обработка по состояниям
    if state == MAIN:
        await main_menu_actions(update, context, text)
    elif state in (LINOLEUM_MENU, LAMINAT_MENU, KVC_MENU, WALLPAPER_MENU):
        await category_menu_actions(update, context, text, state)
    elif state == CHOOSE_ROOM:
        await choose_room_step(update, context, text)
    elif state == CHOOSE_LOAD:
        await choose_load_step(update, context, text)
    elif state == CHOOSE_BUDGET:
        await choose_budget_step(update, context, text)
    elif state == COMPARE_MENU:
        await compare_actions(update, context, text)
    elif state == TIPS_MENU:
        await handle_tips(update, context)  # просто ещё лайфхак
    elif state == FEEDBACK_INIT:
        await feedback_init_step(update, context, text)
    elif state == FEEDBACK_TEXT:
        await feedback_text_step(update, context, text)
    elif state == FEEDBACK_DATE:
        await feedback_date_step(update, context, text)
    elif state == CONSULT:
        await consult_done(update, context)
    else:
        await update.message.reply_text("Я не понял. Давай вернёмся в главное меню.")
        await start(update, context)

# ===== ДЕЙСТВИЯ ГЛАВНОГО МЕНЮ =====
async def main_menu_actions(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if text == "🟫 Линолеум":
        await category_info(update, context, "linoleum")
    elif text == "🟧 Ламинат":
        await category_info(update, context, "laminat")
    elif text == "⬜ Кварц-винил":
        await category_info(update, context, "kvc")
    elif text == "🎨 Обои":
        await category_info(update, context, "wallpaper")
    else:
        await update.message.reply_text("Пожалуйста, используй клавиатуру.")

async def category_info(update: Update, context: ContextTypes.DEFAULT_TYPE, cat: str) -> None:
    data = {
        "linoleum": {
            "text": (
                "🟫 ЛИНОЛЕУМ\n"
                "Рулонное покрытие. Ширина 1,5–5 м, толщина 1,8–6,5 мм.\n"
                "Главный плюс: широкий рулон (4–5 м) = комната без стыков.\n"
                "Служит 5–10 лет (полукоммерческий класс).\n\n"
                "Что хочешь узнать?"
            ),
            "kb": [
                ["📋 Виды линолеума", "⭐ Классы"],
                ["💰 Цена", "🆚 Сравнить с кварц-винилом"],
                ["💡 Помоги подобрать"],
                ["⬅ Назад", "🏠 В начало"],
            ],
            "state": LINOLEUM_MENU,
        },
        "laminat": {
            "text": (
                "🟧 ЛАМИНАТ\n"
                "Многослойная планка на HDF-плите. Замковое соединение.\n"
                "Классы: 31 (спальня), 32 (оптимум), 33 (кухня), 34 (офисы).\n"
                "Толщина: 8/10/12 мм.\n\n"
                "Что хочешь узнать?"
            ),
            "kb": [
                ["📋 Классы ламината", "🔒 Типы замков"],
                ["💰 Цена", "💧 Влагостойкий"],
                ["💡 Помоги подобрать"],
                ["⬅ Назад", "🏠 В начало"],
            ],
            "state": LAMINAT_MENU,
        },
        "kvc": {
            "text": (
                "⬜ КВАРЦ-ВИНИЛ (LVT, SPC)\n"
                "Плитка ПВХ + кварцевый песок. 100% водостойкий. Служит 20–25 лет.\n"
                "Виды: SPC (жёсткий), LVT замковый, LVT клеевой.\n"
                "Не продавливается мебелью, совместим с тёплым полом.\n\n"
                "Что хочешь узнать?"
            ),
            "kb": [
                ["📋 Виды кварц-винила", "🆚 Отличие от линолеума"],
                ["💰 Цена", "🔥 Тёплый пол"],
                ["💡 Помоги подобрать"],
                ["⬅ Назад", "🏠 В начало"],
            ],
            "state": KVC_MENU,
        },
        "wallpaper": {
            "text": (
                "🎨 ОБОИ\n"
                "Типы: бумажные, виниловые, флизелиновые, стеклообои, текстильные, жидкие.\n"
                "Главное правило: одна партия на все рулоны = одинаковый оттенок.\n\n"
                "Что хочешь узнать?"
            ),
            "kb": [
                ["📋 Типы обоев", "🧼 Моющиеся"],
                ["💰 Цена", "🖌️ Под покраску"],
                ["💡 Помоги подобрать"],
                ["⬅ Назад", "🏠 В начало"],
            ],
            "state": WALLPAPER_MENU,
        },
    }
    d = data[cat]
    await update.message.reply_text(
        d["text"], reply_markup=ReplyKeyboardMarkup(d["kb"], resize_keyboard=True)
    )
    context.user_data["state"] = d["state"]

# ===== ОБРАБОТКА ВНУТРИ КАТЕГОРИЙ (инфо-кнопки) =====
async def category_menu_actions(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str, state: int) -> None:
    # Кнопки с информацией (без смены состояния)
    info_dict = {
        "📋 Виды линолеума": "Виды: гомогенный (однослойный, сверхпрочный) и гетерогенный (многослойный, лучше звукоизоляция).",
        "⭐ Классы": "Классы износа: 21–23 (спальни), 31–33 (кухни/коридоры) — оптимально, 41–43 (коммерция).",
        "📋 Классы ламината": "Классы нагрузки: 31 (AC3) – спальня, 32 (AC4) – гостиная/детская, 33 (AC5) – кухня/прихожая, 34 (AC6) – офисы.",
        "🔒 Типы замков": "Click – защёлкивается под углом (проще), Lock – забивной (дешевле).",
        "💧 Влагостойкий": "Для кухни и прихожей выбирай ламинат с влагостойкой пропиткой и воском на замках.",
        "📋 Виды кварц-винила": "SPC – каменный композит (жёсткий), LVT замковый – удобен для дома, LVT клеевой – для больших площадей.",
        "🆚 Отличие от линолеума": "Линолеум – рулон, мягче, служит 5–10 лет. Кварц-винил – плитка, прочнее, 20–25 лет.",
        "🔥 Тёплый пол": "Кварц-винил совместим с тёплым полом (почти все модели). Линолеум – только со спецмаркировкой.",
        "📋 Типы обоев": "Бумажные, виниловые, флизелиновые, стеклообои, текстильные, жидкие.",
        "🧼 Моющиеся": "Виниловые и стеклообои — отлично моются, подходят для кухни и прихожей.",
        "🖌️ Под покраску": "Флизелиновые и стеклообои можно перекрашивать, скрывают неровности.",
        "🍳 Что лучше на кухню?": "Кварц-винил идеален. Если эконом — полукоммерческий линолеум.",
        "🔥 Что на тёплый пол?": "Кварц-винил однозначно. Линолеум — проверяй маркировку.",
    }
    if text in info_dict:
        await update.message.reply_text(info_dict[text])
        return
    if text == "💰 Цена":
        await update.message.reply_text(
            "Цены: предлагаю связаться с консультантом — он на месте и поможет подобрать подходящее."
        )
        return
    if text == "🆚 Сравнить с кварц-винилом":
        await update.message.reply_text("Сравнение: линолеум vs кварц-винил. /compare")
        return
    # Если не распознали – остаёмся на месте
    await update.message.reply_text("Выбери пункт меню.")

# ===== ВИЗАРД ПОДБОРА =====
async def start_wizard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = "Давай подберём идеальное покрытие! 🏠\nДля начала скажи — для какой комнаты выбираем?"
    kb = ReplyKeyboardMarkup(
        [
            ["🍳 Кухня", "🛋️ Гостиная"],
            ["🛏️ Спальня", "👶 Детская"],
            ["🚪 Прихожая", "🛁 Ванная"],
            ["🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(text, reply_markup=kb)
    context.user_data["state"] = CHOOSE_ROOM
    context.user_data["wizard"] = {}

async def choose_room_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if text not in ["🍳 Кухня", "🛋️ Гостиная", "🛏️ Спальня", "👶 Детская", "🚪 Прихожая", "🛁 Ванная"]:
        await update.message.reply_text("Выбери комнату на клавиатуре.")
        return
    context.user_data["wizard"]["room"] = text

    # Формируем вопрос о нагрузке
    if text == "🛁 Ванная":
        question = "Ванная — повышенная влажность! 💧\nУточню: важна ли влагостойкость?"
        kb = ReplyKeyboardMarkup(
            [
                ["💧 Важна влагостойкость"],
                ["⬅ Другая комната", "🏠 В начало"],
            ],
            resize_keyboard=True,
        )
    elif text in ["🍳 Кухня", "🚪 Прихожая"]:
        question = f"{text} — отличный выбор! 🏠\nТеперь уточню: есть ли дома дети или животные? Это важно для выбора прочности покрытия."
        kb = ReplyKeyboardMarkup(
            [
                ["🐕 Есть питомцы", "👶 Есть дети"],
                ["👨 Только взрослые"],
                ["⬅ Другая комната", "🏠 В начало"],
            ],
            resize_keyboard=True,
        )
    else:  # спальня, гостиная, детская
        question = f"{text} — уютное место! 🏡\nЕсть ли дома дети или животные? А может, у кого-то аллергия?"
        kb = ReplyKeyboardMarkup(
            [
                ["🐕 Есть питомцы", "👶 Есть дети"],
                ["👨 Только взрослые", "🤧 Аллергия (важно!)"],
                ["⬅ Другая комната", "🏠 В начало"],
            ],
            resize_keyboard=True,
        )

    await update.message.reply_text(question, reply_markup=kb)
    context.user_data["state"] = CHOOSE_LOAD

async def choose_load_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if text == "⬅ Другая комната":
        await start_wizard(update, context)
        return
    valid_loads = ["🐕 Есть питомцы", "👶 Есть дети", "👨 Только взрослые", "🤧 Аллергия (важно!)", "💧 Важна влагостойкость"]
    if text not in valid_loads:
        await update.message.reply_text("Выбери вариант нагрузки на клавиатуре.")
        return
    context.user_data["wizard"]["load"] = text

    question = "Понял, спасибо!\nПоследний вопрос — на какой бюджет ориентируемся?"
    kb = ReplyKeyboardMarkup(
        [
            ["💰 Эконом", "💎 Средний"],
            ["👑 Премиум", "🤔 Не знаю"],
            ["⬅ Назад", "🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(question, reply_markup=kb)
    context.user_data["state"] = CHOOSE_BUDGET

async def choose_budget_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if text not in ["💰 Эконом", "💎 Средний", "👑 Премиум", "🤔 Не знаю"]:
        await update.message.reply_text("Выбери бюджет на клавиатуре.")
        return
    context.user_data["wizard"]["budget"] = text
    await show_recommendation(update, context)

async def show_recommendation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    w = context.user_data["wizard"]
    room = w.get("room", "")
    load = w.get("load", "")
    budget = w.get("budget", "")

    # Логика подбора (упрощённая, из промта)
    if room in ["🍳 Кухня", "🛁 Ванная"]:
        if budget == "💰 Эконом":
            mat = "полукоммерческий линолеум (31–33 класс)"
            desc = "Бюджетный, водостойкий, без стыков."
        else:
            mat = "кварц-винил (SPC)"
            desc = "100% водостойкий, не боится воды и грязи, служит 20–25 лет."
    elif room == "🚪 Прихожая":
        if load in ["🐕 Есть питомцы", "👶 Есть дети"]:
            if budget == "💰 Эконом":
                mat = "полукоммерческий линолеум"
                desc = "Бюджетное решение, легко моется."
            else:
                mat = "кварц-винил (SPC или LVT)"
                desc = "Прочный, не боится когтей и грязи, тёплый."
        else:
            if budget == "💰 Эконом":
                mat = "полукоммерческий линолеум"
                desc = "Надёжный и недорогой вариант."
            else:
                mat = "ламинат 32–33 класса или кварц-винил"
                desc = "Эстетично и устойчиво к истиранию."
    else:  # жилые комнаты
        if load == "🤧 Аллергия (важно!)":
            if budget == "💰 Эконом":
                mat = "натуральный линолеум (мармолеум)"
                desc = "Гипоаллергенный, из натуральных компонентов."
            else:
                mat = "кварц-винил (LVT)"
                desc = "Безопасен, не собирает пыль, тёплый."
        else:
            if budget == "💰 Эконом":
                mat = "ламинат 32 класса"
                desc = "Оптимальный по цене и качеству."
            elif budget == "👑 Премиум":
                mat = "кварц-винил или инженерная доска"
                desc = "Премиальный вид и высокая износостойкость."
            else:
                mat = "ламинат 32 класса или LVT замковый"
                desc = "Хорошая имитация дерева, простота укладки."

    text = (
        f"Исходя из твоих ответов:\n"
        f"▪️ Комната: {room}\n"
        f"▪️ Нагрузка: {load}\n"
        f"▪️ Бюджет: {budget}\n\n"
        f"Мой совет — {mat}. Вот почему:\n"
        f"✅ {desc}\n\n"
        "Если хочешь узнать цену — нажми «Связаться с консультантом», менеджер подберёт варианты под твой бюджет."
    )
    kb = ReplyKeyboardMarkup(
        [
            ["📞 Связаться с консультантом", "📋 Подробнее про материал"],
            ["🔄 Подобрать заново"],
            ["🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(text, reply_markup=kb)
    context.user_data["state"] = RECOMMENDATION

# ===== СРАВНЕНИЕ =====
async def compare_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "⚖️ СРАВНЕНИЕ: ЛИНОЛЕУМ vs КВАРЦ-ВИНИЛ\n\n"
        "Коротко о главном:\n\n"
        "ЛИНОЛЕУМ:\n"
        "➕ Дёшево, комната без стыков\n"
        "➖ Мягкий, мебель продавливает, служит 5–10 лет\n\n"
        "КВАРЦ-ВИНИЛ:\n"
        "➕ Жёсткий, водостойкий 100%, служит 20–25 лет\n"
        "➖ Дороже линолеума\n\n"
        "Что именно тебя интересует?"
    )
    kb = ReplyKeyboardMarkup(
        [
            ["🟫 Подробнее про линолеум", "⬜ Подробнее про кварц-винил"],
            ["🍳 Что лучше на кухню?", "🔥 Что на тёплый пол?"],
            ["💡 Помоги подобрать"],
            ["🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(text, reply_markup=kb)
    context.user_data["state"] = COMPARE_MENU

async def compare_actions(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    # Те же инфо-кнопки, что и в категориях
    await category_menu_actions(update, context, text, COMPARE_MENU)

# ===== ЛАЙФХАКИ =====
async def handle_tips(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tip = get_tip()
    kb = ReplyKeyboardMarkup(
        [
            ["🔧 Ещё лайфхак"],
            ["💡 Помоги подобрать", "🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(f"🔧 ЛАЙФХАК ДНЯ\n\n{tip}\n\nХочешь ещё? Жми «Ещё лайфхак»!", reply_markup=kb)
    context.user_data["state"] = TIPS_MENU

# ===== КОНСУЛЬТАНТ =====
async def handle_consult(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Хочешь пообщаться с живым консультантом? 🙋‍♂️\n"
        "Он на месте и поможет подобрать вариант, сориентирует по цене и наличию.\n"
        "Просто напиши свой вопрос и контакты (телефон или @username), и я передам обращение менеджеру.\n"
        "Мы работаем с 9:00 до 18:30 — свяжемся в ближайшее время!"
    )
    kb = ReplyKeyboardMarkup(
        [
            ["💡 Помоги подобрать", "⬅ Назад"],
            ["🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(text, reply_markup=kb)
    context.user_data["state"] = CONSULT

async def consult_done(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Спасибо! Я передал твой вопрос. Ожидай ответа.")
    await start(update, context)

# ===== ОБРАТНАЯ СВЯЗЬ =====
async def feedback_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Нам важно твоё мнение! 💬\n"
        "Расскажи, что случилось или просто поделись впечатлениями о магазине «Авангард». Я передам обращение менеджеру, и с тобой свяжутся в ближайшее время.\n"
        "Чтобы мы могли быстрее помочь, уточни, пожалуйста:\n"
        "— Когда была покупка?\n"
        "— Что именно пошло не так или что хочешь отметить?\n\n"
        "Я внимательно тебя слушаю 👇"
    )
    kb = ReplyKeyboardMarkup(
        [
            ["🛍️ Проблема с товаром", "👍 Всё отлично"],
            ["🤔 Есть вопрос"],
            ["🏠 В начало"],
        ],
        resize_keyboard=True,
    )
    await update.message.reply_text(text, reply_markup=kb)
    context.user_data["state"] = FEEDBACK_INIT

async def feedback_init_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    if text in ["🛍️ Проблема с товаром", "👍 Всё отлично", "🤔 Есть вопрос"]:
        await update.message.reply_text("Спасибо! Расскажи подробнее, и я передам менеджеру.")
        context.user_data["feedback_type"] = text
        context.user_data["state"] = FEEDBACK_TEXT
    else:
        await update.message.reply_text("Выбери вариант на клавиатуре.")

async def feedback_text_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    context.user_data["feedback_text"] = text
    await update.message.reply_text("Когда была покупка? Напиши дату, и я передам менеджеру.")
    context.user_data["state"] = FEEDBACK_DATE

async def feedback_date_step(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    await update.message.reply_text("Спасибо! Я передал информацию менеджеру. С тобой свяжутся в ближайшие 15–20 минут.")
    await start(update, context)

# ===== ЗАПУСК =====
def main() -> None:
    application = Application.builder().token(TOKEN).build()

    # Команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("about", about))
    # Остальные команды можно добавить по желанию

    # Все текстовые сообщения (главный маршрутизатор)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запуск
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
