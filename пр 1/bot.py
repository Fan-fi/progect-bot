import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import config
import database

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Создаем базу данных при запуске
database.create_database()

# Создаем клавиатуры
def main_menu():
    keyboard = [
        ["🎮 По жанру", "💰 По цене"],
        ["🎯 По сложности", "🎲 Случайная игра"],
        ["📊 Моя статистика", "❓ Помощь"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def genre_menu():
    genres = database.get_all_genres()
    keyboard = []
    
    # Разбиваем по 3 в ряд
    for i in range(0, len(genres), 3):
        row = genres[i:i+3]
        keyboard.append(row)
    
    keyboard.append(["⬅️ Назад"])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def price_menu():
    keyboard = [
        ["🎁 Бесплатные", "💵 До 20$"],
        ["💰 До 40$", "💎 До 60$"],
        ["💸 Любая цена", "⬅️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def difficulty_menu():
    keyboard = [
        ["😊 Легкая", "😐 Средняя"],
        ["😰 Сложная", "💀 Очень сложная"],
        ["🎮 Любая", "⬅️ Назад"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# Обработчики
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Регистрируем пользователя в таблице users
    database.register_user(user.id, user.username, user.first_name)
    
    await update.message.reply_text(
        f"🎮 Привет, {user.first_name}!\n"
        f"В моей базе: 50+ игр в 15 жанрах\n"
        f"Используй кнопки для поиска:",
        reply_markup=main_menu()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """🎮 Game Finder Bot - помощь

База данных содержит 3 таблицы:
1. 📊 games - 50+ игр с ценами и характеристиками
2. 🎭 genres - 15 жанров игр
3. 👤 users - история поиска игроков

Как искать:
• 🎮 По жанру - выбери тип игры
• 💰 По цене - найду по бюджету
• 🎯 По сложности - от легких до хардкорных
• 🎲 Случайная игра - рандомная рекомендация
• 📊 Моя статистика - твоя активность

Пример: Выбери "🎮 По жанру" → "Шутер"
    """
    await update.message.reply_text(help_text, reply_markup=main_menu())

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику пользователя"""
    user = update.effective_user
    stats = database.get_user_stats(user.id)
    
    if stats:
        username = stats[3] if stats[3] else "Не указано"
        searches = stats[5] if stats[5] else 0
        last_search = stats[4] if stats[4] else "Еще не было"
        
        message = f"""
📊 Твоя статистика:

👤 Имя: {username}
🔍 Поисков: {searches}
📝 Последний поиск: {last_search}

🎮 Доступно в базе:
• 50+ игр
• 15 жанров
• Цены от 0$ до 60$
        """
    else:
        message = "Статистика не найдена. Начни поиск!"
    
    await update.message.reply_text(message, reply_markup=main_menu())

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user = update.effective_user
    
    # Главное меню
    if text == "🎮 По жанру":
        await update.message.reply_text("Выбери жанр:", reply_markup=genre_menu())
    
    elif text == "💰 По цене":
        await update.message.reply_text("Выбери бюджет:", reply_markup=price_menu())
    
    elif text == "🎯 По сложности":
        await update.message.reply_text("Выбери сложность:", reply_markup=difficulty_menu())
    
    elif text == "🎲 Случайная игра":
        game = database.get_random_game()
        if game:
            database.update_user_search(user.id, "Случайная игра")
            await send_game_info(update, game)
        else:
            await update.message.reply_text("Игр не найдено 😔")
    
    elif text == "📊 Моя статистика":
        await stats_command(update, context)
    
    elif text == "❓ Помощь":
        await help_command(update, context)
    
    elif text == "⬅️ Назад":
        await update.message.reply_text("Главное меню:", reply_markup=main_menu())
    
    # Обработка цены
    elif text in ["🎁 Бесплатные", "💵 До 20$", "💰 До 40$", "💎 До 60$", "💸 Любая цена"]:
        price_map = {
            "🎁 Бесплатные": 0,
            "💵 До 20$": 20,
            "💰 До 40$": 40,
            "💎 До 60$": 60,
            "💸 Любая цена": 9999
        }
        
        max_price = price_map[text]
        games = database.get_games_by_price(max_price)
        database.update_user_search(user.id, f"По цене: {text}")
        
        title = f"💰 {text}:" if text != "💸 Любая цена" else "💸 Все игры:"
        await send_games_list(update, games, title)
    
    # Обработка сложности
    elif text in ["😊 Легкая", "😐 Средняя", "😰 Сложная", "💀 Очень сложная", "🎮 Любая"]:
        diff_map = {
            "😊 Легкая": "Легкая",
            "😐 Средняя": "Средняя",
            "😰 Сложная": "Сложная",
            "💀 Очень сложная": "Очень сложная"
        }
        
        if text == "🎮 Любая":
            games = database.search_games()
            title = "🎮 Игры любой сложности:"
        else:
            difficulty = diff_map[text]
            games = database.search_games(difficulty=difficulty)
            title = f"🎯 Игры сложности '{difficulty}':"
        
        database.update_user_search(user.id, f"По сложности: {text}")
        await send_games_list(update, games, title)
    
    # Обработка жанра
    elif text in database.get_all_genres():
        games = database.get_games_by_genre(text)
        database.update_user_search(user.id, f"По жанру: {text}")
        
        await send_games_list(update, games, f"🎭 {text}:")
    
    else:
        await update.message.reply_text(
            "Не понимаю команду 😕\nИспользуй кнопки меню",
            reply_markup=main_menu()
        )

async def send_game_info(update, game):
    """Отправить информацию об игре"""
    # Структура game: (id, name, price, genre_id, playtime, difficulty, genre_name)
    game_id, name, price, genre_id, playtime, difficulty, genre_name = game
    
    price_text = "🎁 Бесплатно" if price == 0 else f"💰 {price}$"
    
    message = f"""🎮 {name}
{price_text}

📊 Информация:
• 🎭 Жанр: {genre_name}
• ⏱️ Время: {playtime} часов
• 🎯 Сложность: {difficulty}

💡 Совет: Эта игра подойдет для {'расслабленной' if difficulty == 'Легкая' else 'интересной'} игры!"""
    
    await update.message.reply_text(message, reply_markup=main_menu())

async def send_games_list(update, games, title):
    """Отправить список игр"""
    if not games:
        await update.message.reply_text(
            "😔 Игр не найдено\nПопробуй другие критерии",
            reply_markup=main_menu()
        )
        return
    
    message = f"{title}\n"
    message += f"Найдено: {len(games)} игр\n\n"
    
    for i, game in enumerate(games[:10], 1):
        # game: (id, name, price, genre_id, playtime, difficulty, genre_name)
        name = game[1]
        price = game[2]
        genre = game[6]
        playtime = game[4]
        difficulty = game[5]
        
        price_text = "Бесплатно" if price == 0 else f"{price}$"
        
        message += f"{i}. {name}\n"
        message += f"   {price_text} | {genre} | {playtime}ч | {difficulty}\n\n"
    
    if len(games) > 10:
        message += f"...и еще {len(games) - 10} игр"
    
    await update.message.reply_text(message, reply_markup=main_menu())

def main():
    """Запуск бота"""
    app = Application.builder().token(config.BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("=" * 50)
    print("🎮 Бот запущен!")
    print("📊 База данных: 3 таблицы (games, genres, users)")
    print("🎭 Жанров: 15")
    print("🎮 Игр: 50+")
    print("=" * 50)
    
    app.run_polling()

if __name__ == '__main__':
    main()