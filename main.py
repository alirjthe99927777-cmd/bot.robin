import telebot
from telebot import types

import os
BOT_TOKEN = os.getenv("TOKEN")
CHANNEL_USERNAME = "@vpn_sts"

ADMIN1_ID = 6407004273
ADMIN2_ID = 5065816288   # بعداً آیدی عددی ادمین دوم رو بذار

bot = telebot.TeleBot(BOT_TOKEN)

users = set()          # ذخیره کاربران
user_map = {}          # پیام فوروارد شده → کاربر
reply_target = {}      # ادمین → کاربری که باید جواب بگیره

# دکمه‌های منوی اصلی
BTN_BUY    = "🌐 خرید"
BTN_RULES  = "🗞 مشاهده قوانین"
BTN_TICKET = "🎫 بخش تیکت"
BTN_HELP   = "❓ راهنما"


# -------------------------
# چک عضویت
# -------------------------
def is_member(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False


def send_join_message(chat_id):
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("عضو کانال شو 🔗", url=f"https://t.me/{CHANNEL_USERNAME[1:]}"),
        types.InlineKeyboardButton("تأیید عضویت ✅", callback_data="check_join")
    )
    bot.send_message(chat_id, "برای استفاده از ربات باید عضو کانال بشی:", reply_markup=kb)


def send_main_menu(chat_id):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(BTN_BUY)
    kb.add(BTN_RULES, BTN_TICKET)
    kb.add(BTN_HELP)
    bot.send_message(chat_id, "👇👇از منو یکی رو انتخاب کن و بزن بریم👇👇", reply_markup=kb)


# -------------------------
# /start
# -------------------------
@bot.message_handler(commands=['start'])
def start_cmd(message):
    uid = message.from_user.id
    uname = message.from_user.username or "بدون یوزرنیم"

    users.add(uid)

    # اعلام به ادمین‌ها
    for admin_id in [ADMIN1_ID, ADMIN2_ID]:
        if admin_id and admin_id != 0:
            bot.send_message(
                admin_id,
                f"🔔 کاربر جدید ربات را استارت کرد\n\n"
                f"👤 یوزرنیم: @{uname}\n"
                f"🆔 آیدی: {uid}"
            )

    bot.send_message(uid,
"👋 به ربات sts robin خوش اومدی!\n\n"
"اینجا خیلی راحت و سریع می‌تونی سرویس مورد نظرت رو بگیری و وصل شی 🚀\n\n"
"🔹 خرید و تمدید پنل\n"
"🔹 دیدن پلن‌ها و لوکیشن‌ها\n"
"🔹 گرفتن لینک ساب و اتصال راحت\n"
"🔹 پیام دادن به پشتیبانی از طریق تیکت\n\n"
"ما اینجاییم که یه اتصال سریع، پایدار و بی‌دردسر برات بسازیم 🌍✨\n\n"
)

    if not is_member(uid):
        send_join_message(uid)
    else:
        send_main_menu(uid)


# -------------------------
# پیام همگانی
# -------------------------
@bot.message_handler(commands=['bc'])
def broadcast_start(message):
    uid = message.from_user.id

    if uid not in [ADMIN1_ID, ADMIN2_ID]:
        return

    bot.send_message(uid, "پیامت رو بفرست تا برای همه کاربران ارسال کنم:")
    reply_target[uid] = "broadcast"


# -------------------------
# هندلر کلی پیام‌ها
# -------------------------
@bot.message_handler(content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'sticker'])
def handle_all(message):
    uid = message.from_user.id

    # اگر کاربر عضو نیست
    if uid not in [ADMIN1_ID, ADMIN2_ID] and not is_member(uid):
        send_join_message(uid)
        return

    # -------------------------
    # پیام همگانی
    # -------------------------
    if uid in reply_target and reply_target[uid] == "broadcast":
        for user in users:
            try:
                bot.send_message(user, message.text)
            except:
                pass

        bot.send_message(uid, "پیام همگانی ارسال شد ✅")
        del reply_target[uid]
        return

    # -------------------------
    # اگر پیام عکس بود
    # -------------------------
    if message.content_type == "photo" and uid not in [ADMIN1_ID, ADMIN2_ID]:
        bot.send_message(uid, "منتظر تایید پرداخت شما هستیم🛂\n"
"بعد از تایید کانفینگ ارسال خواهد شد\n\n"
"راهنما: کانفینگ را کپی و در برنامه V2rey یا Hiddify پیست کنید🧐\n\n"
"در V2rey : روی گزینه \n"
"Import config from Clipboard\n"
"کلیک کنید تا کانفینگ به صورت خودکار اضافه شود 🌐🌐\n\n"
"در Hiddify : روی گزینه + در بالا صفحه کلیک کرده و گزینه\n"
"Add from Clipboard\n"
"را انتخاب کنید 🌐🌐\n\n"
"♦️♦️♦️به امید آزادی♦️♦️♦️"
)
        forward_to_admins(message)
        return

    # -------------------------
    # پیام از کاربر عادی
    # -------------------------
    if uid not in [ADMIN1_ID, ADMIN2_ID]:

        if message.content_type == "text":
            txt = message.text

            if txt == BTN_BUY:
                show_buy_menu(uid)
                return

            if txt == BTN_RULES:
                bot.send_message(uid,
"🗞 قوانین و مقررات vpn_sts\n\n"
"1️⃣ اشتراک‌گذاری سرویس‌های خریداری‌شده به هر شکل (اعم از پیام متنی، تصویر یا هر روش دیگر) ممنوع می‌باشد.\n\n"
"2️⃣ در صورت بروز اختلال یا مشکلات ناشی از اینترنت و اپراتورهای ارائه‌دهنده، مجموعه vpn_sts مسئولیتی بر عهده نخواهد داشت.\n\n"
"3️⃣ در شرایطی که اینترنت شما دچار قطعی یا ناپایداری باشد، تضمینی بابت سرعت و کیفیت سرویس ارائه نخواهد شد.\n\n"
"4️⃣ در صورت بی‌احترامی یا عدم رعایت ادب در ارتباط با پشتیبانی، امکان ادامه ارائه خدمات و راهنمایی وجود نخواهد داشت.\n\n"
"🐾 رعایت این قوانین، تجربه‌ای بهتر و رضایت‌بخش‌تر از خدمات vpn_sts برای شما به همراه خواهد داشت.\n\n"
"@vpn_sts\n"
"@sts_x_Rj_bot  |  powered by robin"
)
                return

            if txt == BTN_TICKET:
               bot.send_message(uid,
"بخش تیکت 🎫\n\n"
"برای ارتباط با پشتیبانی، لطفاً پیام خود را در همین بخش ارسال کنید.\n"
"تیم پشتیبانی در اسرع وقت پاسخگوی شما خواهد بود 🙏"
)
                # ادامه پیام‌ها فوروارد می‌شن

            if txt == BTN_HELP:
               bot.send_message(uid,
"📘 راهنمای اتصال VLESS / VMESS\n\n"
"بعد از خرید، لینک کانفیگ برای شما ارسال می‌شود. لینک را کپی کرده و وارد یکی از برنامه‌های "
"V2Box / Happ / Hiddify / V2Ray شوید. سپس از بخش Profiles یا Config گزینه Import یا علامت + "
"را انتخاب کرده و از طریق Import from Clipboard لینک را ایمپورت کنید.\n\n"
"بعد از اضافه شدن کانفیگ، آن را انتخاب کرده و روی Connect بزنید تا متصل شوید 🚀\n\n"
"✅ پیشنهاد می‌شود برای اتصال پایدارتر و باگ کمتر، ترجیحاً از V2Box یا Happ استفاده کنید.\n\n"
"در صورت بروز مشکل، از بخش تیکت با پشتیبانی در ارتباط باشید 🙏"
)
               return

        forward_to_admins(message)

    else:
        # -------------------------
        # پیام از ادمین
        # -------------------------
        if uid in reply_target:

            # پاسخ به کاربر
            if reply_target[uid] != "broadcast":
                target_user = reply_target[uid]

                if message.content_type == "text":
                    bot.send_message(target_user, message.text)
                else:
                    bot.send_message(target_user, "ادمین یک پیام غیرمتنی ارسال کرد.")

                del reply_target[uid]
                return


# -------------------------
# فوروارد پیام به ادمین‌ها
# -------------------------
def forward_to_admins(message):
    for admin_id in [ADMIN1_ID, ADMIN2_ID]:
        if admin_id and admin_id != 0:
            fwd = bot.forward_message(admin_id, message.chat.id, message.message_id)
            user_map[fwd.message_id] = message.chat.id

            kb = types.InlineKeyboardMarkup()
            kb.add(types.InlineKeyboardButton("پاسخ دادن", callback_data=f"reply_{fwd.message_id}"))

            uname = message.from_user.username or "بدون یوزرنیم"
            bot.send_message(admin_id, f"پیام از @{uname}", reply_markup=kb)


# -------------------------
# کال‌بک‌ها
# -------------------------
@bot.callback_query_handler(func=lambda call: True)
def callbacks(call):
    data = call.data
    uid = call.from_user.id

    # تأیید عضویت
    if data == "check_join":
        if is_member(uid):
            bot.answer_callback_query(call.id, "عضویت تأیید شد ✅")
            send_main_menu(uid)
        else:
            bot.answer_callback_query(call.id, "هنوز عضو کانال نشدی ❌", show_alert=True)
            send_join_message(uid)

    # پاسخ دادن
    elif data.startswith("reply_"):
        fwd_msg_id = int(data.split("_")[1])

        if fwd_msg_id in user_map:
            target_user = user_map[fwd_msg_id]
            reply_target[uid] = target_user
            bot.answer_callback_query(call.id)
            bot.send_message(uid, "پیامت رو بفرست تا برای کاربر ارسال کنم:")

    # خرید
    elif data == "buy_10":
        bot.answer_callback_query(call.id)
        bot.send_message(uid,
"💳 پرداخت و فعال‌سازی سرویس\n\n"
"لطفاً مبلغ ۴۰٬۰۰۰ تومان را به شماره کارت زیر واریز نمایید:\n\n"
"6219 8614 0909 6236\n"
"👤 زهره ملک‌نسب اردکانی\n\n"
"پس از واریز، رسید پرداخت را ارسال کنید تا سرویس شما سریعاً فعال شود ⚡\n\n"
"⸻\n\n"
"📦 مشخصات پلن:\n\n"
"🔹 حجم: ۱۰ گیگابایت\n"
"🔹 کاربر: نامحدود 👥\n"
"🔹 پلتفرم: VLESS / VMESS ⚙️\n"
"🔹 اتصال پرسرعت و پایدار 🚀\n\n"
"⸻\n\n"
"🌍 لوکیشن‌های قابل انتخاب:\n\n"
"🇹🇭 تایلند\n"
"🇭🇰 هنگ‌کنگ\n"
"🇺🇸 آمریکا\n"
"🇩🇪 آلمان\n"
"🇸🇬 سنگاپور\n"
"🇯🇵 ژاپن\n"
"🇰🇷 کره\n"
"🇲🇾 مالزی\n"
"🇬🇧 انگلیس\n\n"
)

    elif data == "buy_50":
        bot.answer_callback_query(call.id)
        bot.send_message(uid,
"💳 پرداخت و فعال‌سازی سرویس\n\n"
"لطفاً مبلغ ۹۰٬۰۰۰ تومان را به شماره کارت زیر واریز نمایید:\n\n"
"6219 8614 0909 6236\n"
"👤 زهره ملک‌نسب اردکانی\n\n"
"پس از واریز، رسید پرداخت را ارسال کنید تا سرویس شما در سریع‌ترین زمان فعال شود ⚡\n\n"
"⸻\n\n"
"📦 مشخصات پلن:\n\n"
"🔹 حجم: ۵۰ گیگابایت\n"
"🔹 کاربر: نامحدود 👥\n"
"🔹 پلتفرم: VLESS / VMESS ⚙️\n"
"🔹 اتصال پرسرعت و پایدار 🚀\n\n"
"⸻\n\n"
"🌍 لوکیشن‌های قابل انتخاب:\n\n"
"🇹🇭 تایلند\n"
"🇭🇰 هنگ‌کنگ\n"
"🇺🇸 آمریکا\n"
"🇩🇪 آلمان\n"
"🇸🇬 سنگاپور\n"
"🇯🇵 ژاپن\n"
"🇰🇷 کره\n"
"🇲🇾 مالزی\n"
"🇬🇧 انگلیس\n\n"
)

# -------------------------
# منوی خرید
# -------------------------
def show_buy_menu(chat_id):
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("📡کاربر نامحدود10 گیگ📡", callback_data="buy_10"),
        types.InlineKeyboardButton("📡کابر نامحدود50 گیگ📡", callback_data="buy_50"),
    )
    bot.send_message(chat_id, "📦 حجم مورد نظر خود را با دقت انتخاب کنید:\n"
"لطفاً قبل از ثبت نهایی، پلن و حجم انتخابی خود را به‌درستی بررسی نمایید.\n\n"
"⚠️ توجه داشته باشید پس از فعال‌سازی، امکان تغییر یا بازگشت حجم وجود ندارد.\n\n"
"اگر نیاز به راهنمایی دارید، قبل از خرید با پشتیبانی در ارتباط باشید ⏳"
")", reply_markup=kb)


# -------------------------
# اجرای ربات
# -------------------------
bot.infinity_polling()