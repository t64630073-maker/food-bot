from getpass import getpass
from telegram import InlineKeyboardButton as Btn, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

MENU = {"Burger": 80, "Pizza": 150, "Coke": 40}

def keyboard():
    rows = [[Btn(f"{n} ₹{p}", callback_data=n)] for n, p in MENU.items()]
    rows.append([Btn("🛒 Cart dekho", callback_data="cart")])
    return InlineKeyboardMarkup(rows)

async def start(update, context):
    await update.message.reply_text("Menu 👇", reply_markup=keyboard())

async def click(update, context):
    q = update.callback_query
    cart = context.user_data.setdefault("cart", [])
    if q.data == "cart":
        await q.answer()
        text = "\n".join(f"{n} ₹{MENU[n]}" for n in cart)
        total = sum(MENU[n] for n in cart)
        await q.message.reply_text(f"{text}\nTotal: ₹{total}" if cart else "Cart khaali hai")
    else:
        cart.append(q.data)
        await q.answer(f"{q.data} add ho gaya ✅")

app = Application.builder().token(getpass("Paste bot token: ")).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(click))
print("Bot chal raha hai")
app.run_polling()
