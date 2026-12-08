# Emoji ID · Emoji Generator для Telegram

[@emojigetida_bot](https://t.me/emojigetida_bot) возвращает `custom_emoji_id` кастомных эмодзи. Это пригодится, когда нужно подставить ID в свой Telegram-бот, настроить реакцию или узнать данные об эмодзи через Bot API.

**[Открыть Emoji ID в Telegram](https://t.me/emojigetida_bot)**

## Как получить ID одного или нескольких эмодзи

1. Откройте бота и нажмите **Старт**.
2. Отправьте эмодзи из кастомного набора. Можно отправить несколько эмодзи за раз или переслать сообщение, где они уже есть.
3. Скопируйте нужный ID из ответа. Пример значения из демонстрации проекта:

   ```text
   5368324170671202286
   ```

У обычных Unicode-эмодзи, например 🙂, поля `custom_emoji_id` нет. Если Telegram прислал картинку или обычный символ, откройте исходный набор и вставьте эмодзи из него.

## Как получить ID всего пака

Откройте эмодзи-пак в Telegram, скопируйте ссылку вида `https://t.me/addemoji/PackName` и отправьте её в чат с ботом. В ответ придёт список идентификаторов. `PackName` здесь означает короткое имя вашего набора.

## Как использовать ID в Bot API

В Bot API кастомный эмодзи внутри текста приходит как сущность типа `custom_emoji` с полем `custom_emoji_id`. Храните ID как строку. Числовой тип `Number` в JavaScript может округлить длинное значение.

Чтобы по ID получить данные эмодзи, передайте строку в массиве `custom_emoji_ids` методу `getCustomEmojiStickers`:

```json
{
  "custom_emoji_ids": ["5368324170671202286"]
}
```

Скопируйте свой ID, чтобы запросить данные нужного эмодзи. [Документация `getCustomEmojiStickers`](https://core.telegram.org/bots/api#getcustomemojistickers).

В этом же боте можно открыть Emoji Studio, чтобы сделать свои эмодзи или посмотреть готовые наборы.

### English

Send a Telegram custom emoji, a message containing several custom emojis, or a `t.me/addemoji/PackName` link to get the IDs. Keep each `custom_emoji_id` as a string when passing it to the Bot API. [Open @emojigetida_bot](https://t.me/emojigetida_bot).
