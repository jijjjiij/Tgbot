import telebot
import g4f
import random
from collections import defaultdict

# ====== НАСТРОЙКИ ======
TOKEN = "8588489953:AAG5KXkn-xYmIRGAVfcbsYYaL0QKukHCZnQ"  # вставь свой токен
bot = telebot.TeleBot(TOKEN)

# ====== ПАМЯТЬ ======
users = {}                # user_id -> name
message_count = defaultdict(int)
duels = defaultdict(int)
shiza_mode = False        # шиза режим

# ====== AI ======
def ai_answer(text, shiza=False):
    if shiza:
        system_prompt = (
            "Ты в режиме шизы. Отвечай странно, абсурдно, смешно, "
            "как разум воды, паспорта и судьбы. "
            "Но без оскорблений и жести."
        )
    else:
        system_prompt = (
            "Ты остроумный бот, который подкалывает по-доброму, "
            "говорит уверенно и смешно."
        )
    try:
        response = g4f.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ]
        )
        return response
    except:
        return "Мозги зависли…"

# ====== КОМАНДА "КТО" ======
def who_question(text):
    if not users:
        return "Пока никто не попал под прицел 🤷"
    target_id = random.choice(list(users.keys()))
    target_name = users[target_id]
    if "любит" in text:
        return f"💘 Конечно {target_name} любит это, даже отрицать не стоит 😏"
    if "с кем" in text:
        partner_id = random.choice(list(users.keys()))
        partner_name = users[partner_id]
        return f"🤝 {target_name} сегодня тусуется с {partner_name}"
    return f"❓ Сложный вопрос… но думаю, это {target_name}"

# ====== ОБРАБОТЧИК СООБЩЕНИЙ ======
@bot.message_handler(content_types=["text"])
def handler(msg):
    global shiza_mode

    if msg.from_user.is_bot:
        return

    user_id = msg.from_user.id
    name = msg.from_user.first_name
    text = msg.text.lower()

    users[user_id] = name
    message_count[user_id] += 1

    # ==== управление шизой ====
    if text == "шиза вкл":
        shiza_mode = True
        bot.reply_to(msg, "🤯 ШИЗА АКТИВИРОВАНА. Реальность покинула чат.")
        return

    if text == "шиза выкл":
        shiza_mode = False
        bot.reply_to(msg, "🧠 Шиза выключена. Я снова адекватный (вроде).")
        return

    # ==== команда кто ====
    if text.startswith("кто"):
        answer = who_question(text)
        if shiza_mode:
            # забавный шиза-эффект: переворачиваем текст
            answer = f"🌀 Шиза ответ: {answer[::-1]}"
        bot.reply_to(msg, answer)
        return

    # ==== AI ответ ====
    reply = ai_answer(text, shiza=shiza_mode)
    bot.reply_to(msg, reply)

# ====== СТАРТ ======
print("🤡 Бот с шизой и 'кто' запущен")
bot.infinity_polling()
