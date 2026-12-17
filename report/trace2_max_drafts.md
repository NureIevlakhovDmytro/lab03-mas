# База даних обліку та звітності продажів

## Таблиці

### regions

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| name | varchar(100) | ні |  |

### cities

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| region_id | integer | ні | FK regions.id |
| name | varchar(100) | ні |  |

### product_categories

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| name | varchar(100) | ні |  |

### products

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| category_id | integer | ні | FK product_categories.id |
| name | varchar(200) | ні |  |
| current_price | numeric(12, 2) | ні |  |

### customers

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| city_id | integer | ні | FK cities.id |
| name | varchar(200) | ні |  |

### sales

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | bigint | ні | PK |
| customer_id | integer | ні | FK customers.id |
| product_id | integer | ні | FK products.id |
| sale_date | date | ні |  |
| customer_name | varchar(200) | ні |  |
| city_name | varchar(100) | ні |  |
| region_name | varchar(100) | ні |  |
| product_name | varchar(200) | ні |  |
| category_name | varchar(100) | ні |  |
| price | numeric(12, 2) | ні |  |
| quantity | integer | ні |  |

## Індекси

- cities (region_id): Індекс для зовнішнього ключа region_id для оптимізації операцій з'єднання з таблицею regions та фільтрації міст за областю.
- products (category_id): Індекс для зовнішнього ключа category_id для прискорення вибірки товарів певної категорії та забезпечення швидкої перевірки цілісності даних.
- customers (city_id): Індекс для зовнішнього ключа city_id для прискорення пошуку та агрегації клієнтів за їхнім містом.
- sales (sale_date): Індекс для оптимізації фільтрації, сортування та побудови періодичних аналітичних звітів з продажів за діапазоном дат.
- sales (customer_id): Індекс для зовнішнього ключа customer_id для прискорення операцій з'єднання та вибірки історії покупок конкретного клієнта.
- sales (product_id): Індекс для зовнішнього ключа product_id для аналітики та контролю посилальної цілісності щодо куплених товарів.
- sales (region_name, sale_date): Складений індекс для прискорення агрегації та формування аналітичних звітів денормалізованої таблиці в розрізі регіонів та дат без JOIN.

## Нормалізація: 2NF

- Таблиця sales, колонки customer_name, city_name, region_name: наявна транзитивна функціональна залежність (id -> customer_id -> customer_name, city_name, region_name), де customer_id не є суперключем. Для приведення до 3NF слід видалити ці денормалізовані поля з таблиці sales та отримувати інформацію через JOIN із таблицями customers, cities та regions.
- Таблиця sales, колонки product_name, category_name: наявна транзитивна функціональна залежність (id -> product_id -> product_name, category_name), де product_id не є суперключем. Для приведення до 3NF слід вилучити ці колонки з таблиці sales та отримувати відповідні дані через зв'язок із таблицями products та product_categories.

## Припущення

- Таблиця продажів sales є денормалізованою та зберігає знімки текстових даних (назву клієнта, місто, область, назву товару, категорію) на момент продажу для побудови звітів без використання операцій JOIN.
- Зв'язки sales з таблицями customers та products збережені для підтримки посилальної цілісності з довідниками.
- Кожне місто належить тільки до однієї області, а кожен клієнт прив'язаний до одного міста проживання або реєстрації.
- Кожен товар у довіднику належить рівно до однієї категорії товарів.
- Ціна у таблиці sales відображає фактичну ціну реалізації одиниці товару на момент здійснення продажу.

## Рішення

REVISE, чернеток: 3, причина зупинки: max_drafts.

Невиконані зауваження:

- Таблиця sales порушує вимоги третьої нормальної форми (3NF) через наявність транзитивних функціональних залежностей від зовнішніх ключів customer_id та product_id до колонок customer_name, city_name, region_name, product_name та category_name.
- Для приведення схеми до 3NF вилучіть надлишкові денормалізовані колонки customer_name, city_name, region_name, product_name та category_name з таблиці sales, забезпечивши побудову звітності безпосередньо через зв'язки з таблицями customers, cities, regions, products та product_categories (або створивши відповідне представлення (VIEW) для звітів без ручних JOIN).