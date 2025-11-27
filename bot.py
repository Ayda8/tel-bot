import telebot
from telebot import types
import requests
from bs4 import BeautifulSoup
import time

BOT_TOKEN = ""
bot = telebot.TeleBot(BOT_TOKEN)


def get_digikala_price(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        price_tag = soup.find("meta", {"itemprop": "price"})
        if price_tag and price_tag.get("content"):
            return int(price_tag["content"])
        else:
            return "قیمت یافت نشد"
    except Exception as e:
        return f"خطا: {e}"


def get_technolife_price(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        price_tag = soup.find("span", {"class": "price"})
        if price_tag:
            price_text = price_tag.get_text().replace(",", "").replace("تومان", "").strip()
            return int(price_text)
        else:
            return "قیمت یافت نشد"
    except Exception as e:
        return f"خطا: {e}"


def format_prices(prices: list):
    sorted_list = sorted(prices, key=lambda x: x["price"] if isinstance(x["price"], int) else 10**12)
    message = "📱 **نتایج مقایسه قیمت‌ها:**\n\n"
    medals = ["🥇", "🥈", "🥉"]
    for i, item in enumerate(sorted_list):
        emoji = medals[i] if i < 3 else "▫"
        message += f"{emoji} **{item['shop']}**\n"
        message += f"💰 قیمت: `{item['price']}` تومان\n"
        message += f"🎨 رنگ: {item['color']}\n"
        message += f"📦 موجودی: {item['availability']}\n"
        message += f"🔗 [لینک محصول]({item['link']})\n"
        message += "——————————————\n\n"
    return message


@bot.message_handler(commands=["start"])
def start_command(message):
    text = (
        "سلام 👋\n"
        "به ربات **مقایسه قیمت موبایل** خوش اومدی!\n\n"
        "مدل گوشی رو بفرست تا قیمت‌ها رو از چند فروشگاه برات بیارم 📱🔥\n"
        "برای راهنما: /help"
    )
    bot.reply_to(message, text, parse_mode="Markdown")


@bot.message_handler(commands=["help"])
def help_command(message):
    txt = (
        "📘 **راهنمای استفاده از ربات**\n\n"
        "🔹 فقط کافیه مدل گوشی رو بفرستی:  \n"
        "مثال: `Samsung A56 256GB`\n\n"
        "🔹 دستورات:\n"
        "• /start — شروع مجدد  \n"
        "• /help — راهنما\n\n"
        "🔹 سایت‌های پشتیبانی‌شده:\n"
        "• دیجی‌کالا\n"
        "• تکنولایف"
    )
    bot.reply_to(message, txt, parse_mode="Markdown")


@bot.message_handler(func=lambda msg: True)
def handle_message(message):
    user_input = message.text.strip()
    processing = bot.reply_to(message, "⏳ در حال جستجو... لطفاً صبر کنید.")

    try:
        time.sleep(1.5)

        sample = [
            {
                "shop": "دیجی‌کالا",
                "price": get_digikala_price("لینک_محصول_دیجی‌کالا"),
                "color": "مشکی",
                "availability": "موجود",
                "link": "لینک_محصول_دیجی‌کالا"
            },
            {
                "shop": "تکنولایف",
                "price": get_technolife_price("لینک_محصول_تکنولایف"),
                "color": "سفید",
                "availability": "موجود",
                "link": "لینک_محصول_تکنولایف"
            }
        ]

        result = format_prices(sample)

        bot.edit_message_text(
            result,
            processing.chat.id,
            processing.message_id,
            parse_mode="Markdown",
            disable_web_page_preview=True
        )

        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔄 بروزرسانی", callback_data=f"refresh_{user_input.replace(' ', '_')}"))
        markup.add(types.InlineKeyboardButton("🎨 انتخاب رنگ", callback_data="filter_color"))

        bot.send_message(message.chat.id, "گزینه‌های بیشتر:", reply_markup=markup)

    except Exception as e:
        bot.edit_message_text(f"❌ خطا: {e}", processing.chat.id, processing.message_id)



@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    data = call.data

    if data.startswith("refresh_"):
        bot.answer_callback_query(call.id, "در حال بروزرسانی...")
        bot.send_message(call.message.chat.id, "🔄 قیمت‌ها بروزرسانی می‌شوند...")

    elif data == "filter_color":
        colors = ["⚫ مشکی", "⚪ سفید", "🔵 آبی", "🟢 سبز"]
        markup = types.InlineKeyboardMarkup()
        for c in colors:
            markup.add(types.InlineKeyboardButton(c, callback_data=f"color_{c.replace(' ', '_')}"))
        bot.send_message(call.message.chat.id, "🎨 لطفاً رنگ موردنظر را انتخاب کنید:", reply_markup=markup)


if __name__ == "__main__":
    print("🤖 Bot is running...")
    bot.polling(none_stop=True)
