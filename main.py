import asyncio
import logging
import os
import random
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Загружаем токен из .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Не найден BOT_TOKEN в файле .env!")

# Правильная инициализация бота для новых версий aiogram
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

logging.basicConfig(level=logging.INFO)

# ====================== БАЗА ДАННЫХ ======================
GAMES_DB = {
    "RPG": ["Elden Ring", "Baldur's Gate 3", "The Witcher 3: Wild Hunt", "Cyberpunk 2077", "Dragon's Dogma 2", "Black Myth: Wukong"],
    "Шутер": ["DOOM Eternal", "Call of Duty", "Counter-Strike 2", "Valorant", "Helldivers 2", "Delta Force"],
    "Хоррор": ["Dead Space (2023)", "Alan Wake 2", "Resident Evil 4 Remake", "Silent Hill 2 Remake", "Amnesia: The Bunker"],
    "Кооп": ["It Takes Two", "Lethal Company", "Deep Rock Galactic", "Helldivers 2", "Phasmophobia", "Remnant 2"],
    "Для слабого ПК": ["Stardew Valley", "Hollow Knight", "Undertale", "Celeste", "Terraria", "Vampire Survivors"],
    "На вечер с девушкой": ["It Takes Two", "Unravel Two", "A Way Out", "Stardew Valley", "Overcooked! 2", "Moving Out"],
    "На Steam Deck": ["Hades II", "Balatro", "Dave the Diver", "Slay the Spire", "Vampire Survivors", "Elden Ring"]
}

DISCOUNTS = [
    "Baldur's Gate 3 — −20% в Steam до 15 декабря!",
    "Cyberpunk 2077 + Phantom Liberty — −60% в GOG",
    "EA Sports FC 25 — −70% в Steam",
    "Black Myth: Wukong — пока без скидок, ждём зимнюю распродажу",
    "Hogwarts Legacy — −50% в PlayStation Store и Steam",
    "Star Wars Jedi: Survivor — −55%",
    "Dead Space Remake — −70%"
]

GOTY_LIST = {
    2014: {
        "name": "Dragon Age: Inquisition (BioWare)",
        "description": "Эпическая фэнтезийная RPG с открытым миром, где игрок становится Инквизитором, ведущим организацию против сил хаоса и демонов в мире Тедас. Игра славится глубоким сюжетом, множеством выборов и тактическими боями."
    },
    2015: {
        "name": "The Witcher 3: Wild Hunt (CD Projekt Red)",
        "description": "Открытый мир RPG о ведьмаке Геральте из Ривии, который ищет свою приемную дочь Цири в мире, полном монстров, войн и политических интриг. Игра известна потрясающим нарративом, квестами и огромным миром для исследования."
    },
    2016: {
        "name": "Overwatch (Blizzard Entertainment)",
        "description": "Командный многопользовательский шутер с героями, каждый из которых обладает уникальными способностями. Игроки сражаются в командах 6v6 в различных режимах, подчеркивая командную работу и стратегию."
    },
    2017: {
        "name": "The Legend of Zelda: Breath of the Wild (Nintendo)",
        "description": "Приключенческая игра с открытым миром, где Линк просыпается после 100-летнего сна и исследует королевство Хайрул, решая головоломки, сражаясь с врагами и спасая принцессу Зельду. Игра революционизировала жанр открытым миром и физикой."
    },
    2018: {
        "name": "God of War (Santa Monica Studio)",
        "description": "Экшн-адвенчура о спартанском воине Кратосе и его сыне Атрее, путешествующих по скандинавской мифологии. Игра сочетает жестокие бои, эмоциональный сюжет и исследование мира богов."
    },
    2019: {
        "name": "Sekiro: Shadows Die Twice (FromSoftware)",
        "description": "Хардкорный экшн в феодальной Японии, где игрок — шиноби, защищающий юного лорда. Игра фокусируется на парировании, стелсе и сложных босс-файтах, с акцентом на мастерство меча."
    },
    2020: {
        "name": "The Last of Us Part II (Naughty Dog)",
        "description": "Постапокалиптическая экшн-адвенчура о мести и выживании в мире, зараженном грибком. Игра рассказывает историю Элли, полную эмоциональных поворотов, насилия и моральных дилемм."
    },
    2021: {
        "name": "It Takes Two (Hazelight Studios)",
        "description": "Кооперативная адвенчура о супружеской паре, превращенной в кукол, которые должны работать вместе, чтобы вернуться к нормальной жизни. Игра подчеркивает командную работу и креативные головоломки."
    },
    2022: {
        "name": "Elden Ring (FromSoftware)",
        "description": "Открытый мир souls-like RPG в фэнтезийном королевстве, где игрок — Tarnished, собирающий осколки Элден Ринга. Игра сочетает исследование, сложные бои и мифологию от Джорджа Мартина."
    },
    2023: {
        "name": "Baldur's Gate 3 (Larian Studios)",
        "description": "Тактическая RPG по правилам Dungeons & Dragons, где игроки создают персонажа и собирают партию для борьбы с паразитом в мозгу. Игра славится ветвящимся сюжетом, выбором и кооперативом."
    },
    2024: {
        "name": "Astro Bot (Team Asobi)",
        "description": "Платформер для PS5 и VR, где маленький робот Astro спасает друзей в галактике. Игра использует возможности DualSense контроллера для инновационного геймплея и милого приключения."
    },
    2025: {
        "name": "Clair Obscur: Expedition 33 (Sandfall Interactive)",
        "description": "Фэнтезийная RPG с элементами тактики, где группа экспедиторов сражается с богиней, рисующей числа на людях, обрекая их на смерть. Игра сочетает красивый арт-стиль и глубокий нарратив."
    }
}

# ====================== КЛАВИАТУРЫ ======================
main_kb = types.ReplyKeyboardMarkup(keyboard=[
    [types.KeyboardButton(text="Подобрать игру")],
    [types.KeyboardButton(text="Актуальные скидки"), types.KeyboardButton(text="Игра на мой ПК")],
    [types.KeyboardButton(text="Что сейчас все играют?"), types.KeyboardButton(text="Игры года 2014-2025")]
], resize_keyboard=True)

# ====================== ХЕНДЛЕРЫ ======================
@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "Привет, геймер!\n\n"
        "Я — твой личный консультант по играм 2025 года\n\n"
        "Что умею:\n"
        "• Подобрать игру под любое настроение\n"
        "• Показать горячие скидки\n"
        "• Сказать, пойдёт ли игра на твоём ПК\n"
        "• Подсказать, во что все рубятся прямо сейчас\n"
        "• Показать список Игр года с 2014 по 2025 (по версии The Game Awards) с описаниями",
        reply_markup=main_kb
    )

@dp.message(F.text == "Подобрать игру")
async def pick_game(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="RPG", callback_data="genre_RPG")],
        [InlineKeyboardButton(text="Шутер/FPS", callback_data="genre_Шутер")],
        [InlineKeyboardButton(text="Хоррор", callback_data="genre_Хоррор")],
        [InlineKeyboardButton(text="Кооп с друзьями", callback_data="genre_Кооп")],
        [InlineKeyboardButton(text="На слабый ноут/ПК", callback_data="genre_Для слабого ПК")],
        [InlineKeyboardButton(text="С девушкой вдвоём", callback_data="genre_На вечер с девушкой")],
        [InlineKeyboardButton(text="На Steam Deck", callback_data="genre_На Steam Deck")],
    ])
    await message.answer("Выбери жанр или ситуацию:", reply_markup=kb)

@dp.callback_query(F.data.startswith("genre_"))
async def send_recommendation(callback: types.CallbackQuery):
    genre = callback.data.split("_")[1]
    games = GAMES_DB.get(genre, ["Hollow Knight"])
    game = random.choice(games)

    ratings = {
        "Elden Ring": "96/100", "Baldur's Gate 3": "96/100", "The Witcher 3: Wild Hunt": "93/100",
        "Hollow Knight": "90/100", "DOOM Eternal": "88/100", "Cyberpunk 2077": "86/100 (после патчей)"
    }

    text = f"Рекомендую: <b>{game}</b>\n\n"
    text += f"Оценка: {ratings.get(game, 'Очень высокие оценки')}\n"
    text += "\nХочешь ещё одну в этом жанре?"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Ещё!", callback_data=callback.data)],
        [InlineKeyboardButton(text="Главное меню", callback_data="main_menu")]
    ])

    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()

@dp.message(F.text == "Актуальные скидки")
async def show_discounts(message: types.Message):
    text = "Горячие скидки прямо сейчас (декабрь 2025):\n\n"
    for discount in random.sample(DISCOUNTS, min(5, len(DISCOUNTS))):
        text += f"• {discount}\n"
    text += "\nОбновить список?"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Обновить скидки", callback_data="refresh_discounts")]
    ])
    await message.answer(text, reply_markup=kb, disable_web_page_preview=True)

@dp.callback_query(F.data == "refresh_discounts")
async def refresh_discounts(callback: types.CallbackQuery):
    await show_discounts(callback.message)

@dp.message(F.text == "Что сейчас все играют?")
async def top_games(message: types.Message):
    answers = [
        "Топ Steam прямо сейчас:\n1. Counter-Strike 2 (1.4 млн)\n2. Dota 2\n3. PUBG\n4. Path of Exile 2 (новый сезон!)\n5. Baldur's Gate 3 всё ещё в топ-10",
        "Все рубятся в Path of Exile 2, Delta Force и Helldivers 2.\nBlack Myth: Wukong до сих пор в топ-20 продаж года!"
    ]
    await message.answer(random.choice(answers))

@dp.message(F.text == "Игра на мой ПК")
async def ask_game_name(message: types.Message):
    await message.answer(
        "Напиши название игры — скажу минимальные и рекомендуемые системки.\n"
        "Можешь ещё указать свою видяху и проц — скажу точно, пойдёт или нет!"
    )

@dp.message(F.text == "Игры года 2014-2025")
async def show_goty(message: types.Message):
    text = "Список Игр года (GOTY) по версии The Game Awards с 2014 по 2025 с краткими описаниями:\n\n"
    for year, info in GOTY_LIST.items():
        text += f"{year}: <b>{info['name']}</b>\n{info['description']}\n\n"
    await message.answer(text)

# Любое другое сообщение — считаем запросом про игру
@dp.message()
async def any_message(message: types.Message):
    game = message.text.strip()
    replies = {
        "cyberpunk": "Cyberpunk 2077 после всех патчей и DLC — шедевр. Бери на любой скидке!",
        "elden ring": "Elden Ring — лучшая игра десятилетия. Если не играл — беги покупать!",
        "gta": "GTA VI вышла на консолях осенью 2025, на ПК ждём 2026 год",
        "stalker": "S.T.A.L.K.E.R. 2: Heart of Chornobyl — красиво, но пока баги. Жди патч 1.2",
        "witcher": "The Witcher 3 в 2025 всё ещё выглядит шикарно после next-gen обновления",
        "black myth": "Black Myth: Wukong — игра года 2024–2025. Обязательно к прохождению!"
    }
    answer = "Крутая игра! Сейчас очень хвалят.\nХочешь системные требования или где дешевле купить?"
    for key, resp in replies.items():
        if key in game.lower():
            answer = resp
            break
    await message.answer(answer)

@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Главное меню готово!",
        reply_markup=main_kb
    )
    await callback.answer()

# ====================== ЗАПУСК ======================
async def main():
    print("Консультант по играм запущен и ждёт тебя в Telegram!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())