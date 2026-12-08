import os
import re
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import GetStickerSet
from aiogram.types import Chat, Message, MessageEntity, Update

from bot import CHUNK_LIMIT, PACK_LINK, create_dispatcher, extract_emojis, format_replies, handle_message, main


class EmojiParsingTests(unittest.TestCase):
    def test_utf16_offsets_after_a_surrogate_pair(self):
        entities = [
            MessageEntity(type="custom_emoji", offset=3, length=2, custom_emoji_id="123"),
            MessageEntity(type="bold", offset=6, length=1),
            MessageEntity(type="custom_emoji", offset=6, length=1, custom_emoji_id="456"),
        ]
        self.assertEqual(extract_emojis("😀 🐱 ✨", entities), [("🐱", "123"), ("✨", "456")])

    def test_ignores_invalid_utf16_ranges_and_unicode_emoji(self):
        bad = [
            MessageEntity(type="custom_emoji", offset=1, length=1, custom_emoji_id="123"),
            MessageEntity(type="custom_emoji", offset=0, length=100, custom_emoji_id="456"),
        ]
        self.assertEqual(extract_emojis("😀", bad), [])
        self.assertEqual(extract_emojis("😀", []), [])

    def test_pack_links_use_the_telegram_host_and_full_pack_name(self):
        for value in ["https://t.me/addemoji/Example_2", "Пак: t.me/addemoji/Example_2"]:
            self.assertEqual(PACK_LINK.search(value).group(1), "Example_2")
        for value in [
            "https://fake.t.me/addemoji/Example_2",
            "https://example.com/t.me/addemoji/Example_2",
            "https://t.me/addstickers/Example_2",
            "https://t.me/addemoji/Example-2",
            "https://t.me/addemoji/" + "X" * 65,
        ]:
            with self.subTest(value=value):
                self.assertIsNone(PACK_LINK.search(value))

    def test_long_packs_keep_all_ids_and_fit_the_limit(self):
        expected = [str(5300000000000000000 + i) for i in range(200)]
        replies = format_replies("<b>Pack</b>", [("🐱", item) for item in expected])
        self.assertGreater(len(replies), 1)
        self.assertTrue(all(len(item.encode("utf-16-le")) // 2 <= CHUNK_LIMIT for item in replies))
        self.assertEqual(re.findall(r"<code>(\d+)</code>", "\n".join(replies)), expected)
        self.assertIn("&lt;tag&gt;", format_replies("Pack", [("<tag>", "123")])[0])


class BotHandlerTests(unittest.IsolatedAsyncioTestCase):
    def make_message(self, **fields):
        return SimpleNamespace(
            **({"text": None, "caption": None, "entities": None, "caption_entities": None} | fields),
            answer=AsyncMock(),
        )

    async def test_forwarded_text_or_caption_can_return_an_id(self):
        entity = MessageEntity(type="custom_emoji", offset=0, length=2, custom_emoji_id="0042")
        for fields in [
            {"text": "😀", "entities": [entity]},
            {"caption": "😀", "caption_entities": [entity]},
        ]:
            with self.subTest(fields=fields):
                message = self.make_message(**fields)
                await handle_message(message, AsyncMock())
                reply = message.answer.await_args.args[0]
                self.assertIn("<code>0042</code>", reply)

    async def test_pack_handler_only_returns_custom_emoji(self):
        message = self.make_message(caption="https://t.me/addemoji/Example")
        bot = SimpleNamespace(get_sticker_set=AsyncMock(return_value=SimpleNamespace(stickers=[
            SimpleNamespace(type="custom_emoji", emoji="🐱", custom_emoji_id="123"),
            SimpleNamespace(type="regular", emoji="🐶", custom_emoji_id=None),
        ])))
        await handle_message(message, bot)
        bot.get_sticker_set.assert_awaited_once_with(name="Example")
        reply = message.answer.await_args.args[0]
        self.assertIn("<code>123</code>", reply)
        self.assertNotIn("🐶", reply)

    async def test_invalid_pack_gets_a_helpful_reply(self):
        message = self.make_message(text="t.me/addemoji/Missing")
        error = TelegramBadRequest(method=GetStickerSet(name="Missing"), message="STICKERSET_INVALID")
        bot = SimpleNamespace(get_sticker_set=AsyncMock(side_effect=error))
        await handle_message(message, bot)
        self.assertIn("Проверь ссылку", message.answer.await_args.args[0])

    async def test_startup_rejects_missing_or_malformed_token(self):
        for token, expected in [("", "Задай BOT_TOKEN"), ("invalid", "неправильный формат")]:
            with self.subTest(token=token), patch("bot.load_dotenv"), patch.dict(os.environ, {"BOT_TOKEN": token}):
                with self.assertRaisesRegex(SystemExit, expected):
                    await main()

    async def test_dispatcher_handles_help_only_in_private_chats(self):
        dispatcher = create_dispatcher()
        session = AsyncMock()
        bot = Bot(token="12345:testing", session=session)
        for update_id, kind in [(1, "private"), (2, "group")]:
            update = Update(update_id=update_id, message=Message(
                message_id=1,
                date=datetime(2026, 1, 1, tzinfo=timezone.utc),
                chat=Chat(id=1, type=kind),
                text="/help",
            ))
            await dispatcher.feed_update(bot, update)
        session.assert_awaited_once()
        self.assertIn("Пришли один", session.await_args.args[1].text)


if __name__ == "__main__":
    unittest.main()
