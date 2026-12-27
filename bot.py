import json
from getpass import getpass
from telegram import InlineKeyboardButton as Btn, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters

URL = "https://t64630073-maker.github.io/food-bot/"
MENU = {"Burger": 80, "Pizza": 150, "Coke": 40}

def bill(cart):
    lines = "\n".join(f"{n} ₹{MENU[n]}" for n in cart)
    return f"{lines}\nTotal: ₹{sum(MENU[n] for n in cart)}"

async def start(update, context):
    kb = ReplyKeyboardMarkup([[KeyboardButton("🍔 Menu kholo", web_app=WebAppInfo(URL))]], resize_keyboard=True)
    await update.message.reply_text("Neeche button dabao 👇", reply_markup=kb)

async def my_id(update, context):
    await update.message.reply_text(str(update.effective_chat.id))

async def web_order(update, context):
    order = json.loads(update.message.web_app_data.data)
    cart = [n for n, q in order.items() if n in MENU for _ in range(min(int(q), 20))]
    if cart:
        context.user_data.update(cart=cart, ask=True)
        await update.message.reply_text(bill(cart) + "\nApna pura address bhejo 🏠")

async def address(update, context):
    data = context.user_data
    if not data.pop("ask", False):
        await update.message.reply_text("Menu ke liye /start bhejo")
        return
    data["address"] = update.message.text
    kb = InlineKeyboardMarkup([[Btn("✅ Confirm", callback_data="confirm")]])
    await update.message.reply_text(f"{bill(data['cart'])}\nAddress: {data['address']}", reply_markup=kb)

async def confirm(update, context):
    q = update.callback_query
    await q.answer()
    cart = context.user_data.get("cart")
    if q.data != "confirm" or not cart:
        return
    text = f"NAYA ORDER\n{q.from_user.full_name}\n{context.user_data['address']}\n{bill(cart)}"
    print(text)
    if OWNER:
        await context.bot.send_message(OWNER, text)
    cart.clear()
    await q.message.reply_text("Order confirm ho gaya 🎉 (Cash on delivery)")

OWNER = int(input("Owner ID (nahi pata to 0): "))
app = Application.builder().token(getpass("Paste bot token: ")).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("id", my_id))
app.add_handler(CallbackQueryHandler(confirm))
app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_order))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, address))
print("Bot chal raha hai")
app.run_polling()
