# Система запису пацієнтів до лікарів клініки

## Таблиці

### branches

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| name | varchar(150) | ні |  |
| address | varchar(255) | ні |  |
| phone | varchar(30) | так |  |

### specialties

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| name | varchar(100) | ні |  |

### doctors

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| first_name | varchar(50) | ні |  |
| last_name | varchar(50) | ні |  |
| phone | varchar(30) | ні |  |

### doctor_specialties

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| doctor_id | integer | ні | PK, FK doctors.id |
| specialty_id | integer | ні | PK, FK specialties.id |

### doctor_schedules

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| doctor_id | integer | ні | FK doctors.id |
| branch_id | integer | ні | FK branches.id |
| day_of_week | smallint | ні |  |
| start_time | time | ні |  |
| end_time | time | ні |  |

### patients

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| first_name | varchar(50) | ні |  |
| last_name | varchar(50) | ні |  |
| phone | varchar(30) | ні |  |
| birth_date | date | так |  |

### appointments

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| patient_id | integer | ні | FK patients.id |
| doctor_id | integer | ні | FK doctors.id |
| branch_id | integer | ні | FK branches.id |
| scheduled_time | timestamp | ні |  |
| status | varchar(30) | ні |  |
| cancellation_reason | text | так |  |
| diagnosis | text | так |  |

### prescription_items

| Поле | Тип | NULL | Ключ |
| --- | --- | --- | --- |
| id | integer | ні | PK |
| appointment_id | integer | ні | FK appointments.id |
| medication_name | varchar(150) | ні |  |
| dosage | varchar(100) | ні |  |
| instructions | text | так |  |

## Індекси

- appointments (doctor_id, scheduled_time): Оптимізація пошуку зайнятих слотів лікаря та фільтрації прийомів за часом у розкладі.
- appointments (patient_id): Індексація зовнішнього ключа для швидкого доступу до історії записів пацієнта та запобігання блокуванням під час каскадних операцій.
- doctor_specialties (specialty_id): Індексація зовнішнього ключа для швидкого пошуку всіх лікарів із заданою спеціалізацією.
- doctor_schedules (doctor_id, day_of_week): Прискорення перевірки графіка роботи конкретного лікаря за днями тижня під час планування прийомів.
- prescription_items (appointment_id): Індексація зовнішнього ключа для швидкого отримання списку призначених препаратів для конкретного прийому.
- patients (phone): Швидкий пошук пацієнта за номером телефону оператором під час запису на прийом.

## Нормалізація: 3NF

Зауважень немає.

## Припущення

- Графік роботи лікарів є циклічним за днями тижня (від 1 до 7) із зазначенням конкретної філії клініки.
- Прийом містить статус (наприклад, 'заплановано', 'завершено', 'скасовано'), а діагноз заповнюється лікарем після проведення прийому.
- У разі скасування прийому статус змінюється на 'скасовано', а причина записується у відповідне поле запису.
- Ліки вказуються як позиції призначення з назвою та дозуванням, без необхідності окремого довідника медикаментів.
- Кожен запис на прийом чітко закріплений за певною філією, де ведеться прийом лікарем.

## Рішення

APPROVE, чернеток: 1, причина зупинки: approved.