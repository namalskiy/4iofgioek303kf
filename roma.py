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
TOKEN = "8263334365:AAHqxS9XZgVKcygcImy1rau_3xz0Lygf8wk"
CRYPTO_TOKEN = "514258:AAgZPptH0cclSwac5jWMhV2b3CqnW7qDCjx"
ADMIN_ID = 6867940539 
CHANNEL_ID = -1003611399712  # ID твоего канала
CHANNEL_URL = "https://t.me/quebir"
DB_FILE = "users_roma.json"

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



PACKS = {
    'esclusive': {
        'name_ru': '🔥 EXCLUSIVE',
        'stars': 500,
        'crypto': 9,
        'desc_ru': '🥵 Самый грязный и запретный плод. Видео, от которых бросает в жар. Тысячи скрытых записей из личных архивов. Полное доминирование.' # НЕ ЗАБУДЬ ЭТУ СТРОКУ
    },
    'all_in': {
        'name_ru': '🎂 ВСЕ ВМЕСТЕ',
        'stars': 375,
        'crypto': 7,
        'desc_ru': '🎂Твой личный гарем. Свалка всех категорий: от невинных нимфеток до диких экспериментов. 100+ ГБ удовольствия.' # НЕ ЗАБУДЬ ЭТУ СТРОКУ
    },
    'ultra': {
        'name_ru': '🔑 ИЗНОСЫ',
        'stars': 250,
        'crypto': 5,
        'desc_ru': '🔑 Переход грани. Жесткие сцены, полное отсутствие цензуры и жалости. Контент для ценителей темной стороны желаний.' # НЕ ЗАБУДЬ ЭТУ СТРОКУ
    },
    'bdsm': {
        'name_ru': '⛓️ BDSM',
        'stars': 250,
        'crypto': 5,
        'desc_ru': '⛓️‍💥 Игры для тех, кто любит погорячее. Наручники, веревки и полное подчинение. Контент, который переходит все границы дозволенного.'
    },
    'altushki': {
        'name_ru': '⛓️ АЛЬТУШКИ',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '⛓️ Те самые неформалки с цветными волосами и пирсингом, которых ты видишь в TikTok, но в абсолютно другом ракурсе. Смотри, как эти «не такие как все» девки исполняют самые грязные желания на камеру: от групповых забав в туалетах до жестких наказаний кожаными ремнями. Пирсинг в самых интимных местах, татухи, которые они скрывают от родителей, и полная потеря контроля под веществами. Никаких комплексов, только чистый разврат и эстетика деградации неформальной молодежи.'
    },
    'trial': {
        'name_ru': '🧪 ПРОБНИК',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '🧪 Не можешь определиться? Возьми всё и сразу! В этом паке собраны лучшие моменты из каждой категории: от эксклюзива до школьниц. Идеальный вариант, чтобы оценить качество нашего архива перед покупкой крупных паков.\n\n🔥 <i>Более 200 отборных видео во всех жанрах.</i>.'
    },
    'boy_girl': {
        'name_ru': '👫 boy + girl',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '👫 Смотри, как обычные пары переходят все границы: от жестких наказаний до фонтанов спермы на лицах. Грязные разговоры, изнасилования по пьяни и полная деградация за закрытыми дверями спален. Максимально откровенные ракурсы, где каждый стон — настоящий.'
    },
    'dorm_girls': {
        'name_ru': '🥵 ОБЩАГА',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '🥵 <b>Самый грязный эксклюзив: бухие после первой стипендии малолетки.</b> Снимали толпой прямо в комнате. Пустили по кругу, пока были в отключке, жёсткий финал с кончой на пьяные тела. Максимальный жир.'
    },
    'kids_pets': {
        'name_ru': '🦮 ДЕТИ И ЖИВОТНЫЕ',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '🦮 Самые милые и запретные моменты. Домашние архивы, которые не должны были попасть в сеть.'
    },
    'parents_kids': {
        'name_ru': '🧡 ИНЦЕСТ',
        'stars': 125,
        'crypto': 3,
        'desc_ru': '🧡 Семейные тайны за закрытыми дверями. То, о чем не принято говорить вслух.'
    },
    'random_pack': {
        'name_ru': '🎰 РУЛЕТКА',
        'stars': 100,
        'crypto': 2,
        'desc_ru': '🎰 Испытай удачу! За символическую цену ты можешь выбить любой пак из нашего магазина — от обычной Юности до EXCLUSIVE за 500⭐️.🎲 <i>Твой шанс получить топовый контент за копейки.</i>'
    },
    'school': {
        'name_ru': '👱‍♀️ ЮНОСТЬ',
        'stars': 75,
        'crypto': 1,
        'desc_ru': '👱‍♀️ Тот самый возраст, когда любопытство сильнее страха. Скрытые камеры в раздевалках, личные архивы со вписок и первые эксперименты, которые не предназначались для чужих глаз. Смотри, как невинность сменяется грязной похотью: откровенные селфи, групповые забавы в туалетах и полная покорность старшим. Самый сок раннего созревания, где каждый кадр пропитан запретной страстью и отсутствием тормозов.'
    }
}


TEXTS = {
    'ru': {
        'intro': ("👋 <b>Добро пожаловать в QUEBIR SHOP!</b>\n\n"
        "Мы автоматизировали выдачу самых редких архивов интернета. Никакого ожидания и лишних переписок.\n\n"
        "⚡️ <b>Наши преимущества:</b>\n"
        "— Моментальный доступ 24/7\n"
        "— Обновление каталога каждое утро\n"
        "— Полная анонимность клиентов\n\n"
        "Нажми кнопку ниже, чтобы открыть каталог и выбрать свой пак"
        ),
        'select_lang': "<b>Выберите язык / Select language</b> 🌍",
        'btn_catalog': "📂 К товарам",
        'btn_back': "⬅️ Назад",
        'btn_shop_reply': "🛒 Магазин",
        'welcome': "💎 <b>Выберите интересующий архив из списка ниже.</b>\n\nВсе материалы проверены и готовы к моментальной загрузке. Каждый пак — это уникальный набор эксклюзива.",
        'media_ok': "📥 <b>Материал зафиксирован ({count}/25)!</b>",
        'media_finished': "✅ <b>Все файлы получены!</b>\n\nПроверка до 3 часов.",
        'status_waiting': "⏳ <b>Статус: Ваша оплата получена.</b>\n\nИдет дешифровка архива и подготовка персональной ссылки.",
        'task_info': "<b>БЕСПЛАТНЫЙ ПАК</b> 🎁\n\nДля получения необходимо выполнить продвижение в TikTok",
        'task_started': "✅ <b>Задание активировано!</b>\n\nhttps://telegra.ph/Zadanie-dlya-polucheniya-besplatnogo-paka-01-15\n\nЖду отчеты.",
        'pending_pay': "⌛ <b>Заявка принята в обработку.</b>\n\nНаши модераторы сверяют транзакцию. Обычно это занимает от 15 до 60 минут. Доступ придет уведомлением в личку.",
        'pay_choice': "<b>💎 Пакет «{name}» почти ваш!</b>\n\nВыберите удобный способ оплаты:",
    }
}

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

# --- КЛАВИАТУРЫ ---
def kb_reply_main(lang):
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text=TEXTS[lang]['btn_shop_reply']))
    return builder.as_markup(resize_keyboard=True)


def kb_main(lang):
    builder = InlineKeyboardBuilder()
    
    # 1. Сначала собираем все платные паки в список
    # Мы пропускаем 'free', так как он будет отдельной широкой кнопкой внизу
    packs_to_show = []
    for k, v in PACKS.items():
        if k == 'free': continue
        name = v['name_ru'] if lang == 'ru' else v['name_en']
        # Формат: Иконка Название - Цена
        btn_text = f"{name} - {v['stars']} ⭐️"
        packs_to_show.append(types.InlineKeyboardButton(text=btn_text, callback_data=f"view_{k}"))

    builder.add(*packs_to_show)
    builder.adjust(2) # Делаем по 2 кнопки в ряд

    builder.row(types.InlineKeyboardButton(text="🎁 FREE PACK", callback_data="view_free"))
    
    return builder.as_markup()


def kb_payment_methods(lang, pk):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text=f"⭐️ Stars ({PACKS[pk]['stars']})", callback_data=f"pay_stars_{pk}"))
    builder.row(types.InlineKeyboardButton(text=f"💎 Crypto (${PACKS[pk]['crypto']})", callback_data=f"pay_crypto_{pk}"))
    builder.row(types.InlineKeyboardButton(text=TEXTS[lang]['btn_back'], callback_data="nav_catalog"))
    return builder.as_markup()

# --- ХЕНДЛЕРЫ ---
@dp.message(CommandStart())
async def cmd_start(m: types.Message):
    user = get_user_data(m.from_user.id)
    if user and user.get("is_banned"): return
    l = 'ru'
    
    if not await check_subscription(m.from_user.id):
        return await sub_error_msg(m, l)

    if not user:
        update_user_data(m.from_user.id, "lang", l)
    update_user_data(m.from_user.id, "username", m.from_user.username or "none")

    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🛍 ПЕРЕЙТИ В КАТАЛОГ", callback_data="nav_catalog"))
    
    await m.answer(TEXTS[l]['intro'], reply_markup=builder.as_markup())

@dp.callback_query(F.data == "nav_catalog")
@dp.message(F.text == "📂 Каталог паков")
@dp.callback_query(F.data == "nav_main") # Ловим старый колбэк
@dp.message(F.text == "🛒 Магазин") # Ловим старый текст из реплай-кнопки
async def nav_catalog(event: types.Message or types.CallbackQuery):
    l = 'ru'
    builder = InlineKeyboardBuilder()
    
    for pk, p in PACKS.items():
        btn_text = p['name_ru']
        builder.add(types.InlineKeyboardButton(text=btn_text, callback_data=f"view_{pk}"))
    
    builder.adjust(2) 
    
    text = TEXTS[l]['welcome']
    
    if isinstance(event, types.Message):
        await event.answer(text, reply_markup=builder.as_markup())
    else:
        await event.message.edit_text(text, reply_markup=builder.as_markup())
        await event.answer()


@dp.message(F.text.contains("🛒"))
async def cmd_shop(m: types.Message):
    user = get_user_data(m.from_user.id)
    if user and user.get("is_banned"):
        return # Бот просто молчит в ответ
    
    l = user.get('lang', 'ru') if user else 'ru'
    if not await check_subscription(m.from_user.id): return await sub_error_msg(m, l)
    await m.answer(TEXTS[l]['welcome'], reply_markup=kb_main(l))



@dp.callback_query(F.data.startswith("view_"))
async def view_pack(c: types.CallbackQuery):
    pk = c.data.replace("view_", "")
    l = 'ru'
    if pk not in PACKS: return await c.answer("❌ Пакет не найден")
    
    p = PACKS[pk]
    desc = p.get('desc_ru', 'Описание скоро появится.')
    
    text = (
        f"📦 <b>Пакет: {p['name_ru']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💬 <b>Описание:</b> {desc}\n\n"
        f"⭐️ <b>Telegram Stars:</b> {p['stars']}\n"
        f"💎 <b>Криптовалюта:</b> ${p.get('crypto', 0)}\n"
        f"━━━━━━━━━━━━━━━━━━━━"
    )
    
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text=f"⭐️ Оплатить Stars ({p['stars']})", callback_data=f"pay_stars_{pk}"))
    builder.row(types.InlineKeyboardButton(text=f"💎 Оплатить Crypto (${p.get('crypto', 0)})", callback_data=f"pay_crypto_{pk}"))
    builder.row(types.InlineKeyboardButton(text="⬅️ Назад", callback_data="nav_catalog"))
    
    await c.message.edit_text(text, reply_markup=builder.as_markup())
    await c.answer()

    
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
    if pk not in PACKS: return await c.answer("❌ Ошибка: Пакет не найден")
    
    amount = PACKS[pk]['crypto']
    
    pay_url = await create_crypto_invoice(amount)
    

    if pay_url:
        url, inv_id = await create_crypto_invoice(amount) 
        
        kb = InlineKeyboardBuilder()
        kb.row(types.InlineKeyboardButton(text="💳 CryptoBot", url=url))
        kb.row(types.InlineKeyboardButton(text="🔄 Проверить", callback_data=f"check_crypto_{inv_id}_{pk}"))
        
        await c.message.answer(f"💎 <b>Счет сформирован (${amount})</b>", reply_markup=kb.as_markup())
    else:
        await c.answer("❌ Ошибка платежа. Проверьте настройки CryptoPay.", show_alert=True)
    await c.answer()


@dp.callback_query(F.data.startswith("check_crypto_"))
async def check_crypto_payment(c: types.CallbackQuery):
    # Разбираем данные из кнопки: check_crypto_ID_PACK
    data = c.data.split("_")
    inv_id = data[2]
    pk = data[3]

    status = await get_crypto_invoice_status(inv_id) 

    if status == "paid":
        # Если оплачено — выдаем товар
        p = PACKS.get(pk, {})
        await c.message.answer(
            f"✅ <b>Оплата подтверждена!</b>\n\n"
            f"📦 Ваш пакет: <b>{p.get('name_ru', 'Эксклюзив')}</b>\n"
            f"🔗 Идет дешифровка архива и подготовка персональной ссылки."
        )
        await c.answer("Успешно!")
    elif status == "active":
        await c.answer("⏳ Оплата еще не поступила. Ждем подтверждения в сети...", show_alert=True)
    else:
        await c.answer("❌ Счет не оплачен или просрочен.", show_alert=True)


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
        await bot.send_message(chat_id="-1003538553243", text=log_text)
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
        await bot.send_message(chat_id="-1003538553243", text=log_text)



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
                # Меняем на nav_catalog, чтобы юзер сразу видел товар
                types.InlineKeyboardButton(text="🛒 В КАТАЛОГ", callback_data="nav_catalog")
            )
            await bot.send_message(chat_id=user_id, text=msg_text, reply_markup=builder.as_markup())
            count += 1
            await asyncio.sleep(0.05) # Защита от спам-фильтра телеграма
        except Exception:
            pass # Если юзер заблокировал бота, просто идем дальше

    await m.answer(f"✅ Рассылка завершена! Получили: {count} чел.")


@dp.message(Command("sms"), F.chat.id == -1003538553243)
async def send_to_user(m: types.Message):
    # Разделяем сообщение на части: /send, id, текст
    args = m.text.split(maxsplit=2)
    
    if len(args) < 3:
        return await m.answer("⚠️ Формат: <code>/sms ID ТЕКСТ</code>\nПример: <code>/sms 8342231128 Оплата получена, проверяй доступ!</code>")
    
    target_id = args[1]
    text_to_send = args[2]
    
    try:
        # Отправляем сообщение пользователю
        await bot.send_message(chat_id=target_id, text=text_to_send)
        await m.answer(f"✅ Сообщение успешно отправлено пользователю <code>{target_id}</code>")
        
        # Логируем действие в эту же группу
        logging.info(f"Админ отправил сообщение юзеру {target_id}: {text_to_send}")
        
    except Exception as e:
        await m.answer(f"❌ Ошибка при отправке: {e}\nВозможно, пользователь заблокировал бота.")



@dp.message(Command("mute"), F.from_user.id == ADMIN_ID)
async def admin_mute(m: types.Message):
    args = m.text.split()
    if len(args) < 2:
        return await m.answer("⚠️ Формат: <code>/mute << ID_ПОЛЬЗОВАТЕЛЯ >></code>")
    
    target_id = args[1]
    db = load_db()
    
    if target_id in db:
        db[target_id]["is_banned"] = True
        save_db(db)
        await m.answer(f"🚫 Пользователь <code>{target_id}</code> добавлен в чёрный список.")
        
        # Опционально: уведомляем лог-канал
        await bot.send_message(chat_id="-1003538553243", text=f"🔨 <b>БАН</b>\nАдмин заблокировал ID: <code>{target_id}</code>")
    else:
        await m.answer("❌ Пользователь не найден в базе.")

@dp.message(Command("stats"), F.from_user.id == ADMIN_ID)
async def admin_stats(m: types.Message):
    db = load_db()
    total_users = len(db)
    
    # Суммируем все траты из базы
    total_earned = sum(u.get('total_spent_stars', 0) for u in db.values())
    
    # Считаем активных (тех, кто скидывал медиа)
    active_users = sum(1 for u in db.values() if u.get('media_count', 0) > 0)
    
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
    
    await bot.send_message("-1003538553243", stats_text, reply_markup=builder.as_markup())

@dp.message(Command("reset_status"), F.from_user.id == ADMIN_ID)
async def admin_reset_status(m: types.Message):
    db = load_db()
    count = 0
    for uid in db:
        # Проверяем, если статус НЕ 'none', значит его надо сбросить
        if db[uid].get("status") != "none":
            db[uid]["status"] = "none"
            db[uid]["media_count"] = 0 # Заодно обнуляем счетчик фото, чтобы могли начать заново
            count += 1
    
    save_db(db)
    # Используем <code>, чтобы не было ошибки HTML-парсинга
    await m.answer(f"✅ База очищена! <code>{count}</code> пользователей возвращены в исходное состояние.")



# Обработка скачивания базы (Исправлено)
@dp.callback_query(F.data == "admin_download_db", F.from_user.id == ADMIN_ID)
async def download_db_callback(c: types.CallbackQuery):
    if os.path.exists(DB_FILE):
        file = types.FSInputFile(DB_FILE)
        # Используем c.message.date вместо m.date
        current_date = c.message.date.strftime("%Y-%m-%d %H:%M")
        await bot.send_document(
            chat_id=-1003538553243, 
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
    if m.chat.id == -1003538553243:
        return

    user = get_user_data(m.from_user.id)
    if not user or user.get("is_banned"): 
        return
    l = user.get('lang', 'ru')
    user_link = f"<a href='tg://user?id={m.from_user.id}'>{m.from_user.first_name}</a>"
    username = f"(@{m.from_user.username})" if m.from_user.username else ""

    # Если юзер просто шлет файл (чек), а не выполняет задание
    if user.get("status") != "working":
        # 1. Отправляем мамонту текст, что проверяем
        await m.reply(TEXTS[l]['pending_pay']) 
        
        # 2. Пересылаем сам чек тебе в группу (Аркаша будет доволен)
        await m.forward(chat_id="-1003538553243") 
        
        # 3. Дополнительно шлем инфу текстом в группу
        log_text = (
            f"📩 <b>ПОЛУЧЕН СКРИНШОТ</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>От:</b> {user_link} {username}\n"
            f"🆔 <b>ID:</b> <code>{m.from_user.id}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━"
        )
        await bot.send_message(chat_id="-1003538553243", text=log_text)
        return

    # Логика для заданий (твои 25 медиа)
    count = user.get('media_count', 0) + 1
    update_user_data(m.from_user.id, "media_count", count)
    
    if count >= 25:
        update_user_data(m.from_user.id, "status", "none")
        await m.reply(TEXTS[l]['media_finished'])
        await bot.send_message("-1003538553243", f"🏁 <b>ЗАДАНИЕ ВЫПОЛНЕНО!</b>\nОт: {user_link}")
    else:
        await m.reply(TEXTS[l]['media_ok'].format(count=count))


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())