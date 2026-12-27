#!/usr/bin/env python3
# Сборка reports/2026-12-27-sber-it-employment.html из ред. 3 + результатов 27.12.2026
import json, re, sys
sys.path.insert(0, 'data/research-sber')
from html_sections_a import build_sections_1_6, esc
from html_sections_b import build_sections_5_11

ds = json.load(open('data/research-sber/dataset-final.json'))
vac = ds['task_b_vacancies_2026_12_27']
fc = ds['forecast_2027_2028_final']

js_funcs = []
def F(code):
    js_funcs.append(code)
    return f'@@JSF_{len(js_funcs)-1}@@'

C = {
    'blue': '#2f6fed', 'green': '#1e8e3e', 'red': '#c0392b',
    'orange': '#e6a700', 'purple': '#7b4fd8', 'teal': '#0e9aa7', 'gray': '#8a94a6'
}

base_opt = {
    'textStyle': {'fontFamily': '-apple-system,Segoe UI,Roboto,sans-serif'},
    'grid': {'left': 58, 'right': 30, 'top': 54, 'bottom': 62, 'containLabel': True},
    'tooltip': {'trigger': 'axis', 'confine': True}
}

def opt(**kw):
    d = dict(base_opt)
    # глубоко не копируем grid если переопределён
    d.update(kw)
    return d

charts = []

# 1. ИТ круги
charts.append(('c_circles_it', opt(
    grid={'left': 70, 'right': 30, 'top': 62, 'bottom': 92, 'containLabel': True},
    title={'text': 'Разные круги «ИТ Сбера» — нельзя складывать или ставить в один ряд', 'subtext': 'Все величины в тыс. человек, но у каждой свой периметр и дата (серый столбец — аномалия Data Book)', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}, 'formatter': F('''function(p){return p[0].name + '<br/>' + p[0].marker + ' <b>' + p[0].data.exact + '</b><br/><span style="font-size:11px;color:#667">Периметр/источник указан на оси ниже; круги пересекаются.</span>'}''')},
    xAxis={'type': 'category', 'data': ['ПАО ИТ\nData Book\n31.12.2025', 'Круг Меньшова\nзаявление\n29.10.2026', '«В Сбере» CNews\nоценка окт.\n2025', 'АО «СберТех»\nФНС среднегодовая\n2025 (юрлицо)', 'Data Book ИТ\nкомпаний группы\n2025 — АНОМАЛИЯ'], 'axisLabel': {'interval': 0, 'fontSize': 10}},
    yAxis={'type': 'value', 'name': 'тыс. чел.', 'min': 0},
    series=[{'type': 'bar', 'barWidth': 52, 'data': [
        {'value': 37.964, 'exact': '37 964 чел. (+11,55% г/г)', 'itemStyle': {'color': C['blue']}},
        {'value': 50, 'exact': '~50 тыс. «статична с 2024» (юрлица не раскрыты)', 'itemStyle': {'color': C['teal']}},
        {'value': 40, 'exact': '~40 тыс. ИТ банка по оценке CNews (вторичный источник)', 'itemStyle': {'color': C['orange']}},
        {'value': 4.084, 'exact': '4 084 чел. (среднегодовая за год по базе ФНС)', 'itemStyle': {'color': C['purple']}},
        {'value': 49.718, 'exact': '49 718 ИТ в ДЗО при общем штате этих ДЗО 37 241 — периметр искажён/не сопоставим', 'itemStyle': {'color': '#b0b7c3'}},
    ], 'label': {'show': True, 'position': 'top', 'formatter': F('''function(p){return ['37,96','~50','~40','4,08','49,72 (!)'][p.dataIndex]}'''), 'fontWeight': 600}}]
)))

# 2. МСФО vs ESG 2025/2026
charts.append(('c_circles_total', opt(
    grid={'left': 70, 'right': 30, 'top': 62, 'bottom': 70, 'containLabel': True},
    title={'text': 'Три числа «сколько всего сотрудников» на один момент/период — в тыс. чел.', 'subtext': 'ESG GRI 2-7 (на 31.12.2025) против МСФО FTE (на 31.12.2025 и на 30.09.2026). Разница 49,1 тыс. — компании МСФО вне ESG-периметра', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}},
    legend={'bottom': 0},
    xAxis={'type': 'category', 'data': ['ESG GRI 2-7\n(на 31.12.2025)', 'МСФО FTE\n(на 31.12.2025)', 'МСФО FTE\n(на 30.09.2026)'], 'axisLabel': {'interval': 0, 'fontSize': 11}},
    yAxis={'type': 'value', 'min': 0, 'max': 340, 'name': 'тыс. чел.'},
    series=[
        {'name': 'ПАО Сбербанк (GRI 2-7)', 'type': 'bar', 'stack': 'esg', 'itemStyle': {'color': C['blue']}, 'data': [205.459, 0, 0], 'label': {'show': True, 'formatter': '205,46'}},
        {'name': 'Компании группы в ESG', 'type': 'bar', 'stack': 'esg', 'itemStyle': {'color': '#8ab4f8'}, 'data': [37.241, 0, 0], 'label': {'show': True, 'formatter': '37,24'}},
        {'name': 'Штат группы по МСФО', 'type': 'bar', 'itemStyle': {'color': C['green']}, 'data': [None, 291.795, 286.771], 'label': {'show': True, 'position': 'top', 'formatter': F('''function(p){return p.dataIndex===1?'291,80 тыс.':'286,77 тыс.'}''')}}
    ]
)))

# 3. МСФО FTE
charts.append(('c_ifrs_fte', opt(
    title={'text': 'Штат группы по МСФО (полные штатные единицы, FTE) — только первичные отчёты', 'subtext': '31.12.2023 показан изолированно (не соединяется линией через нераскрытые кварталы 2024 года)', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    tooltip={'trigger': 'axis', 'valueFormatter': F('''function(v){return v==null?'нет в линии':v.toLocaleString('ru-RU')+' чел.'}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': ['31.12.2023', '31.12.2024', '31.03.2025', '30.06.2025', '30.09.2025', '31.12.2025', '31.03.2026', '30.06.2026', '30.09.2026'], 'axisLabel': {'fontSize': 11}},
    yAxis={'type': 'value', 'min': 280000, 'max': 313000, 'axisLabel': {'formatter': F('''function(v){return (v/1000).toFixed(0)+' тыс.'}''')}},
    series=[
        {'name': 'Непрерывный квартальный ряд с 31.12.2024', 'type': 'line', 'connectNulls': False, 'symbolSize': 8, 'lineStyle': {'width': 3, 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'data': [None, 308092, 299467, 295994, 294578, 291795, 289721, 287242, 286771], 'label': {'show': True, 'fontSize': 9, 'formatter': F('''function(p){if(p.dataIndex===1||p.dataIndex===5||p.dataIndex===8)return (p.value/1000).toFixed(1).replace('.',',')+' тыс.';return ''}''')}},
        {'name': '31.12.2023 — изолированная точка (без соединения через 2024)', 'type': 'line', 'connectNulls': False, 'data': [296585] + [None]*8, 'symbol': 'diamond', 'symbolSize': 15, 'lineStyle': {'opacity': 0}, 'itemStyle': {'color': C['orange']}, 'label': {'show': True, 'position': 'right', 'distance': 8, 'formatter': '296,6 тыс. (изолир.)', 'fontSize': 10, 'color': '#b45309'}}
    ]
)))

# 4. ESG GRI 2-7 2020–2025
yrs = ['2020', '2021', '2022', '2023', '2024', '2025']
gri_pao = [235062, 223451, 210661, 210753, 217000, 205459]
gri_dzo = [50493, 64415, 28179, 40111, 30423, 37241]
gri_tot = [285555, 287866, 238840, 250864, 247423, 242700]
charts.append(('c_esg_gri', opt(
    grid={'left': 78, 'right': 40, 'top': 96, 'bottom': 60, 'containLabel': True},
    title={'text': 'ESG-периметр GRI 2-7 на 31.12 (другой круг, НЕ МСФО): провал 2022 года — вывод 5 компаний', 'subtext': 'Пунктирное выделение между 2021 и 2022 — изменение состава отчёта в мае 2022 (АО «Новые возможности»), а не массовые увольнения', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'valueFormatter': F('''function(v){return v==null?'—':v.toLocaleString('ru-RU')+' чел.'}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': yrs},
    yAxis={'type': 'value', 'min': 0, 'max': 320000, 'axisLabel': {'formatter': F('''function(v){return (v/1000).toFixed(0)+' тыс.'}''')}},
    series=[
        {'name': 'Итого ESG «Группа Сбер»', 'type': 'line', 'data': gri_tot, 'symbolSize': 7, 'lineStyle': {'width': 3, 'color': C['purple']}, 'itemStyle': {'color': C['purple']}, 'label': {'show': True, 'fontSize': 9, 'formatter': F('''function(p){return (p.value/1000).toFixed(1).replace('.',',')}''')}},
        {'name': 'ПАО Сбербанк (без декретного отпуска)', 'type': 'line', 'data': gri_pao, 'itemStyle': {'color': C['blue']}},
        {'name': 'Компании группы, вошедшие в ESG', 'type': 'line', 'data': gri_dzo, 'itemStyle': {'color': C['orange']}, 'areaStyle': {'opacity': 0.08}, 'markArea': {'label': {'show': False}, 'itemStyle': {'color': 'rgba(230,167,0,0.12)'}, 'data': [[{'xAxis': '2021', 'name': 'Май 2022: вывод 5 ДЗО из ESG-капитала — не увольнения'}, {'xAxis': '2022'}]]}}
    ]
)))

# 5. ПАО total vs IT ПАО 2020–2025 (2 grid)
it_pao = [20364, 26339, 27711, 30555, 34034, 37964]
it_share = [round(it/t*100, 2) for it, t in zip(it_pao, gri_pao)]
charts.append(('c_pao_it_vs_total', {
    'textStyle': base_opt['textStyle'],
    'title': [
        {'text': 'ПАО Сбербанк без ДЗО (GRI 2-7), на 31.12 — весь штат сокращается', 'left': 'center', 'textStyle': {'fontSize': 12.5}},
        {'text': 'И сотрудники на должностях ИТ (ESG Data Book): растут и в штуках, и в доле', 'left': 'center', 'top': '47%', 'textStyle': {'fontSize': 12.5}}
    ],
    'tooltip': {'trigger': 'axis', 'confine': True},
    'axisPointer': {'link': [{'xAxisIndex': 'all'}]},
    'grid': [
        {'left': 64, 'right': 64, 'top': 44, 'height': '30%'},
        {'left': 64, 'right': 64, 'top': '56%', 'height': '29%'}
    ],
    'xAxis': [
        {'type': 'category', 'gridIndex': 0, 'data': yrs, 'axisLabel': {'show': False}},
        {'type': 'category', 'gridIndex': 1, 'data': yrs, 'axisLabel': {'fontSize': 11}}
    ],
    'yAxis': [
        {'type': 'value', 'gridIndex': 0, 'min': 190000, 'max': 245000, 'axisLabel': {'formatter': F('''function(v){return (v/1000).toFixed(0)+'к'}''')}},
        {'type': 'value', 'gridIndex': 1, 'min': 0, 'max': 44000, 'name': 'чел.', 'axisLabel': {'formatter': F('''function(v){return (v/1000).toFixed(0)+'к'}''')}},
        {'type': 'value', 'gridIndex': 1, 'min': 0, 'max': 25, 'position': 'right', 'name': '% ИТ', 'axisLabel': {'formatter': '{value}%'}}
    ],
    'series': [
        {'name': 'Весь штат ПАО (GRI 2-7)', 'type': 'line', 'xAxisIndex': 0, 'yAxisIndex': 0, 'data': gri_pao, 'symbolSize': 7, 'itemStyle': {'color': C['red']}, 'lineStyle': {'color': C['red'], 'width': 2.5}, 'label': {'show': True, 'fontSize': 9, 'formatter': F('''function(p){return (p.value/1000).toFixed(1).replace('.',',')+'к'}''')}},
        {'name': 'ИТ-должности ПАО (Data Book)', 'type': 'bar', 'xAxisIndex': 1, 'yAxisIndex': 1, 'data': it_pao, 'barWidth': 38, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'position': 'top', 'formatter': F('''function(p){return p.value.toLocaleString('ru-RU')}'''), 'fontSize': 10}},
        {'name': 'Доля ИТ в штате ПАО (%)', 'type': 'line', 'xAxisIndex': 1, 'yAxisIndex': 2, 'data': it_share, 'symbolSize': 6, 'itemStyle': {'color': C['orange']}, 'lineStyle': {'color': C['orange'], 'type': 'dashed'}, 'label': {'show': True, 'position': 'top', 'fontSize': 9, 'formatter': F('''function(p){return p.value.toFixed(1).replace('.',',')+'%'}''')}}
    ]
}))

# 6. Квартальные дельты МСФО
charts.append(('c_ifrs_quarterly_delta', opt(
    title={'text': 'Изменение штата группы МСФО за квартал, человек (FTE)', 'subtext': 'Сокращение 2025 года концентрировалось в I квартале (−8 625); к III кв. 2026 падение замедлилось до −471 человека', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    grid={'left': 66, 'right': 30, 'top': 72, 'bottom': 50, 'containLabel': True},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}, 'valueFormatter': F('''function(v){return (v>0?'+':'')+v.toLocaleString('ru-RU')+' чел.'}''')},
    xAxis={'type': 'category', 'data': ['I кв.\n2025', 'II кв.\n2025', 'III кв.\n2025', 'IV кв.\n2025', 'I кв.\n2026', 'II кв.\n2026', 'III кв.\n2026'], 'axisLabel': {'interval': 0}},
    yAxis={'type': 'value', 'min': -10000, 'max': 500, 'axisLabel': {'formatter': F('''function(v){return (v/1000).toFixed(0)+' тыс.'}''')}},
    series=[{'type': 'bar', 'barWidth': 46, 'itemStyle': {'color': C['red']}, 'data': [-8625, -3473, -1416, -2783, -2074, -2479, -471], 'label': {'show': True, 'position': 'bottom', 'formatter': F('''function(p){return '−'+Math.abs(p.value).toLocaleString('ru-RU')}'''), 'fontWeight': 600}}]
)))

# 7. Эффект ИИ
charts.append(('c_ai_effect', opt(
    title={'text': 'Заявленный банком эффект от применения ИИ по годам, млрд ₽', 'subtext': 'Методика не раскрыта, плашки неаддитивны (см. разбор). Серые — вторичный TAdviser; 2020 — плашки нет (не интерполируется)', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}, 'formatter': F('''function(p){var d=p[0].data; return p[0].name+'<br/>'+d.note}''')},
    xAxis={'type': 'category', 'data': ['2019', '2020', '2021', '2022', '2023', '2024', '2025']},
    yAxis={'type': 'value', 'min': 0, 'max': 560, 'name': 'млрд ₽'},
    series=[{'type': 'bar', 'barWidth': 44, 'data': [
        {'value': 42, 'note': '42 млрд ₽ — пересказ TAdviser (первичный PDF 2019 не извлекался)', 'itemStyle': {'color': C['gray']}},
        {'value': None, 'note': 'Отдельной плашки за 2020 год на проверенных слайдах не найдено — оставлено пустым', 'itemStyle': {'color': C['gray']}},
        {'value': 205, 'note': '205 млрд ₽ — пересказ TAdviser', 'itemStyle': {'color': C['gray']}},
        {'value': 235, 'note': '235+ млрд ₽ — первичный PDF отчёта 2022, стр. 58 (TAdviser давал 230)', 'itemStyle': {'color': C['blue']}},
        {'value': 350, 'note': '350+ млрд ₽ — первичный PDF отчёта 2023, стр. 18 (CAGR 2020–2023 заявлен 53%)', 'itemStyle': {'color': C['blue']}},
        {'value': 450, 'note': '450 на слайде и «более 450 млрд рублей» в письме Грефа (отчёт 2024)', 'itemStyle': {'color': C['blue']}},
        {'value': 475, 'note': '475 млрд ₽, в т.ч. >50 млрд ₽ от GenAI — первичный PDF отчёта 2025, стр. 119', 'itemStyle': {'color': C['green']}},
    ], 'label': {'show': True, 'position': 'top', 'formatter': F('''function(p){return ['42*','нет','205*','235+','350+','450+','475'][p.dataIndex]}'''), 'fontWeight': 600}}]
)))

# 8. Вакансии опыт
vp, vh = vac['official_portal'], vac['hh']
exp_cats = ['Без опыта', 'От 1 года до 3 лет', 'От 3 до 6 лет', 'Более 6 лет']
hh_keys = ['Без опыта', 'От 1 до 3 лет', 'От 3 до 6 лет', 'Более 6 лет']
off_e = [vp['experience_counts'][c] for c in exp_cats]
hh_e = [vh['experience_counts'][k] for k in hh_keys]
off_ep = [round(x/464*100, 1) for x in off_e]
hh_ep = [round(x/361*100, 1) for x in hh_e]
charts.append(('c_vac_experience', opt(
    title={'text': 'Требуемый опыт в открытых ИТ-вакансиях: портал Сбера vs hh.ru (27.12.2026)', 'subtext': 'Около 80% вакансий требуют опыт более 3 лет; «без опыта» — лишь 3,9% на портале и 1,7% на hh', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}},
    xAxis={'type': 'category', 'data': exp_cats, 'axisLabel': {'fontSize': 11}},
    yAxis={'type': 'value', 'name': '% ИТ-вакансий', 'max': 65, 'axisLabel': {'formatter': '{value}%'}},
    series=[
        {'name': 'Официальный портал (n=464 ИТ)', 'type': 'bar', 'data': off_ep, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'position': 'top', 'formatter': F('function(p){var a=' + json.dumps(off_e) + ';return p.value+"% ("+a[p.dataIndex]+")";}')}},
        {'name': 'hh.ru аккаунт 3529 (n=361 ИТ)', 'type': 'bar', 'data': hh_ep, 'itemStyle': {'color': C['teal']}, 'label': {'show': True, 'position': 'top', 'formatter': F('function(p){var a=' + json.dumps(hh_e) + ';return p.value+"% ("+a[p.dataIndex]+")";}')}}
    ]
)))

# 9. Роли ИТ портала (15 специализаций) — сортировка по убыванию для горизонтального бара
ts_sorted = sorted(vp['top_specializations'].items(), key=lambda kv: kv[1])
charts.append(('c_vac_roles', opt(
    title={'text': 'Роли внутри 464 ИТ-вакансий официального портала (specialization)', 'subtext': 'Разработчики — 109, но рядом крупные контуры DevOps (63), Data Science (55), аналитики (83+), тестирование (33) и управление продуктом', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    grid={'left': 205, 'right': 48, 'top': 60, 'bottom': 30, 'containLabel': False},
    tooltip={'trigger': 'axis', 'axisPointer': {'type': 'shadow'}, 'valueFormatter': F('''function(v){return v+' вакансий ('+(v/464*100).toFixed(1).replace('.',',')+'%)'}''')},
    xAxis={'type': 'value', 'name': 'кол-во вакансий'},
    yAxis={'type': 'category', 'data': [k for k, _ in ts_sorted], 'axisLabel': {'fontSize': 11}},
    series=[{'type': 'bar', 'data': [v for _, v in ts_sorted], 'barWidth': 18, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'position': 'right', 'formatter': F('''function(p){return p.value+' ('+(p.value/464*100).toFixed(1).replace('.',',')+'%)'}'''), 'fontSize': 10}}]
)))

# 10-13. Прогнозы
def mids(lohi_list):
    return [round((x[0]+x[1])/2, 3) for x in lohi_list]

# 10. Штат группы МСФО (факт 31.12.2025, 30.09.2026 -> прогнозы на конец 26/27/28)
g = fc['group_total_ifrs_fte_k']
g_b = [g['end_2026_est_base'], g['end_2027_base'], g['end_2028_base']]
g_mid = mids(g_b)
g_lo = [x[0] for x in g_b]
g_w = [round(x[1]-x[0], 3) for x in g_b]
charts.append(('c_fc_group_ifrs', opt(
    grid={'left': 62, 'right': 34, 'top': 72, 'bottom': 70, 'containLabel': True},
    title={'text': 'Штат группы по МСФО: факт против базового прогноза на конец 2026–2028', 'subtext': 'Для общего МСФО-штата автор не задавал отдельных числовых опт/песс-интервалов — показан только базовый интервал (полоса) и его середина', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'formatter': F('''function(ps){var i=ps[0].dataIndex; var s='<b>'+ps[0].axisValueLabel+'</b>'; ps.forEach(function(p){if(p.seriesName.indexOf('_band')===0||p.value==null)return; s+='<br/>'+p.marker+p.seriesName+': <b>'+Number(p.value).toFixed(1).replace('.',',')+' тыс.</b>';}); if(i===2)s+='<br/><span style="font-size:11px;color:#667">Интервал базы: 284–286 тыс.</span>'; if(i===3)s+='<br/><span style="font-size:11px;color:#667">Интервал базы: 275–282 тыс.</span>'; if(i===4)s+='<br/><span style="font-size:11px;color:#667">Интервал базы: 265–275 тыс.</span>'; return s}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': ['31.12.2025\n(факт)', '30.09.2026\n(факт, не конец года)', 'Конец 2026\n(прогноз)', 'Конец 2027\n(прогноз)', 'Конец 2028\n(прогноз)'], 'axisLabel': {'interval': 0, 'fontSize': 10}},
    yAxis={'type': 'value', 'min': 255, 'max': 298, 'name': 'тыс. чел. (FTE)'},
    series=[
        {'name': 'Факт МСФО', 'type': 'line', 'connectNulls': False, 'data': [291.795, 286.771, None, None, None], 'symbolSize': 9, 'lineStyle': {'width': 3, 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'formatter': F('''function(p){return String(p.value).replace('.',',')}''')}},
        {'name': 'Базовый прогноз (середина интервала)', 'type': 'line', 'connectNulls': True, 'data': [None, 286.771, g_mid[0], g_mid[1], g_mid[2]], 'symbolSize': 8, 'lineStyle': {'width': 2.5, 'type': 'dashed', 'color': C['green']}, 'itemStyle': {'color': C['green']}, 'label': {'show': True, 'formatter': F('''function(p){if(p.dataIndex<2)return '';return String(p.value).replace('.',',')}''')}},
        {'name': '_band_lo', 'type': 'line', 'stack': 'gbase', 'connectNulls': True, 'data': [None, None, g_lo[0], g_lo[1], g_lo[2]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'itemStyle': {'color': 'transparent'}, 'tooltip': {'show': False}},
        {'name': '_band_w', 'type': 'line', 'stack': 'gbase', 'connectNulls': True, 'data': [None, None, g_w[0], g_w[1], g_w[2]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'itemStyle': {'color': 'transparent'}, 'areaStyle': {'color': 'rgba(30,142,62,0.16)'}, 'tooltip': {'show': False}}
    ]
)))

# 11. Круг Меньшова (сценарии с интервалами)
m = fc['it_group_menshov_circle_k']
m_b = mids([m['base']['2027'], m['base']['2028']])
m_o = mids([m['optimistic']['2027'], m['optimistic']['2028']])
m_p = mids([m['pessimistic']['2027'], m['pessimistic']['2028']])
mb_lo = [m['base']['2027'][0], m['base']['2028'][0]]
mb_w = [round(m['base']['2027'][1]-m['base']['2027'][0],3), round(m['base']['2028'][1]-m['base']['2028'][0],3)]
charts.append(('c_fc_it_menshov', opt(
    title={'text': 'ИТ в круге заявления Меньшова (~50 тыс. на 29.10.2026): три сценария 2027–2028', 'subtext': '2026 — точка публичного заявления СВП, а не годового отчёта; пунктир соединяет её со сценариями. На линиях подписаны интервалы (тыс. чел.)', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'formatter': F('''function(ps){var i=ps[0].dataIndex; var lbl=['~50 тыс. — заявление Меньшова 29.10.2026 (состав юрлиц не раскрыт)','База: 48–52 / Опт: 52–55 / Песс: 43–46 тыс.','База: 47–52 / Опт: 55–60 / Песс: 38–43 тыс.'][i]; var s='<b>'+ps[0].axisValueLabel+'</b><br/>'+lbl; ps.forEach(function(p){if(p.seriesName.indexOf('_band')===0||p.value==null)return; s+='<br/>'+p.marker+p.seriesName+': середина '+p.value+' тыс.';}); return s}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': ['2026\n(заявление)', '2027\n(прогноз)', '2028\n(прогноз)'], 'axisLabel': {'interval': 0, 'fontSize': 11}},
    yAxis={'type': 'value', 'min': 35, 'max': 63, 'name': 'тыс. чел.'},
    series=[
        {'name': 'Базовый (~60%)', 'type': 'line', 'data': [50, m_b[0], m_b[1]], 'symbolSize': 8, 'lineStyle': {'width': 2.5, 'type': 'dashed', 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'fontSize': 11, 'formatter': F('''function(p){return ['~50*','48–52','47–52'][p.dataIndex]}''')}},
        {'name': 'Оптимистичный (~20%)', 'type': 'line', 'data': [None, m_o[0], m_o[1]], 'symbolSize': 7, 'lineStyle': {'width': 2, 'type': 'dashed', 'color': C['green']}, 'itemStyle': {'color': C['green']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'top', 'fontSize': 10, 'color': C['green'], 'formatter': F('''function(p){return p.dataIndex===1?'52–55':(p.dataIndex===2?'55–60':'')}''')}},
        {'name': 'Пессимистичный (~20%)', 'type': 'line', 'data': [None, m_p[0], m_p[1]], 'symbolSize': 7, 'lineStyle': {'width': 2, 'type': 'dotted', 'color': C['red']}, 'itemStyle': {'color': C['red']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'bottom', 'fontSize': 10, 'color': C['red'], 'formatter': F('''function(p){return p.dataIndex===1?'43–46':(p.dataIndex===2?'38–43':'')}''')}},
        {'name': '_band_lo', 'type': 'line', 'stack': 'mbase', 'data': [None, mb_lo[0], mb_lo[1]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'tooltip': {'show': False}},
        {'name': '_band_w', 'type': 'line', 'stack': 'mbase', 'data': [None, mb_w[0], mb_w[1]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'areaStyle': {'color': 'rgba(47,111,237,0.10)'}, 'tooltip': {'show': False}}
    ]
)))

# 12. ИТ ПАО Data Book (факт 2020–2025, 2026 пустой с connectNulls только у прогноза)
bfc = fc['it_pao_databook_k']
pb = mids([bfc['base']['2027'], bfc['base']['2028']])
po = mids([bfc['optimistic']['2027'], bfc['optimistic']['2028']])
pp = mids([bfc['pessimistic']['2027'], bfc['pessimistic']['2028']])
pbl = [bfc['base']['2027'][0], bfc['base']['2028'][0]]
pbw = [round(bfc['base']['2027'][1]-bfc['base']['2027'][0],2), round(bfc['base']['2028'][1]-bfc['base']['2028'][0],2)]
pad_l = [None]*6 + [None, pbl[0], pbl[1]]
pad_w = [None]*6 + [None, pbw[0], pbw[1]]
charts.append(('c_fc_it_pao', opt(
    grid={'left': 62, 'right': 34, 'top': 72, 'bottom': 70, 'containLabel': True},
    title={'text': 'ИТ ПАО Сбербанк (должности ИТ, Data Book): факт 2020–2025 и сценарии 2027–2028', 'subtext': '2026 — года отчёта ещё нет (публичного факта нет, точка = null). Пунктирный мост идёт от факта 2025 через 2026 к прогнозу 2027 — 2026 не заполнен', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'formatter': F('''function(ps){var i=ps[0].dataIndex; if(i===6)return '<b>2026</b>: публичного факта Data Book ещё нет (null)'; var s='<b>'+ps[0].axisValueLabel+'</b>'; ps.forEach(function(p){if(p.seriesName.indexOf('_band')===0||p.value==null)return; s+='<br/>'+p.marker+p.seriesName+': <b>'+(p.seriesType==='line'&&p.dataIndex<6?p.value.toFixed(3).replace('.',',').replace(/,?0+$/,'')+' тыс.':p.value+' тыс. (середина интервала)')+'</b>';}); if(i===7)s+='<br/><span style="font-size:11px;color:#667">Интервалы 2027: база 36–40, опт 40–43, песс 33–36 тыс.</span>'; if(i===8)s+='<br/><span style="font-size:11px;color:#667">Интервалы 2028: база 35–40, опт 41–45, песс 31–35 тыс.</span>'; return s}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': ['2020', '2021', '2022', '2023', '2024', '2025', '2026*\n(нет факта)', '2027\n(прогноз)', '2028\n(прогноз)'], 'axisLabel': {'interval': 0, 'fontSize': 10}},
    yAxis={'type': 'value', 'min': 15, 'max': 50, 'name': 'тыс. чел.'},
    series=[
        {'name': 'Факт ИТ ПАО Data Book (тыс. чел.)', 'type': 'line', 'connectNulls': False, 'data': [20.364, 26.339, 27.711, 30.555, 34.034, 37.964, None, None, None], 'symbolSize': 7, 'lineStyle': {'width': 3, 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'fontSize': 9, 'formatter': F('''function(p){return p.dataIndex>4||p.value==null?'':p.value.toFixed(1).replace('.',',')}''')}},
        {'name': 'Базовый (~60%)', 'type': 'line', 'connectNulls': True, 'data': [None, None, None, None, None, 37.964, None, pb[0], pb[1]], 'symbolSize': 7, 'lineStyle': {'width': 2.5, 'type': 'dashed', 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'bottom', 'fontSize': 10, 'distance': 10, 'formatter': F('''function(p){return p.dataIndex===7?'36–40':(p.dataIndex===8?'35–40':'')}''')}},
        {'name': 'Оптимистичный (~20%) — автор 27.12', 'type': 'line', 'connectNulls': True, 'data': [None, None, None, None, None, 37.964, None, po[0], po[1]], 'symbolSize': 6, 'lineStyle': {'width': 2, 'type': 'dashed', 'color': C['green']}, 'itemStyle': {'color': C['green']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'top', 'distance': 12, 'fontSize': 10, 'color': C['green'], 'formatter': F('''function(p){return p.dataIndex===7?'40–43':(p.dataIndex===8?'41–45':'')}''')}},
        {'name': 'Пессимистичный (~20%) — автор 27.12', 'type': 'line', 'connectNulls': True, 'data': [None, None, None, None, None, 37.964, None, pp[0], pp[1]], 'symbolSize': 6, 'lineStyle': {'width': 2, 'type': 'dotted', 'color': C['red']}, 'itemStyle': {'color': C['red']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'bottom', 'fontSize': 10, 'color': C['red'], 'formatter': F('''function(p){return p.dataIndex===7?'33–36':(p.dataIndex===8?'31–35':'')}''')}},
        {'name': '_band_lo', 'type': 'line', 'stack': 'pbase', 'connectNulls': True, 'data': pad_l, 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'tooltip': {'show': False}},
        {'name': '_band_w', 'type': 'line', 'stack': 'pbase', 'connectNulls': True, 'data': pad_w, 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'areaStyle': {'color': 'rgba(47,111,237,0.10)'}, 'tooltip': {'show': False}}
    ]
)))

# 13. Метрика А
afc = fc['ai_code_metric_A_pct']
ab = mids([afc['base_2027'], afc['base_2028']])
ao = mids([afc['optimistic_2027'], afc['optimistic_2028']])
ap = mids([afc['pessimistic_2027'], afc['pessimistic_2028']])
abl = [afc['base_2027'][0], afc['base_2028'][0]]
abw = [afc['base_2027'][1]-afc['base_2027'][0], afc['base_2028'][1]-afc['base_2028'][0]]
charts.append(('c_fc_ai_a', opt(
    grid={'left': 62, 'right': 34, 'top': 72, 'bottom': 70, 'containLabel': True},
    title={'text': 'Метрика А: доля нового кода, генерируемого ИИ (стр. 109), % — факт и прогноз', 'subtext': '2026 — метрика ещё не опубликована (null). Пунктир — мост от факта 2025 к 2027. Смежные 55% (Б1) и 69% (Б2) в этот график НЕ подмешаны', 'left': 'center', 'textStyle': {'fontSize': 13}, 'subtextStyle': {'fontSize': 11}},
    legend={'bottom': 0},
    tooltip={'trigger': 'axis', 'formatter': F('''function(ps){var i=ps[0].dataIndex; if(i===1)return '<b>2026</b>: публичного значения метрики А за год ещё нет (null)'; var lbl=['','Интервалы 2027: база 55–62%, опт 64–72%, песс 52–56%','Интервалы 2028: база 58–65%, опт 72–82%, песс 54–62%'][i]; var s='<b>'+ps[0].axisValueLabel+'</b><br/>'+lbl; ps.forEach(function(p){if(p.seriesName.indexOf('_band')===0||p.value==null)return; s+='<br/>'+p.marker+p.seriesName+': '+p.value+'%';}); return s}''')},
    xAxis={'type': 'category', 'boundaryGap': False, 'data': ['2025 (факт)', '2026*\n(нет факта)', '2027 (прогноз)', '2028 (прогноз)'], 'axisLabel': {'interval': 0, 'fontSize': 11}},
    yAxis={'type': 'value', 'min': 45, 'max': 86, 'axisLabel': {'formatter': '{value}%'}},
    series=[
        {'name': 'Факт: метрика А (52%)', 'type': 'line', 'connectNulls': False, 'data': [52, None, None, None], 'symbolSize': 10, 'lineStyle': {'width': 3, 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'show': True, 'position': 'bottom', 'distance': 8, 'formatter': '52%', 'fontWeight': 'bold'}},
        {'name': 'Базовый (~60%, ред. 3)', 'type': 'line', 'connectNulls': True, 'data': [52, None, ab[0], ab[1]], 'symbolSize': 7, 'lineStyle': {'width': 2.5, 'type': 'dashed', 'color': C['blue']}, 'itemStyle': {'color': C['blue']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'fontSize': 10, 'formatter': F('''function(p){return p.dataIndex===2?'55–62':(p.dataIndex===3?'58–65':'')}''')}},
        {'name': 'Оптимистичный (~20%, автор 27.12)', 'type': 'line', 'connectNulls': True, 'data': [52, None, ao[0], ao[1]], 'symbolSize': 6, 'lineStyle': {'width': 2, 'type': 'dashed', 'color': C['green']}, 'itemStyle': {'color': C['green']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'top', 'fontSize': 10, 'color': C['green'], 'formatter': F('''function(p){return p.dataIndex===2?'64–72':(p.dataIndex===3?'72–82':'')}''')}},
        {'name': 'Пессимистичный (~20%, автор 27.12)', 'type': 'line', 'connectNulls': True, 'data': [52, None, ap[0], ap[1]], 'symbolSize': 6, 'lineStyle': {'width': 2, 'type': 'dotted', 'color': C['red']}, 'itemStyle': {'color': C['red']}, 'label': {'backgroundColor': 'rgba(255,255,255,0.94)', 'padding': [1, 3], 'borderRadius': 3, 'show': True, 'position': 'bottom', 'fontSize': 10, 'color': C['red'], 'formatter': F('''function(p){return p.dataIndex===2?'52–56':(p.dataIndex===3?'54–62':'')}''')}},
        {'name': '_band_lo', 'type': 'line', 'stack': 'abase', 'connectNulls': True, 'data': [None, None, abl[0], abl[1]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'tooltip': {'show': False}},
        {'name': '_band_w', 'type': 'line', 'stack': 'abase', 'connectNulls': True, 'data': [None, None, abw[0], abw[1]], 'lineStyle': {'opacity': 0}, 'symbol': 'none', 'areaStyle': {'color': 'rgba(47,111,237,0.10)'}, 'tooltip': {'show': False}}
    ]
)))

# serialize charts options with JS function placeholders; полосы _band не показываем в легенде
opts_js = []
for cid, o in charts:
    if 'legend' in o:
        o['legend']['data'] = [s_['name'] for s_ in o['series'] if s_.get('name') and not s_['name'].startswith('_band')]
    s = json.dumps(o, ensure_ascii=False)
    for i, fn in enumerate(js_funcs):
        s = s.replace(f'"@@JSF_{i}@@"', fn)
    opts_js.append(f"mk({json.dumps(cid, ensure_ascii=False)}, {s});")

# assemble body
body1_4 = build_sections_1_6(ds, vac)
body5_11 = build_sections_5_11(ds, vac)
body = body1_4 + '\n' + body5_11

# wrap tables in horizontal scroll containers for narrow screens
body = re.sub(r'<table>(.*?)</table>', lambda m: '<div style="overflow-x:auto;margin:10px 0"><table style="margin:0">' + m.group(1) + '</table></div>', body, flags=re.S)
body = body.replace('<div id="c_vac_roles" class="ch"></div>', '<div id="c_vac_roles" class="ch" style="height:500px"></div>')
body = body.replace('<div id="c_pao_it_vs_total" class="ch"></div>', '<div id="c_pao_it_vs_total" class="ch" style="height:520px"></div>')

# закрывающий тег последней секции — внутри body5_11 уже закрывается </section>, а footer добавлен внутри build_sections_5_11
css_base = open('/tmp/base_style.css').read()
css_extra = '''
blockquote{margin:8px 0;padding:8px 14px;border-left:3px solid #1e8e3e;background:#f6fbf7;font-size:13.5px;color:#223}
.quote{background:#fff;border-radius:10px;padding:12px 18px;margin:12px 0;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.quote .qt{font-weight:700;margin-bottom:6px;color:#1e3a8a}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;background:#f1f3f5;padding:1px 4px;border-radius:3px;word-break:break-all}
.toc{position:sticky;top:0;z-index:20;background:rgba(245,246,248,.96);backdrop-filter:blur(6px);padding:8px 0;margin:6px 0 14px;border-bottom:1px solid #dde2ea;font-size:12.5px}
.toc a{display:inline-block;margin:2px 9px 2px 0;text-decoration:none}
.toc a:hover{text-decoration:underline}
section{scroll-margin-top:60px}
'''

nav = '''<nav class="toc">
<a href="#s1">1. Простыми словами</a>
<a href="#s2">2. Марков / Греф / Меньшов</a>
<a href="#s3">3. Круги и периметр</a>
<a href="#s4">4. Динамика 2014–2026</a>
<a href="#s5">5. Сокращения и дек. 2026</a>
<a href="#s6">6. PDLC и Tiny Teams</a>
<a href="#s7">7. Вакансии 27.12.2026</a>
<a href="#s8">8. Зарплаты, расходы, налоги</a>
<a href="#s9">9. Прогноз 2027–2028</a>
<a href="#s10">10. Ограничения</a>
<a href="#s11">11. Источники</a>
</nav>'''

cards = '''<div class="cards">
<div class="card"><div class="l">ИТ в Сбере (Меньшов, 29.10.2026)</div><div class="v">~50 тыс.</div></div>
<div class="card"><div class="l">ИТ ПАО по Data Book (31.12.2025, точно)</div><div class="v">37 964 (+11,6%)</div></div>
<div class="card"><div class="l">Штат группы МСФО (30.09.2026, FTE)</div><div class="v">286 771</div></div>
<div class="card"><div class="l">ИТ-вакансии: офиц. портал / hh «СБЕР»</div><div class="v">464 / 361</div></div>
<div class="card"><div class="l">Новый код, генерируемый ИИ (стр. 109)</div><div class="v">52%</div></div>
<div class="card"><div class="l">Tiny Teams (официальный релиз 07.07.2026)</div><div class="v">3–6 чел.</div></div>
</div>'''

header_html = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ИТ-занятость и вакансии во всём контуре Грефа: Сбер в 2026 и прогноз 2027–2028 (редакция 4, 27.12.2026)</title>
<style>{css_base}{css_extra}</style>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
</head>
<body><div class="wrap">
<h1>ИТ-занятость и вакансии во всём контуре Грефа: Сбер в 2026 году и прогноз 2027–2028</h1>
<div class="sub"><b>Редакция 4 (финальная), дата среза 27.12.2026.</b> Наследует проверенную базу редакции 3 от 26.12.2026 (<code>reports/2026-12-26-sber-it-employment.html</code> и <code>data/sber-it/dataset.json</code> — все 41 ключ унаследованного датасета сохранены в <code>data/research-sber/dataset-final.json</code> без изменений, новые проверки добавлены отдельными ключами).<br>
<b>Время срезов — из источников, не из часов машины:</b> HTTP Date сервера портала Сбера = 05:24:15 GMT → <b>08:24:15 МСК</b> (вакансии и API снимок утра 27.12.2026); MOEX ISS <code>SYSTIME</code> = <b>2026-12-27 07:15:10</b> (акции Сбербанка SBER LAST — 276,78 ₽); выгрузки Интерфакса и Коммерсанта <code>fetched_at</code> = <b>2026-12-27 05:04–05:13 UTC</b> (08:04–08:13 МСК).<br>
<b>Что нового в редакции 4:</b> (1) рамка диссонанса <b>Сергей Марков (ИИ Сбера, цитата 33:23 владельца)</b> / <b>Греф 2017 «век айтишников закончился» (проверено по РБК 20.10.2017)</b> / <b>Меньшов (whitepaper PDLC, Tiny Teams, «50 тыс.»)</b>; (2) поиск первичного whitepaper AI-Disrupt PDLC — PDF/DOCX закрыты Qrator IP-баном, но собраны официальный пресс-релиз Сбера 07.07.2026 (РИА) и прямая цитата Меньшова у «Коммерсанта» 07.07.2026 («ручное кодирование вдвое к 2028»), а пересказ Бунина повторно сверен по полному тексту; (3) полный снимок вакансий на 27.12.2026 — официальный портал (464 ИТ), hh.ru (361 ИТ на аккаунте «СБЕР» + 5 аккаунтов экосистемы), Хабр Карьера (включая рейтинг 3,64 и рекапы рынка 21–23.12.2026); (4) свежие события декабря 2026 (Голикова 18.12, Греф 09.12, Era и Сергей Марков 22.12, GigaCowork 25.12, ставка ЦБ 14% и др.) — новых подтверждённых волн массовых сокращений ИТ после 18.12 не найдено; (5) выборочная перепроверка всех 8 файлов МСФО, страниц 109/119/286/354/385, GRI 2-7, рейтинга Хабр Карьеры и рыночных бенчмарков — с сохранением всех оговорок базы (круги учёта, аномалия ESG/ИТ ДЗО 2025, метрики А/Б1/Б2, дословная оговорка «20%» Грефа, неаддитивность плашек эффекта ИИ).</div>
{cards}
{nav}
'''

footer_js = f'''<script>
const C={json.dumps(C)};
window.__charts=[];
function mk(id,opt){{
  const el=document.getElementById(id);
  if(!el){{throw new Error('Отсутствует контейнер графика: '+id);}}
  const ch=echarts.init(el);
  ch.setOption(opt);
  window.__charts.push({{id:id,ch:ch}});
  window.addEventListener('resize',()=>ch.resize());
}}
{chr(10).join(opts_js)}
</script>
</body></html>
'''

html_full = header_html + body + footer_js
out_path = 'reports/2026-12-27-sber-it-employment.html'
open(out_path, 'w', encoding='utf-8').write(html_full)

# Проверка соответствия mk(id) и div id
div_ids = set(re.findall(r'<div id="([^"]+)" class="ch"', html_full)) | set(re.findall(r'<div id="([^"]+)" class="ch" style', html_full))
mk_ids = re.findall(r'mk\("([^"]+)"', html_full)
print('HTML bytes:', len(html_full.encode('utf-8')))
print('div chart containers:', len(div_ids), 'mk calls:', len(mk_ids))
assert set(mk_ids) == div_ids, f'MISMATCH: mk-not-div={set(mk_ids)-div_ids}, div-not-mk={div_ids-set(mk_ids)}'
assert len(mk_ids) == len(set(mk_ids)), 'duplicate mk ids'

# extract inline JS for node --check
scripts = re.findall(r'<script>(.*?)</script>', html_full, re.S)
assert len(scripts) == 1, f'expected 1 inline script, got {len(scripts)}'
open('/tmp/final_inline.js', 'w', encoding='utf-8').write(scripts[0])
print('wrote', out_path, 'and /tmp/final_inline.js')
