from telegram import Update
from telegram.ext import Application, MessageHandler, filters

TOKEN = "8458078651:AAHvKnCW3OxhQS_BB7T7SwSe0QCLxOsWdWs"

async def handler(update: Update, context):
    print("Chat ID:", update.effective_chat.id)

app = Application.builder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.ALL, handler))

print("Now send a message in the group where the bot is added...")
app.run_polling()
