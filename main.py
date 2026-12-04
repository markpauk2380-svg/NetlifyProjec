import asyncio
import json
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice
from aiogram.filters import Command

TOKEN = "9262483427:AAEX6_4jt4mcT4lApaiQqxST0xDqWpgYjmg"
ADMIN_ID = 8651136909

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(F.web_app_data)
async def handle_web_app_data(message: types.Message):
    data = json.loads(message.web_app_data.data)
    user = message.from_user
    
    if data['action'] == 'payment_success':
        # Оплата прошла успешно (сообщение от фронтенда)
        bal = data.get('user_balance', 0)
        await message.answer(f"✅ Оплата 40 🌟 получена! Твой игровой баланс: {bal} 🌟.")

    elif data['action'] == 'withdraw_request':
        amount = data['amount']
        text = f"🔔 **Запрос на вывод**\nСумма: {amount} 🌟\nНик: @{user.username or 'None'}\nID: `{user.id}`"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Принять", callback_data=f"accept_{amount}_{user.id}")],
            [InlineKeyboardButton(text="❌ Отклонить (возврат)", callback_data=f"reject_{amount}_{user.id}")],
            [InlineKeyboardButton(text="🚫 Отклонить (без возврата)", callback_data=f"reject_noreturn_{amount}_{user.id}")]
        ])
        await bot.send_message(ADMIN_ID, text, reply_markup=keyboard, parse_mode="Markdown")
        await message.answer("Заявка отправлена администратору.")

@dp.callback_query(F.data.startswith("accept_") | F.data.startswith("reject_") | F.data.startswith("reject_noreturn_"))
async def handle_admin_callback(callback: types.CallbackQuery):
    parts = callback.data.split('_')
    action = parts[0]
    amount = parts[1]
    user_id = int(parts[2])
    
    if action == "accept":
        await callback.bot.send_message(user_id, f"✅ Ваша заявка на вывод {amount} 🌟 одобрена! Ожидайте выплату.")
        await callback.message.edit_text(callback.message.text + "\n\n✅ **ПРИНЯТО**", parse_mode="Markdown")
    elif action == "reject":
        await callback.bot.send_message(user_id, f"❌ Заявка на вывод {amount} 🌟 отклонена. Звезды возвращены на баланс.")
        await callback.message.edit_text(callback.message.text + "\n\n❌ **ОТКЛОНЕНО** (с возвратом)", parse_mode="Markdown")
    elif action == "reject_noreturn":
        await callback.bot.send_message(user_id, f"🚫 Заявка на вывод {amount} 🌟 отклонена без возмещения.")
        await callback.message.edit_text(callback.message.text + "\n\n🚫 **ОТКЛОНЕНО** (без возмещения)", parse_mode="Markdown")
    await callback.answer()

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    # Тут ссылка на твой Mini App (Netlify)
    web_app_url = "https://твой-сайт.netlify.app" 
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎮 Открыть игру", web_app=types.WebAppInfo(url=web_app_url))]
    ])
    await message.answer("Жми кнопку, чтобы начать кликать!", reply_markup=kb)

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
