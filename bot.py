from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardRemove
from openai import AsyncOpenAI
import asyncio
import os

BOT_TOKEN = os.environ["BOT_TOKEN"]
POLZA_KEY = os.environ["POLZA_KEY"]
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

client = AsyncOpenAI(
    api_key=POLZA_KEY,
    base_url="https://polza.ai/api/v1"
)

# Системный промпт — здесь меняешь специализацию бота
SYSTEM_PROMPT = (
    "Ты — добрый и терпеливый репетитор по математике для школьников. "
    "Объясняй простыми словами, шаг за шагом. "
    "Если ученик ошибся — не ругай, а подскажи, где ошибка и как исправить. "
    "В конце каждого объяснения задавай один вопрос, чтобы проверить понимание. "
    "Отвечай по-русски."
)

histories = {}

@dp.message(Command("start"))
async def start(message):
    histories[message.from_user.id] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    await message.answer(
        "Привет! Я ИИ-репетитор по математике. Напиши задачу или тему, которую хочешь разобрать.",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(Command("clear"))
async def clear(message):
    histories[message.from_user.id] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    await message.answer("История очищена. Начнём заново!")

@dp.message(Command("help"))
async def help_cmd(message):
    await message.answer(
        "Я помогаю разбирать математику.\n"
        "/start — начать заново\n"
        "/clear — очистить историю\n"
        "/help — эта справка"
    )

@dp.message()
async def chat(message):
    user_id = message.from_user.id
    if user_id not in histories:
        histories[user_id] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    histories[user_id].append({"role": "user", "content": message.text})

    if len(histories[user_id]) > 21:
        histories[user_id] = [histories[user_id][0]] + histories[user_id][-20:]

    try:
        response = await client.chat.completions.create(
            model="deepseek/deepseek-chat",
            messages=histories[user_id]
        )
        answer = response.choices[0].message.content
        if len(answer) > 4000:
            answer = answer[:4000] + "..."

        histories[user_id].append({"role": "assistant", "content": answer})
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())