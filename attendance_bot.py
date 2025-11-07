import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = "8265053095:AAFiXyIv_Kjdkp7Zk9-FTk5ida6PSKux5mE"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

classes = {
    "7A": ["Boborahimov Bexruz", "Ali Vali", "Hasan Husan", "Fotima Zuhra", "Yoqib"],
    "7B": ["Sardor Olim", "Aziz Shahnoza", "Begzod", "Shohruh", "Farrux"],
    "7D": ["Muhammad", "Odil", "Rustam", "Alibek", "Shaxina", "Muhammadali"],
    "7V": ["Muhhammadrizo", "Abdullox", "Aziz", "Abdrashid", "Abdlaziz"],
    "7G": ["Xabibullox", "Isomiddin", "Sunnatilla", "Nurmuhammad", "Aziz"],
    "6A": ["Baxtiyorov Bexruz", "Sunnatilla", "Shaxina", "Zuhra", "Fotima"],
    "6B": ["Sardor", "Shahnoza", "Olim", "Hojiakbar", "Nuriddin"],
    "6D": ["Muhammadrizo", "Odilxo'ja", "Bilol", "Jalol", "Shirina", "Farzona"],
    "6V": ["Mirzoxon", "Bexruz", "Hojiakbar", "Abdullox", "Mubina"],
    "6G": ["Xabi", "Ismoil", "Yunus", "Asad", "Odil"]
}

attendance_data = {}  # {chat_id: {"class": "7A", "students": {...}}}


# 🎯 Start buyrug‘i — sinflar menyusi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("6A", callback_data="class_6A"),
         InlineKeyboardButton("6B", callback_data="class_6B")],
        [InlineKeyboardButton("6D", callback_data="class_6D"),
         InlineKeyboardButton("6V", callback_data="class_6V")],
        [InlineKeyboardButton("6G", callback_data="class_6G")],
        [InlineKeyboardButton("7A", callback_data="class_7A"),
         InlineKeyboardButton("7B", callback_data="class_7B")],
        [InlineKeyboardButton("7D", callback_data="class_7D"),
         InlineKeyboardButton("7V", callback_data="class_7V")],
        [InlineKeyboardButton("7G", callback_data="class_7G")]
    ]

    # Agar /start orqali kirgan bo‘lsa
    if update.message:
        await update.message.reply_text(
            "Xush kelibsiz Davomat botiga!\nQuyidagi sinflardan birini tanlang:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    # Agar callback orqali (ortga qaytish) bosilgan bo‘lsa
    elif update.callback_query:
        query = update.callback_query
        await query.edit_message_text(
            text="🏠 Bosh menyu:\nQuyidagi sinflardan birini tanlang:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# 🎓 Sinf tanlanganda
async def select_class(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id
    selected_class = query.data.replace("class_", "")

    attendance_data[chat_id] = {
        "class": selected_class,
        "students": {name: None for name in classes[selected_class]}
    }

    await show_student_list(query, chat_id)


# 👩‍🏫 O‘quvchilar ro‘yxatini ko‘rsatish
async def show_student_list(query, chat_id):
    user_data = attendance_data[chat_id]
    students = user_data["students"]

    keyboard = []
    for name, status in students.items():
        keyboard.append([
            InlineKeyboardButton(name, callback_data="noop"),
            InlineKeyboardButton("+", callback_data=f"present_{name}"),
            InlineKeyboardButton("-", callback_data=f"absent_{name}")
        ])

    keyboard.append([InlineKeyboardButton("Davomat tugadi ✅", callback_data="finish")])

    await query.edit_message_text(
        text=f"📋 {user_data['class']} sinfi davomati:\nIsm yonidagi + va - tugmalarni bosing:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ✅ Belgilash (+ yoki -)
async def mark_present(update: Update, context: ContextTypes.DEFAULT_TYPE, present=True):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id
    data = query.data

    user_data = attendance_data.get(chat_id)
    if not user_data:
        await query.edit_message_text("Avval sinfni tanlang: /start")
        return

    name = data.split("_", 1)[1]
    user_data["students"][name] = present

    await show_student_list(query, chat_id)


# 🏁 Davomat tugashi
async def finish_attendance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id

    user_data = attendance_data.get(chat_id)
    if not user_data:
        await query.edit_message_text("Avval sinfni tanlang: /start")
        return

    students = user_data["students"]
    present = [name for name, status in students.items() if status is True]
    absent = [name for name, status in students.items() if status is False]

    text = f"📅 {user_data['class']} sinfi davomati tugadi!\n\n"

    if present:
        text += "✅ Kelganlar:\n" + "\n".join(present) + "\n\n"
    else:
        text += "✅ Kelganlar: yo‘q\n\n"

    if absent:
        text += "❌ Kelmаganlar:\n" + "\n".join(absent)
    else:
        text += "❌ Kelmаganlar: yo‘q"

    # 🔙 Ortga qaytish tugmasi
    keyboard = [[InlineKeyboardButton("🔙 Ortga qaytish", callback_data="back_to_start")]]
    await query.edit_message_text(
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    del attendance_data[chat_id]


# ⬅️ Ortga qaytish
async def back_to_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await start(update, context)  # to‘g‘ri qaytish


# ⚙️ Botni ishga tushurish
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(select_class, pattern="^class_"))
    app.add_handler(CallbackQueryHandler(lambda u, c: mark_present(u, c, True), pattern="^present_"))
    app.add_handler(CallbackQueryHandler(lambda u, c: mark_present(u, c, False), pattern="^absent_"))
    app.add_handler(CallbackQueryHandler(finish_attendance, pattern="^finish$"))
    app.add_handler(CallbackQueryHandler(back_to_start, pattern="^back_to_start$"))
    app.add_handler(CallbackQueryHandler(lambda u, c: None, pattern="^noop$"))

    print("✅ Bot ishga tushmoqda...")
    app.run_polling()


if __name__ == "__main__":
    main()
