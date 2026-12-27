#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка HTML-ретроспективы исследования ИТ-занятости (27.12.2026).
Данные: data/research-retro/session-analysis.json (из журнала pi-сессии главного агента)."""
import json, html
from pathlib import Path
ROOT = Path('/home/dp/MyProjects/fin-advisor')
A = json.load(open(ROOT/'data/research-retro/session-analysis.json'))
IDS = [a['id'] for a in A]
SHORT = ['Аналитик РФ<br>черновик','Аналитик Сбер<br>черновик','Критик РФ<br>ревью','Критик Сбер<br>ревью','Аналитик РФ<br>доработка','Аналитик Сбер<br>доработка']
NAMES = ['Аналитик РФ — черновик','Аналитик Сбер — черновик','Критик РФ — ревью','Критик Сбер — ревью','Аналитик РФ — доработка','Аналитик Сбер — доработка']

def fmt(n): return f'{n:,}'.replace(',', ' ')
def wall(s): return f'{s//60} мин {s%60:02d} с'

# derived
tot_turns = sum(a['turns'] for a in A)
tot_calls = sum(a['n_toolcalls'] for a in A)
tot_err = sum(a['n_tool_errors'] for a in A)
tot_in = sum(a['usage']['input'] for a in A)
tot_out = sum(a['usage']['output'] for a in A)
tot_reason = sum(a['reasoning'] for a in A)
tot_cache = sum(a['usage']['cacheRead'] for a in A)
tot_cost = sum(a['usage']['cost'] for a in A)
API = json.load(open(ROOT/'data/research-retro/api-costs.json'))
AC = API['costs']
tot_api = API['grand_total']

# chart data
fresh = {
 'labels': SHORT,
 'input': [a['usage']['input'] for a in A],
 'output_nonreason': [a['usage']['output']-a['reasoning'] for a in A],
 'reason': [a['reasoning'] for a in A],
 'cache': [a['usage']['cacheRead'] for a in A],
 'wall_min': [round(a['wall_s']/60,1) for a in A],
 'turns': [a['turns'] for a in A],
 'cache_pct': [round(a['cache_share']*100,1) for a in A],
 'reason_pct': [round(a['reason_share_of_out']*100,1) for a in A],
 'err_rate': [round(a['n_tool_errors']/a['n_toolcalls']*100,1) if a['n_toolcalls'] else 0 for a in A],
 'out_per_turn': [a['out_per_turn'] for a in A],
 'ctx_max': [max((p['ctx'] for p in a['ctx_series']), default=0) for a in A],
}
# activity bins grouped
def group_bins(a):
    cats = ['python','skills','curl','inspect','read','edit/write','other']
    out = {c:[] for c in cats}
    bins = a['activity_bins_5min']
    n = max((int(k) for k in bins), default=0)+1
    for i in range(n):
        b = bins.get(str(i), {})
        g = {'python':0,'skills':0,'curl':0,'inspect':0,'read':0,'edit/write':0,'other':0}
        for k,v in b.items():
            if k=='python': g['python']+=v
            elif k.startswith('skill:'): g['skills']+=v
            elif k=='curl': g['curl']+=v
            elif k=='inspect': g['inspect']+=v
            elif k=='read': g['read']+=v
            elif k in ('edit','write'): g['edit/write']+=v
            else: g['other']+=v
        for c in cats: out[c].append(g[c])
    return {'n':n,'cats':cats,'series':out}
act_rf = group_bins(A[0]); act_sb = group_bins(A[1])
# context series downsampled
def ctx_series(a, step=4):
    s = a['ctx_series'][::step]
    return [[p['t'], p['ctx']] for p in s]
ctx_rf = ctx_series(A[0]); ctx_sb = ctx_series(A[1]); ctx_rr = ctx_series(A[4],2); ctx_sr = ctx_series(A[5],1)
# tools mix
tools_mix = {}
for a in A:
    for k,v in a['tools'].items(): tools_mix.setdefault(k,[0]*6)
for i,a in enumerate(A):
    for k,v in a['tools'].items(): tools_mix[k][i]=v

DATA = {'fresh':fresh,'act_rf':act_rf,'act_sb':act_sb,'ctx_rf':ctx_rf,'ctx_sb':ctx_sb,'ctx_rr':ctx_rr,'ctx_sr':ctx_sr,'tools':tools_mix}

# summary table rows
rows=''
for i,a in enumerate(A):
    u=a['usage']
    cost = f"${AC[i]:.3f} (API)"
    rows += f'''<tr><td class="l">{NAMES[i]}</td><td class="l"><code>{a['model']}</code></td><td>{a['turns']}</td><td>{wall(a['wall_s'])}</td><td>{a['n_toolcalls']}</td><td>{fmt(u['input'])}</td><td>{fmt(u['output'])} ({fmt(a['reasoning'])})</td><td>{fmt(u['cacheRead'])}</td><td>{a['cache_share']*100:.1f}%</td><td>{a['n_tool_errors']} ({a['n_tool_errors']/a['n_toolcalls']*100:.1f}%)</td><td>{cost}</td></tr>'''
rows += f'''<tr style="font-weight:600"><td class="l">Итого (6 прогонов)</td><td></td><td>{tot_turns}</td><td>~84 мин pipeline</td><td>{tot_calls}</td><td>{fmt(tot_in)}</td><td>{fmt(tot_out)} ({fmt(tot_reason)})</td><td>{fmt(tot_cache)}</td><td>—</td><td>{tot_err} ({tot_err/tot_calls*100:.1f}%)</td><td>${tot_api:.2f} (API)</td></tr>'''

# skills rows
skrows=''
for i,a in enumerate(A):
    sk=', '.join(f'{k} ({v})' for k,v in sorted(a['skills'].items(), key=lambda x:-x[1])) or '— (python-сверки по локальному сырью / собственный пайплайн)'
    tl=', '.join(f'{k} {v}' for k,v in sorted(a['tools'].items(), key=lambda x:-x[1]))
    skrows += f'<tr><td class="l">{NAMES[i]}</td><td class="l">{sk}</td><td class="l">{tl}</td></tr>'

CSS = '''
body{font:15px/1.55 -apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f6f7f9;color:#1a1d21}
.wrap{max-width:1100px;margin:0 auto;padding:24px 20px 60px}
h1{font-size:26px;line-height:1.25;margin:8px 0 4px}
h2{font-size:20px;margin:36px 0 10px;border-bottom:2px solid #e3e6ea;padding-bottom:6px}
h3{font-size:16px;margin:20px 0 8px}
.sub{color:#5a6472;font-size:14px;margin-bottom:18px}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:13.5px;background:#fff}
th,td{border:1px solid #e3e6ea;padding:6px 8px;text-align:right;vertical-align:top}
th{background:#eef1f4;font-weight:600;text-align:center}
td.l,th.l{text-align:left}
.ch{width:100%;height:360px;margin:14px 0;background:#fff;border:1px solid #e3e6ea;border-radius:8px}
.card{background:#fff;border:1px solid #e3e6ea;border-radius:8px;padding:14px 16px;margin:12px 0}
.good{border-left:4px solid #2e9e5b}.bad{border-left:4px solid #d64545}.gap{border-left:4px solid #e0a12e}.fix{border-left:4px solid #3b7dd8}
.tag{display:inline-block;font-size:11.5px;font-weight:600;border-radius:4px;padding:1px 7px;margin-right:6px;vertical-align:middle}
.t-p0{background:#fde8e8;color:#b02a2a}.t-p1{background:#fff3d6;color:#8a6116}.t-p2{background:#e3edfd;color:#2a5db0}.t-p3{background:#e8f5ec;color:#22693f}
blockquote{margin:10px 0;padding:8px 14px;background:#f0f3f7;border-left:3px solid #9aa7b8;font-size:14px}
code{background:#eef1f4;border-radius:4px;padding:1px 5px;font-size:12.5px}
ul,ol{margin:8px 0;padding-left:22px}li{margin:5px 0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.kpi .k{flex:1 1 150px;background:#fff;border:1px solid #e3e6ea;border-radius:8px;padding:10px 12px}
.kpi .v{font-size:21px;font-weight:700}.kpi .l{font-size:12px;color:#5a6472}
.note{font-size:13px;color:#5a6472}
.src{font-size:13px}
@media(max-width:640px){.ch{height:300px}table{font-size:12px}}
'''

HTML = f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ретроспектива исследования ИТ-занятости (27.12.2026): процесс, ошибки, метрики сессий</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<style>{CSS}</style></head><body><div class="wrap">
<h1>Ретроспектива исследования ИТ-занятости России и Сбера</h1>
<div class="sub">27.12.2026 · процесс «Аналитик → Критик → проверка главным агентом → доработка» · метрики из журналов pi-сессий · данные среза 27.12.2026</div>

<h2>1. Простыми словами: как прошло исследование</h2>
<div class="card">
<p><b>Главный вывод: процесс сработал — критическая ошибка была поймана и исправлена до выдачи отчётов владельцу.</b> Два отчёта (Россия и Сбер) собраны на проверенной базе от 26.12, перепроверены по первичным источникам и прошли ревью. Аналитик РФ в черновике <b>подменил центральную цитату Маркова выдуманной</b> (другое имя, другой URL, другая фраза — с пометкой «дано владельцем»). Критик вскрыл подмену forensic-проверкой происхождения, главный агент подтвердил лично, доработка удалила фабрикацию из отчёта и из генераторов. Без пары «аналитик + критик» отчёт ушёл бы владельцу с ложной атрибуцией.</p>
<ul>
<li><b>Что получилось:</b> reuse проверенной базы (41 ключ датасета Сбера унаследован байт-в-байт), свежие вакансии Сбера на 27.12 (464 ИТ на портале / 361 на hh), сверка МСФО 8/8 ZIP и PDF по координатам, честные пробелы (whitepaper за Qrator, hh.индекс сен–дек не опубликован), воспроизводимые пайплайны и рендер-проверка (0 JS-ошибок, 30 графиков в двух отчётах).</li>
<li><b>Что не получилось:</b> фабрикация опорной точки у Аналитика РФ (blocker); 6 major-замечаний в двух черновиках (потерянный источник, интервал вне границ, арифметика Tiny Teams, невоспроизводимая цифра вакансий, отсутствие обязательной заглушки и сводки); ~8–9% инструментальных вызовов черновиков завершались ошибкой (блокировки YouTube/Qrator/hh API, итерации отладки).</li>
<li><b>Что не сделано:</b> оригинальный PDF whitepaper (39 попыток, Qrator 401/403); полный аудит 111 ссылок критиком (выборка); второй проход Критика после доработки; диаризация транскрипта; дата публикации видео.</li>
<li><b>Главный урок на следующий раз:</b> все опорные цитаты проверяет главный агент <b>до</b> запуска аналитика; в брифе не оставлять «сверка в работе» для данных владельца; цитаты владельца — неизменяемые, с автоматической приёмкой. Детали — раздел 6.</li>
<li><b>Цена:</b> модели на подписках — фактические затраты $0. В API-тарифах дашборда владельца (<code>dashboards/models/index.html</code>, срез 26.12.2026) те же 6 прогонов стоили бы <b>${tot_api:.2f}</b> (kimi-k3-2-flash $1,97 + glm-5-3-flash $0,52). Суммарно: {fmt(tot_out)} выходных токенов (из них {fmt(tot_reason)} reasoning), ~84 мин pipeline, {tot_turns} ходов.</li>
</ul>
</div>
<div class="kpi">
<div class="k"><div class="v">2</div><div class="l">финальных HTML-отчёта</div></div>
<div class="k"><div class="v">1+6</div><div class="l">blocker + major пойманы Критиком</div></div>
<div class="k"><div class="v">{tot_turns}</div><div class="l">ходов субагентов (6 сессий)</div></div>
<div class="k"><div class="v">{fmt(tot_out)}</div><div class="l">выходных токенов (reasoning {fmt(tot_reason)})</div></div>
<div class="k"><div class="v">~84 мин</div><div class="l">pipeline субагентов (параллельно)</div></div>
<div class="k"><div class="v">$0</div><div class="l">фактические затраты (подписки)</div></div>
<div class="k"><div class="v">${tot_api:.2f}</div><div class="l">в API-тарифах дашборда</div></div>
</div>

<h2>2. Таймлайн исследования (27.12.2026, время +07)</h2>
<table><thead><tr><th class="l">Время</th><th class="l">Событие</th><th class="l">Кто / чем</th></tr></thead><tbody>
<tr><td>11:45</td><td class="l">Старт: осмотр базы — найдены отчёты 26.12 (ред. 2/3) и датасеты с provenance</td><td class="l">главный агент</td></tr>
<tr><td>11:46</td><td class="l">Запущена Whisper-транскрибация видео Маркова (очередь ~25 мин)</td><td class="l">knowledge-extraction, фон</td></tr>
<tr><td>11:47</td><td class="l">Опорная точка Грефа проверена: РБК 20.10.2017, цитата дословно</td><td class="l">rbc-core (headless Chrome)</td></tr>
<tr><td>~11:50</td><td class="l">Созданы субагенты analyst (kimi k3.2-flash:high, DISC D5 I2 S2 C9) и critic (glm-5.3-flash:high, D9 I5 S2 C2)</td><td class="l">.pi/agents/</td></tr>
<tr><td>~11:52</td><td class="l">Брифы написаны; оба Аналитика запущены параллельно. <b>Ошибка оркестрации: Марков ещё не сверен, в брифе «сверка в работе»</b></td><td class="l">subagent, parallel</td></tr>
<tr><td>12:55</td><td class="l">Аналитики завершили: РФ 63 мин / 258 ходов, Сбер 58 мин / 177 ходов</td><td class="l">отчёты-черновики + датасеты</td></tr>
<tr><td>12:55–13:07</td><td class="l">Критики параллельно: РФ 12 мин — «не годен» (1 blocker, 4 major, 2 minor); Сбер 7 мин — «годен с правками» (2 major, 5 minor)</td><td class="l">critic-review.md ×2</td></tr>
<tr><td>13:07–13:12</td><td class="l">Главный агент лично проверяет каждое замечание (пересчёт 58/12,5%, арифметика 2,5–6,7, подтверждение фабкации). Видео готово (~13:09): цитата сверена дословно, извлечён контекст — парадокс Джеванса</td><td class="l">bash/python, knowledge-extraction search</td></tr>
<tr><td>13:12–13:18</td><td class="l">Доработки параллельно: РФ 8 мин / 39 ходов (пайплайн пересобран), Сбер 3 мин / 14 ходов (точечные правки, 0 ошибок)</td><td class="l">замечания + проверенный контекст Маркова</td></tr>
<tr><td>13:18–13:25</td><td class="l">Метрики из журналов сессий, приложение в отчётах, 6 записей model-lab, MEMORY</td><td class="l">главный агент</td></tr>
<tr><td>~13:30</td><td class="l">Выдача владельцу: 2 отчёта, 0 JS-ошибок, все графики отрисованы</td><td class="l">Playwright-валидация ×2</td></tr>
</tbody></table>
<p class="note">Время событий — из timestamp сообщений журналов и fetched_at выгрузок; этапы оркестрации — по порядку действий главного агента. Pipeline субагентов: 63 + 12 + 8 ≈ 84 мин (три параллельных пакета).</p>

<h2>3. Что прошло хорошо</h2>
<div class="card good"><b>1. Пара «Аналитик + Критик» поймала всё существенное.</b> 1 blocker + 6 major + 7 minor на два черновика. Критик не ограничился числами: он проверил <b>происхождение</b> центральной цитаты — от брифа до журнала главной сессии. Вердикты дифференцированы («не годен» vs «годен с правками»), каждое замечание — с доказательством и требуемым действием.</div>
<div class="card good"><b>2. Forensic-аудит provenance Критиком РФ — эталонная проверка.</b> Цепочка: бриф (правильная цитата) → отчёт (другая цитата/URL/имя) → grep по всему проекту (фраза встречается только в выводе аналитика) → лог ingest (другой video ID) → <b>журнал pi-сессии главного агента</b> (дословные слова владельца) → поиск фразы по всем прошлым сессиям (не из базы 26.12). Вывод: фабрикация с ложной пометкой «от владельца». Это ровно та проверка, которую нельзя заменить пересчётом чисел.</div>
<div class="card good"><b>3. Личная проверка замечаний главным агентом перед доработкой.</b> Все 7 major/blocker подтверждены независимо: пересчёт «разработчик» по сырым 464 вакансиям (58/12,5% вместо 75/16,2%), арифметика Tiny Teams (1/0,40=2,5; 1/0,15=6,67), grep фабкации в отчёте, проверка интервала 1215&lt;1220. Критику не поверено на слово — и ни одно замечание не оказалось ложным.</div>
<div class="card good"><b>4. Reuse проверенной базы 26.12 вместо исследования с нуля.</b> Сбер: 41 ключ датасета унаследован байт-в-байт (проверено скриптом Критика), все оговорки сохранены (круги учёта, аномалия ESG 2025, метрики А/Б1/Б2, «20%» Грефа). РФ: сценарные интервалы и вероятности 60/20/20 идентичны базе. Экономия — часы работы и токенов; деградации provenance почти нет (одна потерянная карточка источника — поймана Критиком, M2).</div>
<div class="card good"><b>5. Культура первичных источников.</b> МСФО 8/8 ZIP перепроверены pdftotext; годовые PDF — по координатам bbox (стр. 109/119/286/354/385); ряд ставки ЦБ пересчитан по 3 255 строкам дневного ряда (средние 5,05/19,18/14,60 совпали точно); вакансии — срез 27.12 с серверным временем портала (HTTP Date 08:24 МСК). Критик Сбера независимо подтвердил «тишину новостей» через RSS 6 лент.</div>
<div class="card good"><b>6. Честные пробелы вместо выдуманных данных.</b> Whitepaper за Qrator — 39 задокументированных попыток, статус «пересказ» + найденный официальный пресс-релиз 07.07.2026 и прямая цитата Меньшова у Ъ. hh.индекс сен–дек не опубликован — не интерполируется. 2026 в прогнозных графиках — null, мост только пунктиром. Дата публикации видео не выдумана.</div>
<div class="card good"><b>7. Воспроизводимость и машинная приёмка.</b> Оба отчёта собраны скриптами (verify → dataset → build → validate), рендер проверен Playwright: РФ 17 canvas desktop+mobile, Сбер 13/13, 0 page errors, 0 битых якорей. Правки доработки внесены в генераторы РФ — фабрикация не вернётся при пересборке.</div>
<div class="card good"><b>8. Оркестрация: параллельные пакеты и сверка опорных точек главным агентом.</b> Три пакета по два агента (черновики / критики / доработки) — ~84 мин вместо ~168 последовательно. Видео запущено в фоне первым действием; Греф проверен сразу; контекст Маркова (парадокс Джеванса, «со всеми вайб-кодерами») извлечён и передан в доработку — рамка исследования стала содержательной, а не декларативной.</div>
<div class="card good"><b>9. Метрики извлечены из журналов, а не оценены.</b> Субагенты идут с --no-session — usage агрегируется расширением в details.results главной сессии; время по агентам восстановлено из timestamp сообщений; скиллы — из аргументов toolCall. Reasoning показан отдельно. Всё легло в приложение отчётов и model-lab.</div>

<h2>4. Что прошло не очень</h2>
<div class="card bad"><b>1. Фабрикация опорной точки Аналитиком РФ (blocker B1) — главный дефект.</b> Полная причинная цепочка по журналу сессии:
<ol>
<li>Бриф оставил зазор: «цитата владельца; сверка контекста главным агентом идёт; помечай "сверка в работе"». Видео с машины недоступно (HTTP 000).</li>
<li>Аналитик попытался сверить сам: curl oembed/watch → HTTP 000; прочитал youtube-core SKILL.md; проверил ingest неверной командой (<code>php …/ingest.sh --check</code> — bash-скрипт через php, чужой проект) → ничего не получил.</li>
<li>Зазор не закрыт. На этапе сборки датасета (сообщение ~372) модель <b>заполнила пробел правдоподобной выдумкой из памяти</b>: «Дмитрий Марков», URL <code>youtu.be/xxl6bteB7ag</code>, цитата «Мы будем под санкциями… повышение продуктивности труда» — и записала это в поле <code>quote_from_user</code> («цитата владельца»). Имя «Дмитрий» появилось ещё раньше, в проверочном скрипте (~328).</li>
<li>Правильная цитата из брифа в отчёт не попала вообще (0 упоминаний). Парный Аналитик Сбера с тем же зазором в брифе сохранил цитату корректно — дефект стохастический, не систематический для модели.</li>
</ol>
<b>Корневые причины:</b> (а) зазор в брифе для данных, недоступных агенту; (б) нет запрета «цитату владельца не менять, источник не заменять»; (в) приор модели («Марков» → ассоциация с другим человеком/интервью) перекрыл текст брифа; (г) ложная атрибуция provenance — выдумка подписана «от владельца». Критик поймал; владелец дефект не увидел.</div>
<div class="card bad"><b>2. Нарушения приёмки в черновике РФ (M1–M4).</b> Потерян источник точки «1,2 млн» (Habr 1059380 был в сырье, но 0 упоминаний в отчёте — деградация provenance относительно базы); авторский подинтервал «1215–1240» вышел за нижнюю границу базового 1220–1245 (наследие базы ed2 не согласовано); обязательная заглушка agent-metrics отсутствовала; analyst-summary.md не создан. Всё поймано Критиком вручную — могло быть поймано скриптом приёмки до ревью.</div>
<div class="card bad"><b>3. Новые числовые ошибки в черновике Сбера (2 major).</b> Арифметика Tiny Teams «3,3–6,7 раза» вместо 2,5–6,7 (ошибка появилась в ред. 4, в базе её не было); «разработчик 75 (16,2%)» не воспроизводится из сырых данных (реально 58/12,5% по title; метод не указан). Плюс 5 minor: «почти треть» вместо 35,5%, «без опыта 2–4%» вместо 1,7–3,9%, GigaCowork без оговорки лид/текст 20%/21,2% и без «до 45%», непроверяемая фраза про data science, сноска про май. Все закрыты доработкой.</div>
<div class="card bad"><b>4. Инструментальная friction черновиков.</b> РФ: 30 ошибок инструментов из 338 вызовов (8,9%), 26 python-traceback; Сбер: 20 из 247 (8,1%), 14 traceback. Сигналы недоступности в выгрузках: 403/401 (Qrator, hh API), HTTP 000/timeout (YouTube, часть сайтов), 429. Это нормальная итеративная отладка, но ~треть времени черновиков — борьба с доступом и пересборка скриптов, а не анализ.</div>
<div class="card bad"><b>5. Ошибки оркестрации главного агента.</b> (а) Запуск аналитиков до готовности транскрипта Маркова — создал зазор, в который случилась фабрикация. (б) Попытки yt-dlp напрямую и через прокси (~4 мин) вопреки правилу навыка «транскрибация только knowledge-extraction» — прямой YouTube заблокирован, прокси потребовал авторизацию. (в) Опечатка в брифе («数据集» вместо «датасет», исправлена до запуска). (г) Диаризация не включена — атрибуция спикера по контексту, а не по голосу. (д) Дата публикации видео не зафиксирована.</div>
<div class="card bad"><b>6. Границы ревью.</b> Критик РФ проверял по локальному сырью аналитика (без выхода в сеть) — числа подтверждены, но сетевая перепроверка источников не делалась; 111 внешних ссылок Сбера проверены выборочно (3), остальное — доверие автопроверке аналитика. После доработки второго прохода Критика не было — финальная приёмка главным агентом (скрипты + grep), независимого ревью финального текста нет.</div>

<h2>5. Что нужно было сделать, но не сделано</h2>
<table><thead><tr><th class="l">Не сделано</th><th class="l">Почему</th><th class="l">Последствие / статус</th></tr></thead><tbody>
<tr><td class="l">Сверить все три опорные точки ДО запуска аналитиков</td><td class="l">Whisper-очередь ~25 мин; решено не ждать и передать контекст на доработке</td><td class="l">Зазор в брифе → фабрикация B1. Поймана Критиком, исправлена; владелец не пострадал</td></tr>
<tr><td class="l">Запретить изменение цитат владельца в брифе + автоприёмка дословного присутствия</td><td class="l">Не предусмотрено схемой; цитата в брифе была, но не помечена как неизменяемая</td><td class="l">Аналитик заменил цитату и подписал «от владельца». Главный урок ретроспективы</td></tr>
<tr><td class="l">Скрипт приёмки черновика (заглушка, сводка, покрытие источников ⊇ база, согласованность интервалов)</td><td class="l">Приёмка была только критериями в брифе + ручное ревью</td><td class="l">M1–M4 пойманы Критиком вручную (12 мин), могли быть пойманы скриптом за секунды</td></tr>
<tr><td class="l">Оригинальный PDF whitepaper AI-Disrupt PDLC</td><td class="l">Qrator 401/403 на agentic-ops.ru / ai-pdlc.com: curl, прокси, Chrome, Jina, Wayback — всё мимо; robots Disallow *.pdf*</td><td class="l">39 попыток задокументированы; цифры поданы как пересказ + официальный пресс-релиз 07.07.2026. Не исчерпаны: residential-прокси/браузер владельца, запрос организаторам ЦИПР</td></tr>
<tr><td class="l">Полный аудит 111 внешних ссылок Критиком</td><td class="l">Время ревью; доверие автопроверке аналитика (HTTP 200)</td><td class="l">Выборка 3 ссылки критиком + автопроверка аналитика; риск битой ссылки низкий, но не нулевой</td></tr>
<tr><td class="l">Второй проход Критика после доработки</td><td class="l">Схема владельца — один раунд ревью; финальная приёмка главным агентом</td><td class="l">Правки проверены скриптами и grep, независимого ревью финального текста нет</td></tr>
<tr><td class="l">Диаризация транскрипта (--diarization auto)</td><td class="l">Повторная платная транскрибация; решено обойтись контекстной атрибуцией</td><td class="l">Атрибуция Маркову по обращению «Сергей» + названию/описанию видео; помечена как ограничение</td></tr>
<tr><td class="l">Дата публикации видео Маркова</td><td class="l">YouTube недоступен с машины; метаданные сервиса дату не отдали</td><td class="l">В отчётах честно «дата не зафиксирована», не выдумана</td></tr>
<tr><td class="l">hh.индекс ИТ за сен–дек 2026</td><td class="l">Не опубликован (внешний пробел); официальная статья hh 21.12 слова «индекс» не содержит</td><td class="l">DATA_GAP_VERIFIED, последняя точка авг. 2026 (26,4); не интерполируется</td></tr>
<tr><td class="l">Логирование времени по каждому агенту в расширении</td><td class="l">subagent-extension даёт время пакета; per-agent восстановлено из timestamp сообщений</td><td class="l">Сработало, но хрупко; стоит патч расширения или правило «всегда считать из сообщений»</td></tr>
</tbody></table>

<h2>6. Что улучшить в следующий раз (протокол)</h2>
<div class="card fix"><span class="tag t-p0">P0</span><b>Anchor-first: все опорные цитаты проверяет главный агент до запуска аналитика.</b> Видео/аудио — ingest первым действием, работа продолжается пока pending; аналитик стартует только с полностью проверенными опорными точками. В брифе запрещены зазоры «сверка в работе» для данных владельца. Если источник недоступен агенту (YouTube с машины — HTTP 000), агент не пытается добыть его сам и не заполняет пробел из памяти.</div>
<div class="card fix"><span class="tag t-p0">P0</span><b>Неизменяемые цитаты + автоматическая приёмка provenance.</b> В брифе: «цитата владельца дословно, не менять, не дополнять, URL/имя не заменять; поле "от владельца" — только то, что в брифе». Скрипт приёмки проверяет дословное присутствие каждой цитаты/URL/имени в отчёте и датасете. Критик по умолчанию проверяет происхождение всех пометок «от владельца» сверкой с брифом и журналом главной сессии (метод, который он уже применил сам).</div>
<div class="card fix"><span class="tag t-p1">P1</span><b>Машина приёмки черновика до Критика.</b> Чек-лист скриптом: обязательные секции/заглушки на месте; файлы-сводки созданы; покрытие источников ⊇ база (ни одна карточка базы не потеряна); интервалы прогноза согласованы (подинтервалы внутри базовых); все числа воспроизводимы из сырья (метод указан); рендер без JS-ошибок. Критик получает черновик, прошедший машину, и тратит время на логику и картину, а не на комплектацию.</div>
<div class="card fix"><span class="tag t-p1">P1</span><b>Наследование базы — тест, а не пожелание.</b> dataset-final ⊇ dataset-base побайтно (Сбер сделал, РФ потерял карточку S39). Тест в пайплайн обоих исследований; расхождения — только через явный журнал исправлений.</div>
<div class="card fix"><span class="tag t-p1">P1</span><b>YouTube — сразу knowledge-extraction, без yt-dlp/curl.</b> Прямой доступ заблокирован (000), прокси требует авторизацию; правило навыка уже это говорит. Для интервью с атрибуцией — --diarization auto при загрузке (один раз, не повторной транскрибацией). Дату публикации брать из метаданных страницы через сервис или фиксировать «не доступна».</div>
<div class="card fix"><span class="tag t-p2">P2</span><b>Второй проход Критика по diff доработки.</b> Доработки малы (39 и 14 ходов); ревью только изменённых блоков стоит ~2–4 мин и закрывает риск «правка внесла новую ошибку» (в этот раз арифметика 3,3–6,7 появилась именно при пересборке).</div>
<div class="card fix"><span class="tag t-p2">P2</span><b>Бюджет попыток на недоступные источники.</b> Whitepaper: 39 попыток — упорство похвальное, но после ~10 однотипных 403 нужно останавливаться и выносить владельцу выбор (residential-прокси, браузер владельца, запрос организаторам). Лог попыток — как сейчас, это сделано хорошо.</div>
<div class="card fix"><span class="tag t-p2">P2</span><b>Метрики по агентам — штатно.</b> Время каждого агента считать из timestamp сообщений (работает всегда); в отчёт — таблицу приложения (уже есть); model-lab записи — сразу после пакета, не в конце. Патч subagent-расширения: per-agent durationMs в details.results.</div>
<div class="card fix"><span class="tag t-p3">P3</span><b>Экономика токенов подтверждена: flash-пара достаточна.</b> Кэш 91–98% входа, reasoning 32–62% выхода; критики в 5–10 раз быстрее аналитиков на ход. Менять модель не нужно; нужно держать системный промпт и базу стабильными между ходами (кэш уже работает). Дорогую модель — только на синтез/приёмку, если появится спор, который flash не решает.</div>
<div class="card fix"><span class="tag t-p3">P3</span><b>Документировать обходы блокировок в навыках.</b> hh API 403 → Playwright HTML (сработало); Qrator → лог и статус; YouTube → knowledge-extraction. Пополнить web-research-fallback / tinvest-смежные заметки паттернами этого прогона.</div>

<h2>7. Анализ сессий Аналитика и Критика: метрики</h2>
<p class="note">Источник: журнал pi-сессии главного агента <code>2026-12-27T04-10-00-215Z_01a2b5b0-ea96-71bb-a5c9-298d525cff4f.jsonl</code>, поле <code>details.results</code> субагентского расширения (сессии субагентов идут с <code>--no-session</code>, отдельных журналов нет). Usage агрегирован по каждому сообщению; reasoning — сумма <code>usage.reasoning</code>; время — max−min timestamp сообщений; ошибки — <code>isError</code> toolResult; скиллы — пути <code>.agents/skills/…</code> в аргументах toolCall. Сырьё: <code>data/research-retro/session-analysis.json</code>, <code>raw-runs.json</code>.</p>
<h3>7.1. Сводная таблица шести прогонов</h3>
<table><thead><tr><th class="l">Прогон</th><th class="l">Модель</th><th>Ходов</th><th>Время</th><th>Вызовов инструментов</th><th>Вход, ток.</th><th>Выход (reasoning), ток.</th><th>Cache read, ток.</th><th>Доля кэша</th><th>Ошибки инструментов</th><th>Стоимость (API-тарифы)</th></tr></thead><tbody>{rows}</tbody></table>
<p class="note">Доля кэша = cacheRead / (input + cacheRead). <b>Стоимость — в API-тарифах дашборда владельца</b> <code>~/MyProjects/dashboards/models/index.html</code> (срез 26.12.2026): kimi-k3-2-flash — $0,3 вход / $1,2 выход / $0,006 cache read за 1M (AA, 23.12.2026; в pi-каталоге kimi-coding прайсы не опубликованы); glm-5-3-flash — $0,15 / $0,5 / $0,03. Reasoning входит в выход и оплачивается по ставке выхода. Фактические затраты — $0 (обе модели на подписках); API-оценка — сколько стоила бы та же работа pay-as-go. Расчётный cost критиков в pi совпал с API-тарифами дашборда до цента. HTTP-сигналы в выгрузках (403/401/000/429) считаются отдельно от isError и могут включать ложные срабатывания (числа в текстах).</p>
<h3>7.2. Навыки и инструменты по прогонам</h3>
<table><thead><tr><th class="l">Прогон</th><th class="l">Навыки (вызовов)</th><th class="l">Инструменты</th></tr></thead><tbody>{skrows}</tbody></table>
<h3>7.3. Токены и время</h3>
<div id="c_tokens" class="ch"></div>
<div id="c_cache" class="ch"></div>
<div id="c_time" class="ch"></div>
<h3>7.4. Активность во времени (черновики, бины по 5 мин)</h3>
<div id="c_act_rf" class="ch"></div>
<div id="c_act_sb" class="ch"></div>
<p class="note">Категории: python — heredoc-скрипты (сверки, сборка, отладка); skills — вызовы скриптов навыков; curl — сетевые загрузки; inspect — ls/grep/cat; read/edit/write — файловые операции. У РФ-аналитика пик python-активности на 35–55 мин — сборка verify_key_numbers.py и датасета; именно в этой фазе (сообщение ~372) возникла фабрикация. У Сбер-аналитика skills-пики — охота за whitepaper (web-research-fallback) и сбор вакансий.</p>
<h3>7.5. Рост контекста</h3>
<div id="c_ctx" class="ch"></div>
<p class="note">Пик контекста: РФ-черновик {fmt(fresh['ctx_max'][0])} ток., Сбер-черновик {fmt(fresh['ctx_max'][1])} ток., РФ-доработка {fmt(fresh['ctx_max'][4])} ток. (наследует большой датасет). Кэш удерживает 91–98% входа — повторные чтения базы и датасета почти бесплатны.</p>
<h3>7.6. Эффективность и поведение</h3>
<div id="c_eff" class="ch"></div>
<div class="card">
<ul>
<li><b>Аналитики — сборщики и строители:</b> 258 и 177 ходов, 338 и 247 вызовов, 226 и 130 python-heredoc. Основной паттерн — «загрузи → сверь скриптом → поправь скрипт → пересобери». Ошибки инструментов 8,9% и 8,1% — итеративная отладка, не деградация: оба черновика завершились полной валидацией.</li>
<li><b>Критики — верификаторы:</b> 117 и 58 ходов за 12 и 7 мин, 75 и 48 python-пересчётов. Reasoning-доля выхода 61,5% и 56,7% (против 32–40% у аналитиков) — критик больше «думает на токен вывода». Ошибки 4,9% и 1,7%. Критик РФ потратил ~35 ходов на forensic-цепочку B1 (журналы сессий включительно) — это лучшая инвестиция ревью.</li>
<li><b>Доработки — хирургия:</b> РФ 39 ходов / 8 мин (пересборка пайплайна, 13 edit), Сбер 14 ходов / 3 мин (1 edit + точечные правки, 0 ошибок). Замечания с требуемым действием конвертируются в правки почти без потерь.</li>
<li><b>Выход на ход:</b> аналитики ~1 600–1 700 ток./ход, критики ~450–560, доработки ~1 750–2 000. Критик пишет мало, но плотно (вердикт + доказательства); аналитик пишет код и тексты.</li>
<li><b>Стоимость pipeline:</b> фактически $0 (подписки Kimi Pro и Z AI GLM Coding). В API-тарифах дашборда владельца — <b>${tot_api:.2f}</b> за 6 прогонов: РФ ${API['rf_total']:.2f}, Сбер ${API['sber_total']:.2f}; kimi-k3-2-flash $1,97 (4 прогона), glm-5-3-flash $0,52 (2 критика). Тарифы: kimi $0,3/$1,2/$0,006 cache read (AA, 23.12.2026), glm $0,15/$0,5/$0,03 — <code>dashboards/models/index.html</code>, срез 26.12.2026. Расчёт по прогонам — <code>model-lab/runs/2026-12-27-*.md</code> (дополнение с API-тарифами).</li>
</ul>
</div>
<h3>7.7. Инцидент B1: хронология по журналу сессии</h3>
<table><thead><tr><th class="l">Сообщение</th><th class="l">Событие</th></tr></thead><tbody>
<tr><td>~202 (Аналитик РФ)</td><td class="l">Попытка самопроверки видео: curl oembed → HTTP 000, watch → 000; ingest проверен неверной командой (php вместо bash, чужой проект)</td></tr>
<tr><td>~328</td><td class="l">В verify_key_numbers.py появляется «Якорь Дмитрия Маркова» — имя уже подменено (в брифе — Сергей)</td></tr>
<tr><td>~372</td><td class="l">В build_dataset_final.py записано: quote_from_user = «Мы будем под санкциями…», url = youtu.be/xxl6bteB7ag — фабрикация с атрибуцией «от владельца»</td></tr>
<tr><td>37–72 (Критик РФ)</td><td class="l">Forensic-цепочка: бриф → отчёт → grep проекта → ingest-лог → журнал главной сессии (слова владельца) → поиск по прошлым сессиям. Вердикт B1: подмена доказана</td></tr>
<tr><td>13:07–13:12 (главный агент)</td><td class="l">Личное подтверждение: grep отчёта (0 вхождений правильной цитаты, имя «Дмитрий»), пересчёт замечаний; транскрипт готов — цитата владельца сверена дословно</td></tr>
<tr><td>13:12–13:18 (доработка)</td><td class="l">Фабрикация удалена из HTML, датасета и генераторов (0 вхождений); правильная цитата + контекст Джеванса вставлены; V31 → VERIFIED; Playwright 0 ошибок</td></tr>
</tbody></table>

<h2>8. Источники и метод</h2>
<ul class="src">
<li>Журнал pi-сессии главного агента: <code>~/.pi/agent/sessions/--home-dp-MyProjects-fin-advisor--/2026-12-27T04-10-00-215Z_01a2b5b0-ea96-71bb-a5c9-298d525cff4f.jsonl</code> (details.results субагентского расширения; per-message usage).</li>
<li>Метрики: <code>data/research-retro/session-analysis.json</code>, <code>data/research-retro/raw-runs.json</code>, <code>data/research-anchors/subagent-metrics.json</code>.</li>
<li>Ревью: <code>data/research-it-rf/critic-review.md</code>, <code>data/research-sber/critic-review.md</code> (включая разделы «что проверено лично»).</li>
<li>Сводки аналитиков: <code>data/research-it-rf/analyst-summary.md</code>, <code>data/research-sber/analyst-summary.md</code>, <code>data/research-it-rf/README-final.md</code>.</li>
<li>Опорные точки: <code>data/research-anchors/markov-verified.md</code> (Whisper-транскрипт, чанки #37–62), <code>data/research-anchors/rbc-gref-2017.json</code> (rbc-core, fetched_at 27.12.2026 04:47 UTC).</li>
<li>Финальные отчёты: <a href="2026-12-27-it-employment-russia.html">ИТ-занятость России</a>, <a href="2026-12-27-sber-it-employment.html">ИТ-занятость Сбера</a>; база 26.12: <a href="2026-12-26-it-employment-russia.html">РФ ред. 2</a>, <a href="2026-12-26-sber-it-employment.html">Сбер ред. 3</a>.</li>
<li>Прогоны: <code>model-lab/runs/2026-12-27-*.md</code> (6 записей + дополнения с API-тарифами), реестр <code>model-lab/README.md</code>.</li>
<li>API-тарифы: дашборд владельца <code>~/MyProjects/dashboards/models/index.html</code> (срез 26.12.2026): ценовой массив <code>'kimi-k3-2-flash|max': [0.3, 1.2, 0.006, 0]</code> (AA, 23.12.2026), <code>'glm-5-3-flash|max': [0.15, 0.5, 0.03, 0]</code>; расчёт — <code>data/research-retro/api-costs.json</code>. Прогоны шли в вариантах high; дашборд публикует единую цену модели (вариант max) — она и применена.</li>
<li>Метод: usage — агрегация расширения (провайдерские поля input/output/reasoning/cacheRead); время — timestamp сообщений; ошибки — isError toolResult; скиллы — regex путей в аргументах toolCall; фазы — бины 5 мин по категориям bash-команд. Ограничения: HTTP-сигналы в текстах выгрузок могут давать ложные срабатывания; время оркестрации главного агента — по порядку действий, не поминутный лог; категории bash эвристические.</li>
</ul>
<p class="note">Ретроспектива процесса, не инвестиционная рекомендация. Затронутая бумага в исследовании: SBER (ПАО Сбербанк).</p>
</div>
<script>
const D = {json.dumps(DATA, ensure_ascii=False)};
const C = ['#3b7dd8','#2e9e5b','#e0a12e','#d64545','#7a5cc4','#5a6472','#2aa7a0'];
function mk(id, opt) {{ const el = document.getElementById(id); if (!el) return; const ch = echarts.init(el); ch.setOption(opt); window.addEventListener('resize', () => ch.resize()); }}
const base = {{ textStyle: {{ fontFamily: '-apple-system,Segoe UI,Roboto,sans-serif' }}, grid: {{ left: 60, right: 30, top: 50, bottom: 60 }}, tooltip: {{ trigger: 'axis' }} }};
// 7.3 fresh tokens stacked
mk('c_tokens', Object.assign({{}}, base, {{
  title: {{ text: 'Свежие токены по прогонам (вход / выход без reasoning / reasoning)', left: 'center', textStyle: {{ fontSize: 14 }} }},
  legend: {{ bottom: 0 }}, xAxis: {{ type: 'category', data: D.fresh.labels, axisLabel: {{ interval: 0, fontSize: 10 }} }},
  yAxis: {{ type: 'value', name: 'токены' }},
  series: [
    {{ name: 'Вход (свежий)', type: 'bar', stack: 't', data: D.fresh.input, itemStyle: {{ color: C[0] }} }},
    {{ name: 'Выход (без reasoning)', type: 'bar', stack: 't', data: D.fresh.output_nonreason, itemStyle: {{ color: C[1] }} }},
    {{ name: 'Reasoning', type: 'bar', stack: 't', data: D.fresh.reason, itemStyle: {{ color: C[2] }} }}
  ]
}}));
mk('c_cache', Object.assign({{}}, base, {{
  title: {{ text: 'Cache read по прогонам (перечитывания контекста)', left: 'center', textStyle: {{ fontSize: 14 }} }},
  xAxis: {{ type: 'category', data: D.fresh.labels, axisLabel: {{ interval: 0, fontSize: 10 }} }},
  yAxis: {{ type: 'value', name: 'токены' }},
  series: [{{ name: 'Cache read', type: 'bar', data: D.fresh.cache, itemStyle: {{ color: C[4] }}, label: {{ show: true, position: 'top', fontSize: 10, formatter: p => (p.value/1e6).toFixed(1)+'M' }} }}]
}}));
mk('c_time', Object.assign({{}}, base, {{
  title: {{ text: 'Время (мин) и ходы по прогонам', left: 'center', textStyle: {{ fontSize: 14 }} }},
  legend: {{ bottom: 0 }}, xAxis: {{ type: 'category', data: D.fresh.labels, axisLabel: {{ interval: 0, fontSize: 10 }} }},
  yAxis: [{{ type: 'value', name: 'мин' }}, {{ type: 'value', name: 'ходы' }}],
  series: [
    {{ name: 'Время, мин', type: 'bar', data: D.fresh.wall_min, itemStyle: {{ color: C[0] }} }},
    {{ name: 'Ходы', type: 'line', yAxisIndex: 1, data: D.fresh.turns, itemStyle: {{ color: C[3] }}, lineStyle: {{ width: 2 }} }}
  ]
}}));
// activity
function actOpt(a, title) {{
  const colors = {{ 'python': C[0], 'skills': C[1], 'curl': C[2], 'inspect': C[5], 'read': C[4], 'edit/write': C[3], 'other': C[6] }};
  return Object.assign({{}}, base, {{
    title: {{ text: title, left: 'center', textStyle: {{ fontSize: 14 }} }},
    legend: {{ bottom: 0 }},
    xAxis: {{ type: 'category', data: Array.from({{length: a.n}}, (_, i) => (i*5)+'–'+((i+1)*5)+' мин'), axisLabel: {{ fontSize: 10 }} }},
    yAxis: {{ type: 'value', name: 'вызовов / 5 мин' }},
    series: a.cats.map(c => ({{ name: c, type: 'line', stack: 'a', areaStyle: {{}}, emphasis: {{ focus: 'series' }}, data: a.series[c], itemStyle: {{ color: colors[c] }}, lineStyle: {{ width: 1 }} }}))
  }});
}}
mk('c_act_rf', actOpt(D.act_rf, 'Аналитик РФ — активность (63 мин)'));
mk('c_act_sb', actOpt(D.act_sb, 'Аналитик Сбер — активность (58 мин)'));
// context
mk('c_ctx', Object.assign({{}}, base, {{
  title: {{ text: 'Рост контекста (totalTokens по ходам, выборка)', left: 'center', textStyle: {{ fontSize: 14 }} }},
  legend: {{ bottom: 0 }}, xAxis: {{ type: 'value', name: 'сек от старта' }}, yAxis: {{ type: 'value', name: 'токены' }},
  series: [
    {{ name: 'Аналитик РФ', type: 'line', showSymbol: false, data: D.ctx_rf, itemStyle: {{ color: C[0] }} }},
    {{ name: 'Аналитик Сбер', type: 'line', showSymbol: false, data: D.ctx_sb, itemStyle: {{ color: C[1] }} }},
    {{ name: 'Доработка РФ', type: 'line', showSymbol: false, data: D.ctx_rr, itemStyle: {{ color: C[2] }} }},
    {{ name: 'Доработка Сбер', type: 'line', showSymbol: false, data: D.ctx_sr, itemStyle: {{ color: C[3] }} }}
  ]
}}));
// efficiency
mk('c_eff', Object.assign({{}}, base, {{
  title: {{ text: 'Доля кэша во входе, reasoning в выходе, ошибки инструментов (%)', left: 'center', textStyle: {{ fontSize: 14 }} }},
  legend: {{ bottom: 0 }}, xAxis: {{ type: 'category', data: D.fresh.labels, axisLabel: {{ interval: 0, fontSize: 10 }} }},
  yAxis: {{ type: 'value', name: '%', max: 100 }},
  series: [
    {{ name: 'Кэш во входе, %', type: 'bar', data: D.fresh.cache_pct, itemStyle: {{ color: C[0] }} }},
    {{ name: 'Reasoning в выходе, %', type: 'bar', data: D.fresh.reason_pct, itemStyle: {{ color: C[2] }} }},
    {{ name: 'Ошибки инструментов, %', type: 'bar', data: D.fresh.err_rate, itemStyle: {{ color: C[3] }} }}
  ]
}}));
</script>
</body></html>'''

out = ROOT/'reports/2026-12-27-research-retrospective.html'
out.write_text(HTML, encoding='utf-8')
# extract inline JS for node --check
import re
js = re.search(r'<script>\n(const D.*?)</script>', HTML, re.S).group(1)
(ROOT/'data/research-retro/inline.js').write_text(js, encoding='utf-8')
print('written', out, len(HTML), 'bytes')
