![Emoji ID для Telegram](docs/cover.png)

# Emoji ID для Telegram

Python-бот для получения `custom_emoji_id` из сообщения или целого эмодзи-пака. Работает в личном чате по long polling (получает обновления через Bot API) и запускается с токеном вашего бота.

**[Попробовать @emojigetida_bot в Telegram](https://t.me/emojigetida_bot)** · [Запустить свою копию](#запуск) · [Посмотреть код](bot.py) · [Руководство по Emoji Studio](https://emoji.biznessbot.ru/guide/)

## Как пользоваться

| Что отправить | Что придёт в ответ |
| --- | --- |
| Один кастомный эмодзи | Одна строка с его ID |
| Сообщение с несколькими кастомными эмодзи | ID всех эмодзи в порядке сообщения |
| Ссылка вида `https://t.me/addemoji/PackName` | Список ID всех кастомных эмодзи пака |

1. Откройте [@emojigetida_bot](https://t.me/emojigetida_bot) и нажмите **Старт**.
2. Вставьте в сообщение эмодзи из Telegram-набора или перешлите сообщение с таким эмодзи.
3. Скопируйте ID из ответа. Пример значения из демонстрации проекта:

   ```text
   5368324170671202286
   ```

Для целого набора нажмите «Поделиться» на странице пака и отправьте ссылку боту. У обычных Unicode-эмодзи поля `custom_emoji_id` нет.

## Как использовать ID в Bot API

В Bot API кастомный эмодзи внутри текста приходит как сущность типа `custom_emoji`. Храните `custom_emoji_id` как строку. Числовой тип `Number` в JavaScript может округлить длинное значение.

Пример тела запроса к `getCustomEmojiStickers`, который возвращает сведения об эмодзи:

```json
{
  "custom_emoji_ids": ["5368324170671202286"]
}
```

[Документация `getCustomEmojiStickers`](https://core.telegram.org/bots/api#getcustomemojistickers)

## Запуск

Python 3.11–3.15. Проверено на Python 3.12. Зависимости: aiogram 3.34.0 и python-dotenv 1.2.4.

```sh
git clone https://github.com/aCUMaKunS/emoji-id-telegram.git
cd emoji-id-telegram
python -m venv .venv
```

**Linux / macOS**

```sh
cp .env.example .env
.venv/bin/python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Создайте отдельного бота через [@BotFather](https://t.me/BotFather), впишите его токен после `BOT_TOKEN=` в файле `.env` и запустите:

```sh
# Linux / macOS
.venv/bin/python bot.py
```

```powershell
# Windows
.\.venv\Scripts\python.exe bot.py
```

**Безопасность.** Храните токен в `.env` или переменных окружения. Для запуска своей копии используйте отдельный токен, чтобы два процесса не конкурировали за обновления одного бота.

## Тесты

При установленном окружении выполните `python -m unittest discover -s tests -v` его интерпретатором. Тесты проверяют смещения UTF‑16, ссылки на паки, длинные ответы и обработку ошибок Telegram.

В этом репозитории находится самостоятельная версия для получения ID. Чтобы создать свой эмодзи из фото или открыть библиотеку наборов, запустите Emoji Studio в [основном боте](https://t.me/emojigetida_bot).

## English

Send a custom Telegram emoji, a message containing custom emojis, or a `t.me/addemoji/PackName` link to get IDs. To run your own copy, install the pinned dependencies, set `BOT_TOKEN`, then run `python bot.py`. [Try the public bot](https://t.me/emojigetida_bot).

Лицензия [MIT](LICENSE).
