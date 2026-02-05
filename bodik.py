import asyncio
import logging
import random
import json
import os
import aiohttp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.client.default import DefaultBotProperties

# --- КОНФИГУРАЦИЯ ---
TOKEN = "8508360358:AAGHlmd2EsDobsDPwBrRVYsV8AkbcFP62Vw"
CRYPTO_TOKEN = "521050:AAUh5Toa5T72vMLzvCsCIObyBDIONGY61JC"
ADMIN_ID = 6867940539 
CHANNEL_ID = -1003707574103  # ID твоего канала
CHANNEL_URL = "https://t.me/zebque"
DB_FILE = "users_bodik.json"

logging.basicConfig(level=logging.INFO)

# --- ПРОВЕРКА ПОДПИСКИ ---
async def check_subscription(user_id: int):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

async def sub_error_msg(m: types.Message or types.CallbackQuery, lang='ru'):
    text = (
        "❌ <b>Доступ ограничен!</b>\n\nЧтобы пользоваться ботом, вы должны быть подписаны на наш канал." 
        if lang == 'ru' else 
        "❌ <b>Access denied!</b>\n\nYou must be subscribed to our channel to use the bot."
    )
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📢 Подписаться / Subscribe", url=CHANNEL_URL))
    
    if isinstance(m, types.Message):
        await m.answer(text, reply_markup=builder.as_markup())
    else:
        await m.message.answer(text, reply_markup=builder.as_markup())

# --- РАБОТА С КРИПТОБОТОМ ---
async def create_crypto_invoice(amount, asset="USDT"):
    url = "https://pay.crypt.bot/api/createInvoice"
    headers = {"Crypto-Pay-API-Token": CRYPTO_TOKEN}
    payload = {"asset": asset, "amount": str(amount)}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers) as resp:
                data = await resp.json()
                return data['result']['pay_url'] if data.get('ok') else None
    except Exception:
        return None

# --- РАБОТА С БД ---
def load_db():
    if not os.path.exists(DB_FILE): return {}
    try:
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            return json.loads(content) if content else {}
    except Exception: return {}

def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def update_user_data(user_id, key, value):
    db = load_db()
    uid = str(user_id)
    if uid not in db:
        db[uid] = {"username": "none", "lang": "ru", "status": "none", "media_count": 0}
    db[uid][key] = value
    save_db(db)

def get_user_data(user_id):
    return load_db().get(str(user_id))


# --- ДАННЫЕ ПАКЕТОВ ---
PACKS = {
    'exclusive': {'stars': 500, 'rub': 999, 'usdt': 9.99, 'icon': '🥵', 'name_ru': 'EXCLUSIVE', 'name_en': 'EXCLUSIVE'},
    'all_in':    {'stars': 375, 'rub': 749, 'usdt': 7.49, 'icon': '🎂', 'name_ru': 'ВСЕ ВМЕСТЕ', 'name_en': 'ALL IN ONE'},
    'ultra':     {'stars': 250, 'rub': 499, 'usdt': 4.99, 'icon': '🔑', 'name_ru': 'УЛЬТРА ПАК | + UЗНОСЫ', 'name_en': 'ULTRA PACK'},
    'bdsm':      {'stars': 250, 'rub': 499, 'usdt': 4.99, 'icon': '⛓️‍💥', 'name_ru': 'BDSM & BONDAGE', 'name_en': 'BDSM & BONDAGE'},
    'altushki':  {'stars': 125, 'rub': 299, 'usdt': 2.99, 'icon': '⛓️', 'name_ru': 'АЛЬТУШКИ (14-17)', 'name_en': 'ALT GIRLS (14-17)'},
    'trial':     {'stars': 125, 'rub': 299, 'usdt': 2.99, 'icon': '🧪', 'name_ru': 'PROBNAYA VERSUYA (TRIAL)', 'name_en': 'TRIAL VERSION'},
    'boy_girl':  {'stars': 125, 'rub': 299, 'usdt': 2.99, 'icon': '👫', 'name_ru': 'МАЛЬЧИК С ДЕВОЧКОЙ', 'name_en': 'BOY & GIRL'},
    'kids_pets': {'stars': 125, 'rub': 299, 'usdt': 2.99, 'icon': '🦮', 'name_ru': 'ДЕТИ U ДОМАШНИЕ ПИТОМЦЫ', 'name_en': 'KIDS & PETS'},
    'parents_kids': {'stars': 125, 'rub': 299, 'usdt': 2.99, 'icon': '🧡', 'name_ru': 'roduteli и detki', 'name_en': 'parents & kids'},
    'random_pack': {'stars': 100, 'rub': 299, 'usdt': 0.99, 'icon': '🎰', 'name_ru': 'СЛУЧАЙНЫЙ ПАК (РУЛЕТКА)', 'name_en': 'RANDOM PACK (LOOTBOX)'},
    'blogers':   {'stars': 75,  'rub': 199, 'usdt': 1.99, 'icon': '🌚', 'name_ru': 'sливы 6лoгерш', 'name_en': 'Blogger Leaks'},
    'school':    {'stars': 75,  'rub': 199, 'usdt': 1.99, 'icon': '👱‍♀️', 'name_ru': 'ЮНОСТЬ (4K)', 'name_en': 'SCHOOL VIBES 🎒'},
    'free':      {'stars': 0,   'rub': 0,   'usdt': 0,    'icon': '🎁', 'name_ru': 'FREE PACK', 'name_en': 'FREE PACK'}
}

# --- ОПИСАНИЯ ---
DESCRIPTIONS = {
    'ru': {
        'exclusive': "<b>{name}</b> 🥵\n\nСамый грязный и запретный плод. Видео, от которых бросает в жар. Тысячи скрытых записей из личных архивов. Полное доминирование.",
        'all_in': "<b>{name}</b> 🎂\n\nТвой личный гарем. Свалка всех категорий: от невинных нимфеток до диких экспериментов. 100+ ГБ удовольствия.",
        'gay_ch': "<b>{name}</b> 🎂\n\nМолодые геи развлекаются.",
        'ultra': "<b>{name}</b> 🔑\n\nПереход грани. Жесткие сцены, полное отсутствие цензуры и жалости. Контент для ценителей темной стороны желаний.",
        'boy_girl': "<b>{name}</b> 👫\n\nКлассика жанра. Парные видео, искренние эмоции и никакой фальши. Только страсть и эстетика.",
        'kids_pets': "<b>{name}</b> 🦮\n\nСамые милые и запретные моменты. Домашние архивы, которые не должны были попасть в сеть.",
        'parents_kids': "<b>{name}</b> 🧡\n\nСемейные тайны за закрытыми дверями. То, о чем не принято говорить вслух.",
        'trial': "<b>{name}</b> 🧪\n\nНе можешь определиться? Возьми всё и сразу! \n\nВ этом паке собраны лучшие моменты из каждой категории: от эксклюзива до школьниц. Идеальный вариант, чтобы оценить качество нашего архива перед покупкой крупных паков. \n\n🔥 <i>Более 200 отборных видео во всех жанрах.</i>",
        'gay': "<b>{name}</b> 🏳️‍🌈\n\nМужская эстетика и жесткое доминирование. Эксклюзивные гей-архивы со всего мира.",
        '14_years': "<b>{name}</b> 🌚\n\nНа грани дозволенного. Раннее созревание, первая страсть и скрытые камеры.",
        'random_pack': "<b>{name}</b> 🎰\n\nИспытай удачу! За символическую цену ты можешь выбить любой пак из нашего магазина — от обычной Юности до EXCLUSIVE за 500⭐️.\n\n🎲 <i>Твой шанс получить топовый контент за копейки.</i>",
        'bdsm': "<b>{name}</b> ⛓️‍💥\n\nИгры для тех, кто любит погорячее. Наручники, веревки и полное подчинение. Контент, который переходит все границы дозволенного.",
        'altushki': "<b>{name}</b> ⛓️\n\nТе самые неформалки скейтерши и домашние девочки. Пирсинг, тату и полное отсутствие комплексов. Возраст 14-17 лет.",
        'school': "<b>{name}</b> 👱‍♀️\n\nКороткие юбочки и глубокие фантазии. Школьницы в раздевалках и туалетах. Весь сок молодости в 4K.",
        'default': "<b>{name}</b>\n\nЭксклюзивный контент, который ты не найдешь в поиске. Доступ навсегда."
    },
    'en': {
        'exclusive': "<b>{name}</b> 🥵\n\nThe dirtiest and most forbidden fruit. Videos that make you sweat. Thousands of hidden recordings from private archives. Total dominance.",
        'all_in': "<b>{name}</b> 🎂\n\nYour personal harem. A collection of all categories: from innocent nymphs to wild experiments. 100+ GB of pleasure.",
        'ultra': "<b>{name}</b> 🔑\n\nCrossing the line. Hardcore scenes, total lack of censorship and mercy. Content for connoisseurs of the dark side of desires.",
        'boy_girl': "<b>{name}</b> 👫\n\nA genre classic. Couple videos, sincere emotions, and no fakes. Only passion and aesthetics.",
        'kids_pets': "<b>{name}</b> 🦮\n\nThe cutest and most forbidden moments. Home archives that were never meant to be online.",
        'parents_kids': "<b>{name}</b> 🧡\n\nFamily secrets behind closed doors. Things that are not meant to be spoken of aloud.",
        'trial': "<b>{name}</b> 🧪\n\nCan't decide? Get a bit of everything!\n\nThis pack contains the best highlights from every category: from exclusive content to schoolgirls. The perfect way to test the quality of our archive before buying larger packs.\n\n🔥 <i>Over 200 handpicked videos in all genres.</i>",
        'gay': "<b>{name}</b> 🏳️‍🌈\n\nMale aesthetics and hard dominance. Exclusive gay archives from around the world.",
        'bdsm': "<b>{name}</b> ⛓️‍💥\n\nGames for those who like it hot. Handcuffs, ropes, and total submission. Content that pushes all boundaries.",
        '14_years': "<b>{name}</b> 🌚\n\nOn the edge of the allowed. Early maturation, first passion, and hidden cameras.",
        'altushki': "<b>{name}</b> ⛓️\n\nAlternative girls, skaters and local cuties. Piercings, tattoos and zero inhibitions. Age range 14-17.",
        'school': "<b>{name}</b> 👱‍♀️\n\nShort skirts and deep fantasies. Schoolgirls in locker rooms and toilets. The essence of youth in 4K.",
        'default': "<b>{name}</b>\n\nExclusive content you won't find anywhere else. Lifetime access."
    }
}


TEXTS = {
    'ru': {
        'intro': ("👋 <b>Добро пожаловать в ZEBQUE SHOP!</b>\n\n"
        "Здесь вы найдете самые редкие и эксклюзивные архивы, которые невозможно найти в открытом доступе.\n\n"
        "⚡️ <b>Наши преимущества:</b>\n"
        "— Моментальный доступ после оплаты\n"
        "— Ежедневное обновление баз\n"
        "— Полная анонимность клиентов\n\n"
        "Нажмите на кнопку ниже, чтобы перейти к каталогу товаров."
        ),
        'select_lang': "<b>Выберите язык / Select language</b> 🌍",
        'btn_catalog': "📂 К товарам",
        'btn_back': "⬅️ Назад",
        'btn_lang_reply': "🌐 Язык",
        'btn_shop_reply': "🛒 Магазин",
        'welcome': "❗ <b>Чтобы ознакомиться с паком, выбери необходимый</b>",
        'media_ok': "📥 <b>Материал зафиксирован ({count}/25)!</b>",
        'media_finished': "✅ <b>Все файлы получены!</b>\n\nПроверка до 3 часов.",
        'status_waiting': "⏳ <b>Статус: Ваша оплата получена.</b>\n\nИдет дешифровка архива и подготовка персональной ссылки.",
        'task_info': "<b>БЕСПЛАТНЫЙ ПАК</b> 🎁\n\nДля получения необходимо выполнить продвижение в TikTok",
        'task_started': "✅ <b>Задание активировано!</b>\n\nhttps://telegra.ph/Zadanie-dlya-polucheniya-besplatnogo-paka-01-15\n\nЖду отчеты.",
        'pending_pay': "Ваша заявка передана специалисту. Проверка 15-60 минут.",
        'pay_choice': "<b>Пакет {name}</b>\n\nВыберите способ оплаты:"
    },
    'en': {
        'intro': "👋 <b>Welcome to ZEBQUE SHOP!</b>\n\nHere you will find the rarest archives...",
        'select_lang': "<b>Select language / Выберите язык</b> 🌍",
        'btn_catalog': "📂 To products",
        'btn_back': "⬅️ Back",
        'btn_lang_reply': "🌐 Language",
        'btn_shop_reply': "🛒 Shop",
        'welcome': "❗ <b>To view the pack, select the one you need</b>",
        'media_ok': "📥 <b>Material recorded ({count}/25)!</b>",
        'media_finished': "✅ <b>All files received!</b>\n\nAdmin is verifying.",
        'status_waiting': "⏳ <b>Status: Your payment has been received.</b>\n\nThe archive is being decrypted and a personal link is being prepared.",
        'task_info': "<b>FREE PACK</b> 🎁\n\nComplete TikTok promotion to get access.",
        'task_started': "✅ <b>Task activated!</b>\n\nhttps://telegra.ph/Task-to-receive-a-free-pack-01-10-2\n\nWaiting for reports.",
        'pending_pay': "Verification takes 15-60 minutes.",
        'pay_choice': "<b>Pack {name}</b>\n\nChoose payment method:"
    }
}

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

# --- КЛАВИАТУРЫ ---
def kb_language():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🇷🇺 RU", callback_data="sl_ru"),
                types.InlineKeyboardButton(text="🇺🇸 EN", callback_data="sl_en"))
    return builder.as_markup()

def kb_reply_main(lang):
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text=TEXTS[lang]['btn_shop_reply']))
    builder.row(types.KeyboardButton(text=TEXTS[lang]['btn_lang_reply']))
    return builder.as_markup(resize_keyboard=True)

def kb_main(lang):
    builder = InlineKeyboardBuilder()
    for k, v in PACKS.items():
        if k == 'free': continue
        name = v['name_ru'] if lang == 'ru' else v['name_en']
        builder.row(types.InlineKeyboardButton(text=f"{v['icon']} {name} - {v['stars']} ⭐️", callback_data=f"view_{k}"))
    builder.row(types.InlineKeyboardButton(text="🎁 FREE PACK", callback_data="view_free"))
    return builder.as_markup()

def kb_payment_methods(lang, pk):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text=f"⭐️ Stars ({PACKS[pk]['stars']})", callback_data=f"pay_stars_{pk}"))
    builder.row(types.InlineKeyboardButton(text=f"💎 Crypto ({PACKS[pk]['usdt']}$)", callback_data=f"pay_crypto_{pk}"))
    builder.row(types.InlineKeyboardButton(text=TEXTS[lang]['btn_back'], callback_data="nav_main"))
    return builder.as_markup()

# --- ХЕНДЛЕРЫ ---
@dp.message(CommandStart())
@dp.message(F.text.contains("🌐"))
async def cmd_start(m: types.Message):
    if not await check_subscription(m.from_user.id):
        return await sub_error_msg(m)
    update_user_data(m.from_user.id, "username", m.from_user.username or "none")
    await m.answer(TEXTS['ru']['select_lang'], reply_markup=kb_language())

@dp.message(F.text.contains("🛒"))
async def cmd_shop(m: types.Message):
    user = get_user_data(m.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    if not await check_subscription(m.from_user.id): return await sub_error_msg(m, l)
    await m.answer(TEXTS[l]['welcome'], reply_markup=kb_main(l))

@dp.callback_query(F.data.startswith("sl_"))
async def set_lang(c: types.CallbackQuery):
    l = c.data.split("_")[1]
    update_user_data(c.from_user.id, "lang", l)
    await c.message.delete()
    await c.message.answer(text=TEXTS[l]['intro'], reply_markup=InlineKeyboardBuilder().row(
        types.InlineKeyboardButton(text=TEXTS[l]['btn_catalog'], callback_data="nav_main")).as_markup())
    await bot.send_message(c.from_user.id, "⌨️", reply_markup=kb_reply_main(l))

@dp.callback_query(F.data == "nav_main")
async def nav_main(c: types.CallbackQuery):
    user = get_user_data(c.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    if not await check_subscription(c.from_user.id): return await sub_error_msg(c, l)
    await c.message.edit_text(TEXTS[l]['welcome'], reply_markup=kb_main(l))

@dp.callback_query(F.data.startswith("view_"))
async def view_pack(c: types.CallbackQuery):
    user = get_user_data(c.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    if not await check_subscription(c.from_user.id): return await sub_error_msg(c, l)
    
    pk = c.data.replace("view_", "")
    if pk == 'free':
        await c.message.edit_text(TEXTS[l]['task_info'], reply_markup=InlineKeyboardBuilder().row(
            types.InlineKeyboardButton(text="🚀 Приступить", callback_data="start_task"),
            types.InlineKeyboardButton(text=TEXTS[l]['btn_back'], callback_data="nav_main")).as_markup())
    else:
        name = PACKS[pk]['name_ru'] if l == 'ru' else PACKS[pk]['name_en']
        desc = DESCRIPTIONS[l].get(pk, DESCRIPTIONS[l]['default']).format(name=name)
        await c.message.edit_text(f"{desc}\n\n{TEXTS[l]['pay_choice'].format(name=name)}", reply_markup=kb_payment_methods(l, pk))

# --- ПЛАТЕЖИ ---
@dp.callback_query(F.data.startswith("pay_stars_"))
async def pay_stars(c: types.CallbackQuery):
    pk = c.data.replace("pay_stars_", "")
    user = get_user_data(c.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    name = PACKS[pk]['name_ru'] if l == 'ru' else PACKS[pk]['name_en']
    await c.message.answer_invoice(
        title=f"Pack {name}", description="Instant access",
        payload=f"stars_{pk}", provider_token="", currency="XTR",
        prices=[types.LabeledPrice(label=name, amount=PACKS[pk]['stars'])]
    )
    await c.answer()

@dp.callback_query(F.data.startswith("pay_crypto_"))
async def pay_crypto(c: types.CallbackQuery):
    pk = c.data.replace("pay_crypto_", "")
    pay_url = await create_crypto_invoice(PACKS[pk]['usdt'])
    if pay_url:
        kb = InlineKeyboardBuilder().row(types.InlineKeyboardButton(text="💳 CryptoBot", url=pay_url))
        kb.row(types.InlineKeyboardButton(text="🔄 Проверить", callback_data="check_pay"))
        await c.message.answer("💎 <b>Счет в CryptoBot (USDT) сформирован.</b>", reply_markup=kb.as_markup())
    else:
        await c.answer("❌ Ошибка платежа.", show_alert=True)
    await c.answer()

@dp.callback_query(F.data == "check_pay")
async def check_pay(c: types.CallbackQuery):
    user = get_user_data(c.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    await c.message.answer(TEXTS[l]['pending_pay'])
    await c.answer()

@dp.pre_checkout_query()
async def pre_checkout(q: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(q.id, ok=True)

@dp.message(F.successful_payment)
async def success_pay(m: types.Message):
    user = get_user_data(m.from_user.id)
    l = user.get('lang', 'ru') if user else 'ru'
    
    pay_info = m.successful_payment
    pk = pay_info.invoice_payload.replace("stars_", "")
    amount = pay_info.total_amount # Цена в Stars
    currency = pay_info.currency     # XTR

    # --- ВОТ ЭТОТ БЛОК НУЖНО ВСТАВИТЬ (ОБНОВЛЕНИЕ СТАТИСТИКИ) ---
    current_total = user.get('total_spent_stars', 0)
    update_user_data(m.from_user.id, "total_spent_stars", current_total + amount)
    # -----------------------------------------------------------
    
    user_link = f"<a href='tg://user?id={m.from_user.id}'>{m.from_user.first_name}</a>"
    username = f"(@{m.from_user.username})" if m.from_user.username else ""

    if pk == 'random_pack':
        available_packs = [p for p in PACKS.keys() if p not in ['free', 'random_pack']]
        win_pk = random.choice(available_packs)
        pack_name = PACKS[win_pk]['name_ru'] if l == 'ru' else PACKS[win_pk]['name_en']
        
        await m.answer(
            f"🎰 <b>УДАЧА НА ТВОЕЙ СТОРОНЕ!</b>\n\n"
            f"Тебе выпал пак: <b>{pack_name}</b>\n"
            f"Ваша заявка передана. Ожидайте выдачу ссылки."
        )
        
        log_text = (
            f"🎰 <b>РУЛЕТКА (STARS)</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>Юзер:</b> {user_link} {username}\n"
            f"🆔 <b>ID:</b> <code>{m.from_user.id}</code>\n"
            f"💰 <b>Оплачено:</b> <code>{amount}</code> {currency}\n"
            f"🎁 <b>Выпало:</b> <b>{pack_name}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        await bot.send_message(chat_id="-1003730109724", text=log_text)
    else:
        pack_name = PACKS[pk]['name_ru'] if l == 'ru' else PACKS[pk]['name_en']
        await m.answer(TEXTS[l]['pending_pay'])
        
        log_text = (
            f"💰 <b>НОВАЯ ПРОДАЖА (STARS)</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>Юзер:</b> {user_link} {username}\n"
            f"🆔 <b>ID:</b> <code>{m.from_user.id}</code>\n"
            f"📦 <b>Пакет:</b> <b>{pack_name}</b>\n"
            f"💳 <b>Сумма:</b> <code>{amount}</code> {currency}\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        await bot.send_message(chat_id="-1003730109724", text=log_text)



@dp.message(Command("send"), F.from_user.id == ADMIN_ID)
async def broadcast(m: types.Message):
    # Текст после команды /send станет текстом рассылки
    msg_text = m.text.replace("/send", "").strip()
    if not msg_text:
        return await m.answer("Введите текст: /send Привет всем!")

    db = load_db()
    users = list(db.keys())
    count = 0
    
    await m.answer(f"🚀 Начинаю рассылку на {len(users)} пользователей...")

    for user_id in users:
        try:
            # Отправляем текст и добавляем кнопку на магазин для байта
            builder = InlineKeyboardBuilder().row(
                types.InlineKeyboardButton(text="🛒 В МАГАЗИН", callback_data="nav_main")
            )
            await bot.send_message(chat_id=user_id, text=msg_text, reply_markup=builder.as_markup())
            count += 1
            await asyncio.sleep(0.05) # Защита от спам-фильтра телеграма
        except Exception:
            pass # Если юзер заблокировал бота, просто идем дальше

    await m.answer(f"✅ Рассылка завершена! Получили: {count} чел.")


@dp.message(Command("stats"), F.from_user.id == ADMIN_ID)
async def admin_stats(m: types.Message):
    db = load_db()
    total_users = len(db)
    
    # Суммируем все траты из базы
    total_earned = sum(u.get('total_spent_stars', 0) for u in db.values())
    
    # Считаем активных (тех, кто скидывал медиа)
    active_users = sum(1 for u in db.values() if u.get('media_count', 0) > 0)
    
    # Формируем текст
    stats_text = (
        f"📊 <b>СТАТИСТИКА БОТА</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>ФИНАНСЫ:</b>\n"
        f"└ Звёзды: <code>{total_earned}</code> ⭐️\n"
        
        f"👥 <b>АУДИТОРИЯ:</b>\n"
        f"└ Всего в базе: <code>{total_users}</code> чел.\n"
        
        f"⚙️ <b>СИСТЕМА:</b>\n"
        f"└ Файл БД: <code>{DB_FILE}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━"
    )
    
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📥 Скачать базу (JSON)", callback_data="admin_download_db"))
    
    await m.answer(stats_text, reply_markup=builder.as_markup())


# Обработка скачивания базы (Исправлено)
@dp.callback_query(F.data == "admin_download_db", F.from_user.id == ADMIN_ID)
async def download_db_callback(c: types.CallbackQuery):
    if os.path.exists(DB_FILE):
        file = types.FSInputFile(DB_FILE)
        # Используем c.message.date вместо m.date
        current_date = c.message.date.strftime("%Y-%m-%d %H:%M")
        await bot.send_document(
            chat_id=c.from_user.id, 
            document=file, 
            caption=f"📁 Бэкап базы\n📅 Дата: {current_date}"
        )
    else:
        await c.answer("Файл базы не найден!", show_alert=True)
    await c.answer()


# --- МЕДИА ---
@dp.callback_query(F.data == "start_task")
async def start_task(c: types.CallbackQuery):
    update_user_data(c.from_user.id, "status", "working")
    user = get_user_data(c.from_user.id)
    await c.message.answer(TEXTS[user['lang']]['task_started'])
    await c.answer()

@dp.message(F.photo | F.video | F.document)
async def handle_media(m: types.Message):
    user = get_user_data(m.from_user.id)
    if not user: return
    count = user.get('media_count', 0) + 1
    update_user_data(m.from_user.id, "media_count", count)
    l = user.get('lang', 'ru')
    if count >= 25:
        await m.reply(TEXTS[l]['media_finished'])
        await bot.send_message(ADMIN_ID, f"🏁 <b>ЗАДАНИЕ ВЫПОЛНЕНО!</b>\nОт: @{user['username']}")
    else:
        await m.reply(TEXTS[l]['media_ok'].format(count=count))

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())