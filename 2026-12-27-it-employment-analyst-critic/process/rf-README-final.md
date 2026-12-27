# Редакция 3 отчёта об ИТ-занятости (27.12.2026, финал после ревью Критика)

Финальный отчёт: `reports/2026-12-27-it-employment-russia.html` (самодостаточный HTML + ECharts 5 с jsDelivr CDN; графики работают при доступе к CDN, все таблицы и выводы — офлайн).

## Пайплайн воспроизведения (порядок выполнения)
1. `python3 data/research-it-rf/verify_key_numbers.py` — независимая перепроверка 34 проверок по первичным PDF/HTML/DOCX и Whisper-транскрипту Маркова → `verification_results.json` (28 VERIFIED, 4 VERIFIED_WITH_CLARIFICATION, 1 VERIFIED_BASE_CORRECTED, 1 DATA_GAP_VERIFIED). `source_values_match=true` у 32 числовых проверок; у двух нечисловых (V31 и V33) поле `null`, результат в `ok_against_sources=true`. V13 включает сверку Habr 1059380 (I кв. 2026, ~1,2 млн).
2. `python3 data/research-it-rf/build_dataset_final.py` — собирает `dataset-final.json` из read-only базы ed2 (`data/it-employment/dataset.json` через `copy.deepcopy`) + проверенных первоисточников. База ed2 на диске не перезаписывается. В `sources_master_final` 39 карточек S1–S39 (S32 — исправленный YouTube `U1DBKNAMVY8` Сергея Маркова; S39 — Habr 1059380).
3. `python3 data/research-it-rf/build_report.py` — собирает `reports/2026-12-27-it-employment-russia.html` (17 ECharts-графиков, 21 таблица, 39 карточек источников, пустая заглушка `<section id="agent-metrics">` в конце — её заполняет только главный агент) и `final_report_inline.js`.
4. `python3 data/research-it-rf/validate_report.py` — `node --check`, исполнение inline JS с моком echarts (17 валидных option-объектов), Playwright-рендер desktop 1280 и mobile 390 (по 17 canvas, 0 page errors, 0 px переполнения), проверка внутренних якорей, отсутствия удалённой фабрикации B1 и пустоты заглушки `agent-metrics`. Пишет `final_validation.json`.

## Чем проверено после доработки
- Все 4 шага пайплайна выполнены без ошибок; результаты — `final_validation.json` и `analyst-summary.md`.
- Ключевые исправления ревью B1, M1, M2, M3, M4 и minor m1/m2 закрыты и зафиксированы в «Журнале честных исправлений» раздела 12 и в `analyst-summary.md`.

## Что осталось непроверенным (явно помечено в отчёте)
- Первичный PDF/.docx whitepaper Сбера не получен (HTTP 401/403 антибот-заглушки) — прогнозы 2030 / Tiny Teams / токеномика поданы строго на уровне 2 «по пересказу О. Бунина (24.05.2026 МСК)», отдельно от первичных KPI годового отчёта Сбера (ур. 1) и интервью Меньшова «Коммерсанту» от 07.07.2026 (ур. 1) и от оценки автора (ур. 3).
- Цитата Маркова 33:23–33:27 и контекст проверены по Whisper-транскрипту 27.12.2026 (бейдж «проверено 27.12.2026 по транскрипту»). Ограничения источника: расшифровка Whisper без диаризации, прямой YouTube curl — HTTP 000 (метаданные и транскрипт через knowledge-extraction), точная дата публикации видео локально не выгружена, таймкоды — по разметке владельца внутри сегмента 32:47.
- Публичного hh.индекса ИТ за сен–дек 2026 и П-4 за III кв. 2026 на 27.12.2026 нет (V33 — пробел данных, не интерполируется).
