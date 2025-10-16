import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import time
import datetime
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8477441537:AAHPSsgAtdHmWXIle9BjZYopi7f26PLzdw0"

user_data = {}
count = 0
# Глобальная переменная для контроля отправки
stop_sending = False

def my_function():
    global count
    count += 1

def sendemail(senderemail, senderpassword, recipientemail, subject, messagetext):
    try:
        # Проверяем флаг остановки перед каждой отправкой
        if stop_sending:
            return False
            
        # Используем Gmail SMTP сервер
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(senderemail, senderpassword)

        message = MIMEMultipart()
        message['From'] = senderemail
        message['To'] = recipientemail
        message['Subject'] = subject

        body = messagetext
        message.attach(MIMEText(body, 'plain'))

        server.send_message(message)
        now = datetime.datetime.now()
        print(now.strftime("%H:%M:%S"))
        my_function()
        print(f"Письмо от {senderemail} успешно отправлено на {recipientemail}\n Всего Отправлено", count, "сообщений")

        server.quit()
        return True
    except Exception as e:
        print(f"Ошибка при отправке письма: {str(e)}")
        return False

senders = [ 
    ("larionovdmitriy310@gmail.com", "fqmo kfsw mfqj euzo"),
    ("petrovandrey1999kk@gmail.com", "ents exsv buxt wtsp"),
    # Добавьте свои Gmail аккаунты здесь
]

recipients = [
    "maxlavrentiev12345@gmail.com", 
]

messages = [
    "Hello, I want to complain about the user \"{username}\", the fact is that he uses the virtual number \"{phone_number}\", and also deals with deanonymization of personality and swatting, which violates the rules of your platform! I ask you to block this person for violating the rules of the Messenger!!!",
    "Здравствуйте, хочу пожаловаться на пользователя \"{username}\" , дело в том, что он использует виртуальный номер \"{phone_number}\", а также занимается деанонимизацией личности и прихлопыванием, что нарушает правила вашей платформы! Прошу заблокировать этого человека за нарушение правил Мессенджера!",
    "Hello, I want to complain about the user \"{username}\", the fact is that he uses the virtual number \"{phone_number}\", and also deals with deanonymization of personality and swatting, which violates the rules of your platform!I ask you to block this person for violating the rules of the Messenger!!! BAN HIM! His terrorist Channel: \"{tgk_text}\"",
    "Здравствуйте, хочу пожаловаться на пользователя \"{username}\" , дело в том, что он использует виртуальный номер \"{phone_number}\", а также занимается деанонимизацией личности и прихлопыванием, лжеминированием, занимается терроризмом, что нарушает правила вашей платформы! Прошу заблокировать этого человека за нарушение правил Мессенджера!!! Его канал с нпрушениями: \"{tgk_text}\"",
    "hello,help me, I want to complain about a user who clearly violates the telegram rules, his account \"{username}\" this user uses a virtual number, threatens with false feminization and deanonymization and throws elements of child abuse into chats, please take action!",
]

subjects = [
    "Report for User",
    "Reporting",
    "Help pls",
    "Report User",
    "Report",
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    global stop_sending
    stop_sending = False  # Сбрасываем флаг остановки при новом старте
    
    await update.message.reply_text("Привет")
    await update.message.reply_text(
        "Я бот для отправки жалоб. Пожалуйста, введите данные в следующем порядке:\n\n"
        "1. Юзернейм\n"
        "2. Номер телефона\n"
        "3. Ссылку на канал/группу\n\n"
        "Чтобы остановить отправку, напишите /shutup"
    )
    # Сбрасываем состояние пользователя
    user_id = update.effective_user.id
    user_data[user_id] = {"step": 1}

async def shutup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /shutup для остановки отправки"""
    global stop_sending
    stop_sending = True
    await update.message.reply_text("⏹️ Отправка жалоб остановлена!")
    print("Пользователь остановил отправку жалоб")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    user_id = update.effective_user.id
    text = update.message.text
    
    # Если пользователь не начал диалог с /start
    if user_id not in user_data:
        await update.message.reply_text("Пожалуйста, сначала введите /start")
        return
    
    current_step = user_data[user_id]["step"]
    
    if current_step == 1:
        # Получаем юзернейм
        user_data[user_id]["username"] = text
        user_data[user_id]["step"] = 2
        await update.message.reply_text("Теперь введите номер:")
    
    elif current_step == 2:
        # Получаем номер
        user_data[user_id]["phone_number"] = text
        user_data[user_id]["step"] = 3
        await update.message.reply_text("Теперь введите тгк с нарушениями:")
    
    elif current_step == 3:
        # Получаем канал и начинаем отправку
        user_data[user_id]["tgk_text"] = text
        
        await update.message.reply_text(
            f"Настройки жалобы:\n"
            f"Юзернейм: {user_data[user_id]['username']}\n"
            f"Номер: {user_data[user_id]['phone_number']}\n"
            f"Канал: {user_data[user_id]['tgk_text']}\n\n"
            f"Начинаю отправку жалоб...\n"
            f"Чтобы остановить отправку, напишите /shutup"
        )
        
        await send_complaints(update, user_data[user_id])
        
        # Сбрасываем состояние пользователя
        del user_data[user_id]

async def send_complaints(update: Update, user_info):
    """Функция отправки жалоб"""
    global count, stop_sending
    
    username = user_info["username"]
    phone_number = user_info["phone_number"]
    tgk_text = user_info["tgk_text"]
    
    total_sent = 0
    
    for senderemail, senderpassword in senders:
        for recipientemail in recipients:
            # Проверяем флаг остановки перед каждой отправкой
            if stop_sending:
                await update.message.reply_text(f"🚫 Отправка прервана! Успешно отправлено писем: {total_sent}")
                stop_sending = False  # Сбрасываем флаг
                return
                
            subject = random.choice(subjects)
            # Заменяем плейсхолдеры в сообщениях
            messagetext = random.choice(messages).format(
                username=username,
                phone_number=phone_number,
                tgk_text=tgk_text
            )
            
            success = sendemail(senderemail, senderpassword, recipientemail, subject, messagetext)
            if success:
                total_sent += 1
            
            time.sleep(2)  # Задержка между отправками
    
    await update.message.reply_text(f"✅ Отправка завершена! Всего отправлено писем: {total_sent}")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    print(f"Ошибка: {context.error}")
    if update and update.message:
        await update.message.reply_text("Произошла ошибка. Попробуйте снова.")

def main():
    """Основная функция"""
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("shutup", shutup))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Добавляем обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    print("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()