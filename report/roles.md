# Крок 1. Проєктування системи

## Чому кілька агентів

| Ознака задачі | Що маємо у варіанті 5 |
| --- | --- |
| Ролі і компетенції | Проєктування таблиць, перевірка нормальних форм і підбір індексів мають різні правила і критерії якості |
| Незалежні підзадачі | Нормалізація і індекси перевіряються за тією самою схемою, але одна від одної не залежать, тому виконуються паралельно |
| Перевірка результату | Ключі перевіряє код, а повноту схеми щодо опису предметної області оцінює окремий рецензент |
| Бюджет | Схему проєктують один раз, помилка в ній дорожча за кілька додаткових викликів моделі |
| Контекст | normalization_checker і index_advisor бачать лише схему, опис предметної області їм не потрібен |

## Ролі

| Вузол | Тип | Вхід | Вихід (схема) | Ключ стану |
| --- | --- | --- | --- | --- |
| intake | функція | Повідомлення користувача | route ok / reject | request, drafts, feedback, format_issues |
| data_modeler | LLM | request, db_schema, feedback зі стану | DbSchema | db_schema |
| schema_check | функція | DbSchema | route ok / fix | drafts, feedback, format_issues |
| normalization_checker | LLM | DbSchema | NormalizationReview | norm_review |
| index_advisor | LLM | DbSchema | IndexReview | index_review |
| reviews | JoinNode | Дві рецензії | Словник рецензій | – |
| db_reviewer | LLM | request, db_schema, norm_review, index_review зі стану | Verdict | verdict |
| gate | функція | Verdict | route revise / publish | feedback, stop_reason |
| publish | функція | Стан сесії | Markdown-звіт | report |
| reject | функція | Причина відмови | Повідомлення користувачу | – |

Граф системи: graph.png (джерело graph.mmd).
