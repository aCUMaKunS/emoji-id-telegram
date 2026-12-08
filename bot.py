import asyncio
import html
import logging
import os
import re
from collections.abc import Sequence

from aiogram import Bot, Dispatcher, F, Router
from aiogram.enums import ChatType, MessageEntityType, StickerType
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.types import Message, MessageEntity
from aiogram.utils.token import TokenValidationError
from dotenv import load_dotenv

PACK_LINK = re.compile(
    r"(?<![\w./:@-])(?:https?://)?t\.me/addemoji/([a-z0-9_]{1,64})(?![\w/-])",
    re.IGNORECASE | re.ASCII,
)
CHUNK_LIMIT = 3800
START = (
    "Пришли один или несколько кастомных эмодзи из Telegram-набора. "
    "Я пришлю ID каждого из них.\n\n"
    "Чтобы получить ID всего набора, пришли ссылку вида https://t.me/addemoji/PackName.\n\n"
    "У обычных Unicode-эмодзи поля custom_emoji_id нет."
)
logger = logging.getLogger(__name__)


def extract_emojis(text: str, entities: Sequence[MessageEntity]) -> list[tuple[str, str]]:
    encoded = text.encode("utf-16-le")
    result = []
    for entity in entities:
        if entity.type != MessageEntityType.CUSTOM_EMOJI or not entity.custom_emoji_id:
            continue
        start = entity.offset * 2
        end = start + entity.length * 2
        if not 0 <= start < end <= len(encoded):
            continue
        try:
            fallback = encoded[start:end].decode("utf-16-le")
        except UnicodeDecodeError:
            continue
        result.append((fallback, entity.custom_emoji_id))
    return result


def format_replies(header: str, emojis: Sequence[tuple[str, str]]) -> list[str]:
    replies = []
    current = header
    for index, (fallback, emoji_id) in enumerate(emojis, 1):
        prefix = f"{index}. " if len(emojis) > 1 else ""
        label = html.escape(fallback[:24] or "•")
        line = f"{prefix}{label}  <code>{html.escape(emoji_id)}</code>"
        candidate = f"{current}\n{line}"
        if len(candidate.encode("utf-16-le")) // 2 > CHUNK_LIMIT:
            replies.append(current)
            current = f"{header}\n{line}"
        else:
            current = candidate
    if emojis:
        replies.append(current)
    return replies


async def send_ids(message: Message, header: str, emojis: Sequence[tuple[str, str]]) -> None:
    for reply in format_replies(header, emojis):
        try:
            await message.answer(reply, parse_mode="HTML")
        except TelegramRetryAfter as error:
            await asyncio.sleep(error.retry_after)
            await message.answer(reply, parse_mode="HTML")


async def handle_start(message: Message) -> None:
    await message.answer(START)


async def handle_message(message: Message, bot: Bot) -> None:
    text = message.text or message.caption or ""
    entities = (message.entities if message.text is not None else message.caption_entities) or []
    pack = PACK_LINK.search(text)
    if pack:
        name = pack.group(1)
        try:
            sticker_set = await bot.get_sticker_set(name=name)
        except TelegramBadRequest:
            await message.answer("Не удалось открыть набор. Проверь ссылку и отправь её ещё раз.")
            return
        except TelegramAPIError:
            await message.answer("Telegram временно не отвечает. Попробуй ещё раз чуть позже.")
            return
        emojis = [
            (sticker.emoji or "•", sticker.custom_emoji_id)
            for sticker in sticker_set.stickers
            if sticker.type == StickerType.CUSTOM_EMOJI and sticker.custom_emoji_id
        ]
        if emojis:
            await send_ids(message, f"<b>{html.escape(name)}</b> · {len(emojis)}", emojis)
        else:
            await message.answer("В этом наборе нет кастомных эмодзи.")
        return

    emojis = extract_emojis(text, entities)
    if emojis:
        await send_ids(message, "<b>custom_emoji_id</b>", emojis)
    else:
        await message.answer(
            "В сообщении нет кастомных эмодзи. Выбери эмодзи из набора Telegram "
            "или пришли ссылку t.me/addemoji/PackName."
        )


def create_dispatcher() -> Dispatcher:
    router = Router()
    router.message.filter(F.chat.type == ChatType.PRIVATE)
    router.message.register(handle_start, Command("start", "help"))
    router.message.register(handle_message)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    return dispatcher


async def main() -> None:
    load_dotenv()
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Задай BOT_TOKEN в .env или переменных окружения.")
    try:
        bot = Bot(token=token)
    except TokenValidationError:
        raise SystemExit("BOT_TOKEN имеет неправильный формат.") from None

    async with bot:
        try:
            webhook = await bot.get_webhook_info()
        except TelegramAPIError:
            raise SystemExit("Не удалось подключиться к Bot API. Проверь токен и сеть.") from None
        if webhook.url:
            raise SystemExit("У бота настроен webhook. Для этого запуска используй отдельного бота.")
        logger.info("Starting Emoji ID polling")
        dispatcher = create_dispatcher()
        await dispatcher.start_polling(bot, allowed_updates=["message"], close_bot_session=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    asyncio.run(main())
