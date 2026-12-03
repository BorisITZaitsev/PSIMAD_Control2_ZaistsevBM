# 🏛️ АИС «Налоговая инспекция» с мониторингом

### Prometheus + Grafana

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-informational)
![SQLite](https://img.shields.io/badge/DB-SQLite-003B57?logo=sqlite&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-metrics-E6522C?logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-dashboards-F46800?logo=grafana&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

Учебный проект: десктопная автоматизированная информационная система (Python + Tkinter + SQLite) для учёта **юридических лиц** и **видов деятельности (ОКВЭД)**, интегрированная с системой мониторинга.

Поддерживаются два способа запуска: **локальный** (с графическим интерфейсом) и **через Docker** (headless-режим для демонстрации сбора метрик).

---

## 📑 Содержание

- [Стек технологий](#-стек-технологий)
- [Способ 1: Локальный запуск (с GUI)](#-способ-1-локальный-запуск-с-gui)
- [Способ 2: Запуск через Docker (Headless)](#-способ-2-запуск-через-docker-headless)
- [Экспортируемые метрики](#-экспортируемые-метрики)
- [Структура проекта](#-структура-проекта)
- [Учётные записи по умолчанию](#-учётные-записи-по-умолчанию)

---

## 🛠 Стек технологий

| Область | Технология |
|---------|-----------|
| Язык | **Python 3.10+** |
| GUI | Tkinter (встроенный) |
| База данных | SQLite (встроенная) |
| Мониторинг | Prometheus, Grafana, библиотека `prometheus-client` |
| Контейнеризация | Docker, Docker Compose |

---

## 🚀 Способ 1: Локальный запуск (с GUI)

Позволяет работать с приложением через графический интерфейс и собирать метрики в реальном времени.

### 1️⃣ Подготовка окружения

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2️⃣ Наполнение базы тестовыми данными *(опционально)*

Чтобы графики ADP/ADRG не были пустыми, сгенерируйте историю за последние 30 дней.

> ⚠️ Выполняется **один раз** при **закрытом** приложении.

```bash
python src/seed_history.py
```

### 3️⃣ Запуск приложения

Запустите `src/main.py` из PyCharm или двойным кликом по `Запустить.bat` в корне проекта.

> 🔑 Логин по умолчанию: `admin`, пароль: `admin`

### 4️⃣ Запуск мониторинга

Для локального запуска используются исполняемые файлы Prometheus и Grafana.

1. Убедитесь, что `prometheus.exe` находится в вашей системе (путь прописан в `scripts/start-prometheus.bat`).
2. Убедитесь, что папка с `grafana.exe` находится в вашей системе (путь прописан в `scripts/start-grafana.bat`).
3. Запустите `scripts/start-prometheus.bat` — Prometheus будет доступен на <http://localhost:9090>.
4. Запустите `scripts/start-grafana.bat` — Grafana будет доступна на <http://localhost:3000> (`admin` / `admin`).
5. В Grafana добавьте источник данных (**Data Source**) Prometheus с URL: `http://localhost:9090`.

---

## 🐳 Способ 2: Запуск через Docker (Headless)

Разворачивает **три изолированных контейнера**: `app`, `prometheus`, `grafana`. Приложение работает без GUI, но генерирует все метрики и автоматически наполняет базу тестовыми данными при старте.

### 1️⃣ Запуск

Убедитесь, что Docker Desktop запущен, и выполните в корне проекта:

```bash
docker compose up -d --build
```

### 2️⃣ Доступ к сервисам

| Сервис | Адрес | Доступ |
|--------|-------|--------|
| 📈 Приложение (метрики) | <http://localhost:8000/metrics> | — |
| 🔥 Prometheus | <http://localhost:9090> | — |
| 📊 Grafana | <http://localhost:3000> | `admin` / `admin` |

> ⚠️ **Важно для Grafana в Docker**
>
> При добавлении источника данных в Grafana (в режиме Docker) укажите URL: `http://prometheus:9090` (имя сервиса в Docker Compose).
> Если Grafana запущена локально (Способ 1), используйте `http://localhost:9090`.

### 3️⃣ Остановка

```bash
docker compose down
```

Чтобы удалить также данные (включая базу и настройки Grafana):

```bash
docker compose down -v
```

---

## 📊 Экспортируемые метрики

Приложение отдаёт следующие метрики по адресу `/metrics`:

| Метрика | Описание |
|---------|----------|
| `taxapp_current_session_seconds` | Длительность текущей сессии |
| `taxapp_avg_session_seconds{role}` | **AVD** — средняя длительность сессий по роли |
| `taxapp_avg_daily_entities` | **ADP** — среднесуточное добавление юрлиц за 30 дней |
| `taxapp_avg_daily_reports` | **ADRG** — среднесуточная генерация отчётов за 30 дней |
| `taxapp_entities_added_total{user, role}` | Счётчик добавленных юрлиц |
| `taxapp_reports_generated_total{report_type}` | Счётчик сгенерированных отчётов |
| `taxapp_report_generation_seconds{report_type}` | Гистограмма времени генерации отчётов |

---

## 📂 Структура проекта

```text
├── data/                     # База данных SQLite (создаётся автоматически)
├── scripts/                  # Конфигурации и bat-файлы
│   ├── prometheus.yml        # Конфиг для локального запуска (localhost:8000)
│   ├── prometheus-docker.yml # Конфиг для Docker (app:8000)
│   ├── start-prometheus.bat
│   └── start-grafana.bat
├── src/
│   ├── main.py               # Главное окно Tkinter (GUI)
│   ├── metrics.py            # Модуль сбора и экспорта метрик
│   ├── database.py           # Работа с БД и журналами метрик
│   ├── models.py             # Бизнес-логика (CRUD)
│   ├── reports.py            # Генерация отчётов
│   ├── seed_history.py       # Скрипт для генерации тестовых данных
│   └── headless_app.py       # Точка входа для Docker
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🔐 Учётные записи по умолчанию

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin` | администратор |
| `operator` | `operator` | оператор |

> ⚠️ После первого входа рекомендуется сменить пароли в разделе «Администрирование».