import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import load_settings
from db import add_message, clear_history, get_history, init_db
from gemini_client import GeminiClient
from keyboards import NEW_REQUEST_CB, new_request_kb


log = logging.getLogger("tg_gemini_bot")


def build_prompt(history: list[tuple[str, str]], user_text: str) -> str:
    parts: list[str] = []
    parts.append("Ты помощник. Отвечай кратко и по делу, но достаточно полезно.")
    if history:
        parts.append("")
        parts.append("История диалога:")
        for role, content in history:
            label = "Пользователь" if role == "user" else "Ассистент"
            parts.append(f"{label}: {content}")
    parts.append("")
    parts.append(f"Пользователь: {user_text}")
    parts.append("Ассистент:")
    return "\n".join(parts)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    settings = load_settings()
    init_db(settings.db_path)

    gemini = GeminiClient(api_key=settings.gemini_api_key, model=settings.gemini_model)

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    router = Router()
    dp.include_router(router)

    @router.message(Command("start"))
    async def start_handler(message: Message) -> None:
        clear_history(settings.db_path, message.chat.id)
        await message.answer(
            "Привет! Напиши любой текст - я отвечу. Контекст сбрасывается командой /start или кнопкой Новый запрос.",
            reply_markup=new_request_kb(),
        )

    @router.message(Command("help"))
    async def help_handler(message: Message) -> None:
        await message.answer(
            "Команды:\n/start - сбросить контекст\n/help - помощь\n\nПросто отправь сообщение, и я отвечу с учетом истории.",
            reply_markup=new_request_kb(),
        )

    @router.callback_query(F.data == NEW_REQUEST_CB)
    async def new_request_handler(call: CallbackQuery) -> None:
        clear_history(settings.db_path, call.message.chat.id)
        await call.answer("Контекст сброшен")
        await call.message.answer("Ок, новый запрос. Напиши сообщение.", reply_markup=new_request_kb())

    @router.message(F.text)
    async def text_handler(message: Message) -> None:
        user_text = (message.text or "").strip()
        if not user_text:
            return

        add_message(settings.db_path, message.chat.id, "user", user_text)

        hist = get_history(settings.db_path, message.chat.id, settings.max_history_messages)
        history_pairs = [(m.role, m.content) for m in hist if m.role in {"user", "assistant"}]
        prompt = build_prompt(history_pairs[:-1], user_text)

        try:
            answer = gemini.generate(prompt)
        except Exception as e:
            log.exception("gemini_error %s", repr(e))
            await message.answer("Ошибка при запросе к модели. Попробуй позже.", reply_markup=new_request_kb())
            return

        add_message(settings.db_path, message.chat.id, "assistant", answer)
        await message.answer(answer, reply_markup=new_request_kb())

    dp.run_polling(bot)


if __name__ == "__main__":
    main()
