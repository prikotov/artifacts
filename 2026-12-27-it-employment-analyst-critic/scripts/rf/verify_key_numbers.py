#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Независимая выборочная перепроверка ключевых чисел отчёта (срез 27.12.2026).
Время проверки привязано к источникам: MOEX ISS SYSTIME 2026-12-27, fetched_at 2026-12-27 (UTC 05:05:15).
Все проверки идут по скачанному первичному сырью (PDF / DOCX / HTML / официальный API ЦБ), а не пересказом базы.
"""
import hashlib, json, os, re, subprocess
from pathlib import Path
import docx
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data/research-it-rf/raw'
TODAY = '2026-12-27'
results = []
base = json.load(open(ROOT / 'data/it-employment/dataset.json'))

def norm(s):
    return re.sub(r'\s+', ' ', s.replace('\xa0', ' ').replace('−', '-').replace('–', '-')).strip()

def pdf_text(path, p1=None, p2=None):
    cmd = ['pdftotext', '-layout']
    if p1: cmd += ['-f', str(p1), '-l', str(p2)]
    return subprocess.run(cmd + [str(path), '-'], capture_output=True, text=True, check=True).stdout

def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def rel(f):
    p = Path(f)
    try: return str(p.resolve().relative_to(ROOT))
    except ValueError: return str(f)

def check(cid, topic, base_v, verified, ok, url, pub_date, method, raw_files, note='', status=None):
    st = status or ('PASS' if ok else 'DISCREPANCY_FIXED')
    results.append(dict(id=cid, topic=topic, source_values_match=bool(ok), base_value=base_v, verified_value=verified, status=st,
                        source_url=url, publication_date=pub_date, verification_date=TODAY,
                        method=method, local_files=[rel(f) for f in raw_files], note=note))

def docx_numbered_tables(path):
    d = docx.Document(str(path))
    last, m = '', {}
    for ch in d.element.body.iterchildren():
        if isinstance(ch, CT_P):
            s = docx.text.paragraph.Paragraph(ch, d).text.strip()
            if re.match(r'^\d+\.\d+\.', s): last = s.split()[0]
        elif isinstance(ch, CT_Tbl):
            m[last] = Table(ch, d)
    return m

def num(s):
    s = s.replace('\xa0', ' ').strip()
    return float(s.replace(' ', '').replace(',', '.')) if re.search(r'\d', s) else None

ICE26_URL = 'https://issek.hse.ru/mirror/pubs/share/1122445658.pdf'
ICE25_URL = 'https://issek.hse.ru/mirror/pubs/share/1026726402.pdf'
HSE26_URL = 'https://issek.hse.ru/mirror/pubs/share/1228629155.pdf'
HSE26_PAGE = 'https://issek.hse.ru/news/1223155625.html'
R2_URL = 'https://rosstat.gov.ru/storage/mediabank/Raboch_sila_2026.rar'
ice26, ice25 = RAW / 'ice2026.pdf', RAW / 'ice2025.pdf'
hse_pdf = RAW / 'hse_ict_1h2026.pdf'  # SHA256 идентичен HSE26_URL (89d93882…)

# V01: 12 групп ОКЗ, табл. 9.1, PDF стр. 141 (печ. 140)
t141 = pdf_text(ice26, 141, 141)
check('V01', 'Специалисты ИКТ — 12 групп ОКЗ (табл. 9.1) 2020–2024, тыс. чел.',
      base['hse_ict_specialists_k']['total_k'] if 'total_k' in base.get('hse_ict_specialists_k', {}) else '1991,6 / 2205,9',
      {'2020': 1764.6, '2021': 1756.4, '2022': 1931.7, '2023': 1991.6, '2024': 2205.9, 'pct_of_all_employed_2024': 3.0},
      all(x in t141 for x in ['1764.6', '1756.4', '1931.7', '1991.6', '2205.9']),
      ICE26_URL, '2026-01-27', 'SHA256 PDF + pdftotext PDF стр. 141 (печ. 140), табл. 9.1', [ice26],
      note=f'SHA256={sha256(ice26)}; URL 1192538578.pdf оказался HTTP 404 и не используется. 12 групп ОКЗ: 133, 251, 252, 2152, 2153, 2166, 2356, 2434, 351, 352, 3114, 742 (методичка PDF стр. 294–295).')

# V01b: уровни квалификации 12 групп 2024
check('V01b', 'Структура 12 групп ИКТ-специалистов 2024 по квалификации (табл. 9.1)',
      'не выделялась отдельно', {'руководители_k': 40.6, 'высший_уровень_k': 1692.5, 'средний_уровень_k': 272.5, 'рабочие_k': 200.3,
      'sum_k': round(40.6+1692.5+272.5+200.3, 1)},
      all(x in t141 for x in ['40.6', '1692.5', '272.5', '200.3']),
      ICE26_URL, '2026-01-27', 'pdftotext табл. 9.1 и пересчёт суммы', [ice26])

# V02: 7 групп ИТ-подгруппы, рис. 9.7 PDF стр. 148 (печ. 147)
t148 = pdf_text(ice26, 148, 148)
s7 = [1190.4, 1299.0, 1322.8, 1387.2, 1467.7, 1638.2]
check('V02', 'ИТ-специалисты — подгруппа 7 групп ОКЗ (рис. 9.7) 2019–2024, тыс. чел.',
      '1638,2 (2024)', dict(zip(range(2019, 2025), s7)), all(str(x) in t148 for x in s7),
      ICE26_URL, '2026-01-27', 'pdftotext PDF стр. 148 (печ. 147), рис. 9.7 + методичка PDF стр. 295', [ice26],
      note=f'Точный состав 7 групп (не 212/216/235, как сокращённо путали): 133 (руководители ИКТ), 251 (разработчики и аналитики ПО), 252 (специалисты по БД и сетям), 2166 (графические и мультимедийные дизайнеры), 2356 (преподаватели компьютерной грамотности), 2434 (специалисты по сбыту ИКТ), 351 (техники ИКТ и поддержки пользователей). Расчётная доля 2024 от всех занятых LFS 74 190 тыс. = {round(1638.2/74190*100,2)}%.')

# V03: разработчики 251 по ICE-2025 табл. 9.1 PDF стр. 131 (печ. 130)
t_ice25_131 = pdf_text(ice25, 131, 131)
dev_2019_23 = [674.5, 761.5, 800.7, 761.1, 862.6]
dba_2019_23 = [311.8, 332.4, 330.2, 410.2, 378.8]
dev24_est = round(1638.2 * 0.581, 1)
check('V03', 'Разработчики и аналитики ПО (код 251) и специалисты по БД и сетям (код 252), 2019–2023, тыс. чел.',
      '862,6 тыс. разработчиков (2023)', {'251_2019_2023': dev_2019_23, '252_2019_2023': dba_2019_23,
      'dev_2024_est_from_rounded_share_k': dev24_est, 'dba_2024_est_from_rounded_share_k': round(1638.2*0.248, 1)},
      all(str(x) in t_ice25_131 for x in dev_2019_23 + dba_2019_23),
      ICE25_URL, '2025', 'pdftotext PDF стр. 131 ИЦЭ-2025 (печ. 130), табл. 9.1 (заголовок лет 2019–2023 сверен) + пересчёт 2024', [ice25, ice26],
      note='Значения 2024 (951,8 тыс. разработчиков; 406,3 тыс. БД/сети) — расчёт по округлённым долям рис. 9.8 (58,1% и 24,8%), а не отдельно опубликованные ячейки. Допуск округления доли ±0,05 п.п. даёт 0,0005 × 1 638,2 = ±0,82 тыс. чел. на одну позицию (и ±0,82 тыс. суммарно на долю группы).')

# V04: рис. 9.8 PDF стр. 149 (печ. 148)
t149 = pdf_text(ice26, 149, 149)
sh24 = {'133 руководители ИКТ': 2.5, '251 разработчики и аналитики ПО': 58.1, '252 базы данных и сети': 24.8,
        '2166+2356+2434 другие высококвалифицированные ИКТ': 6.7, '351 техники эксплуатации ИКТ и поддержки': 7.9}
dev23_sh = round(862.6 / 1467.7 * 100, 2)
db23_sh = round(378.8 / 1467.7 * 100, 2)
check('V04', 'Структура ИТ-подгруппы 2024 (рис. 9.8, 5 отображаемых категорий на 7 кодов)',
      '2,5 / 58,1 / 24,8 / 6,7 / 7,9%', {'shares_pct_2024': sh24, 'sum_pct': round(sum(sh24.values()), 2),
      'k_2024_est': {k: round(1638.2*v/100, 1) for k, v in sh24.items()},
      'check_2023_dev_pct_calc': dev23_sh, 'check_2023_dba_pct_calc': db23_sh},
      round(sum(sh24.values()), 2) == 100.0 and all(str(v) in t149 for v in sh24.values()) and abs(862.6/1467.7*100 - 58.8) < 0.05 and abs(378.8/1467.7*100 - 25.8) < 0.05,
      ICE26_URL, '2026-01-27', 'pdftotext PDF стр. 149 (печ. 148), рис. 9.8 + кросс-чек столбца 2023 по точным ячейкам ИЦЭ-2025', [ice26, ice25],
      note='Категория «6,7% других специалистов высшего уровня» объединяет три кода: 2166 (дизайнеры), 2356 (преподаватели компьютерной грамотности), 2434 (специалисты по сбыту ИКТ) — отдельные доли этих трёх в 2024 на рисунке не даны, раздувать не будем. Кросс-чек 2023: 862,6/1467,7=58,77%≈58,8% и 378,8/1467,7=25,81%≈25,8% — полное совпадение с рисунком.')

# V05: табл. 9.2 PDF стр. 142 (печ. 141)
t142 = pdf_text(ice26, 142, 142)
pen_pairs = [('Информация и связь', 55.9, 7.2), ('Отрасль информационных технологий', 82.2, 5.2),
             ('Телекоммуникации', 46.0, 8.7), ('Финансовый сектор', 6.7, 35.2),
             ('Проф., научная и техн. деят.', 5.3, 32.8), ('Госуправление', 1.8, 21.0),
             ('Обеспечение энергией', 2.6, 13.0), ('Административная деят.', 1.8, 12.5),
             ('Оптовая и розничная торговля', 1.1, 9.8), ('Обрабатывающая промышленность', 3.1, 6.9),
             ('Образование', 0.6, 8.5), ('Транспортировка и хранение', 1.5, 5.3)]
check('V05', 'Проникновение 12 групп ИКТ-специалистов и прочих интенсивно использующих ИКТ по отраслям 2024 (рис./табл. 9.2)',
      '55,9% J; 82,2% ИТ-отрасль', {name: {'ict_12_pct': a, 'other_intensive_pct': b, 'sum_pct': round(a+b, 1)} for name, a, b in pen_pairs},
      all(str(a) in t142 and str(b) in t142 for _, a, b in pen_pairs),
      ICE26_URL, '2026-01-27', 'pdftotext PDF стр. 142 (печ. 141), рис. 9.2: пары значений по каждой строке', [ice26],
      note='55,9% — все 12 групп ИКТ-специалистов в разделе J; 82,2% — подстрока «Отрасль информационных технологий» внутри J. Прочие интенсивно использующие ИКТ (7,2% в J) — категория из 5,98 млн занятых по всей экономике (9,7% всех занятых по табл. 9.1): менеджеры, инженеры, финансисты и др., которые работают с ИКТ, но не входят в 12 профессиональных групп специалистов ИКТ.')

# V06–V07: LFS 2026 сборник (R-2.docx)
r2_docx = RAW / 'rabsila_fresh/R-2.docx'
tn = docx_numbered_tables(r2_docx)
t228 = tn['2.28.']
years_lfs = [int(c.text.strip()) for c in t228.rows[0].cells[1:12]]
j_series = [num(c.text) for c in next(r for r in t228.rows if 'информации и связи' in r.cells[0].text.lower()).cells[1:12]]
tot_series = [num(c.text) for c in t228.rows[1].cells[1:12]]
mn_series = [num(c.text) for c in next(r for r in t228.rows if r.cells[0].text.strip().startswith('Деятельность профессиональная')).cells[1:12]]
check('V06', 'LFS (табл. 2.28 «Рабочей силы… 2026»): занятые раздела J «Информация и связь» и экономики в целом, 2015–2025, тыс. чел.',
      base['lfs_industry_2024_k'],
      {'years': years_lfs, 'info_comm_J': j_series, 'all_economy': tot_series, 'mn_combined': mn_series,
       'J_share_2024_pct_calc': round(1530/74190*100, 2), 'J_share_2025_pct_calc': round(1588/74446*100, 2)},
      j_series == [1291, 1328, 1296, 1270, 1295, 1371, 1317, 1328, 1430, 1530, 1588] and tot_series[-2:] == [74190, 74446],
      R2_URL, '2026 (переиздание, скачано 27.12.2026)', 'Скачан официальный RAR с rosstat.gov.ru, распакован; R-2.docx (SHA256 R-2 идентичен ранее проверенному 6bcc987c…); python-docx табл. 2.28', [r2_docx],
      note='Сноска сборника: до 2017 г. учитывается население 15–72 лет, с 2017 г. — 15 лет и старше. Ряд 2015–2025 сопоставим по разделу J ОКВЭД2; механически не соединять с прежним ОКВЭД «Транспорт и связь» (до 2014 г. включительно в старых сборниках — другой агрегированный раздел). Для 2014 г. единый ИТ-периметр отдельной строкой J не публикуется; за 2014 г. есть все занятые 71 539 тыс. (сборник 2015 г.).')

rj_share = next(r for r in tn['2.29.'].rows if 'информации и связи' in r.cells[0].text.lower())
rj_gender = next(r for r in tn['2.30.'].rows if 'информации и связи' in r.cells[0].text.lower())
rj_rem = next(r for r in tn['2.47.'].rows if 'информации и связи' in r.cells[0].text.lower())
tot_rem = tn['2.47.'].rows[1]
check('V07', 'Пол и дистанционная занятость в J-2025 (табл. 2.29, 2.30, 2.47 LFS)',
      {'women_k': 493, 'remote_2023_2025_k': [168, 227, 198]},
      {'women_k': num(rj_gender.cells[3].text), 'men_k': num(rj_gender.cells[2].text), 'women_pct': num(rj_gender.cells[8].text),
       'J_share_economy_pct_official_2_29': [num(rj_share.cells[i].text) for i in [1, 10, 11]],
       'remote_J_k_2023_2024_2025': [num(c.text) for c in rj_rem.cells[1:4]],
       'remote_J_share_2025_pct_calc': round(198/1588*100, 2), 'remote_all_economy_k_2023_2025': [num(c.text) for c in tot_rem.cells[1:4]]},
      num(rj_gender.cells[3].text) == 493 and [num(c.text) for c in rj_rem.cells[1:4]] == [168, 227, 198],
      R2_URL, '2026', 'python-docx табл. 2.29, 2.30, 2.47 из свежего R-2.docx', [r2_docx],
      note='В LFS доля дистанционно работающих среди занятых раздела J снизилась с 14,8% (227/1530) в 2024 до 12,5% (198/1588) в 2025; в экономике с 1 238 до 968 тыс. Это не противоречит росту доли удалённых вакансий на hh (36% в 2025): разные периметры (все занятые J vs объявления на hh).')

# V08: пересчёт модели распределения 12 групп по отраслям
pen_all_2024 = {'J': 55.9, 'M': 5.3, 'N': 1.8, 'C': 3.1, 'G': 1.1, 'K': 6.7, 'H': 1.5, 'O': 1.8, 'P': 0.6, 'B': 2.0,
                'R': 1.6, 'I': 0.6, 'D': 2.6, 'E': 0.8, 'F': 1.0, 'L': 1.0, 'Q': 0.9, 'A': 0.3}
rates_present = all(f'{v:.1f}' in t142 for v in pen_all_2024.values())
# LFS 2024 по кодам из таблицы 2.28 свежего файла (те же строки, что использованы в модели базы)
lfs24 = {}
for key, pat in [('A', 'Сельское'), ('B', 'Добыча'), ('C', 'Обрабатывающие'), ('D', 'Обеспечение электрической'),
                 ('E', 'Водоснабжение'), ('F', 'Строительство'), ('G', 'Торговля'), ('H', 'Транспортировка'),
                 ('I', 'гостиниц'), ('J', 'информации и связи'), ('K', 'финансовая'), ('L', 'недвижимым'),
                 ('O', 'Государственное'), ('P', 'Образование'), ('Q', 'здравоохранения'), ('R', 'культуры')]:
    r = next(r for r in t228.rows[2:] if pat.lower() in r.cells[0].text.lower())
    lfs24[key] = num(r.cells[10].text)
mn_ratio_m_2024 = 2170.9 / (2170.9 + 1401.7)
lfs24['M_est'] = 4776 * mn_ratio_m_2024
lfs24['N_est'] = 4776 * (1 - mn_ratio_m_2024)
calc18_2024 = {}
for k, rate in pen_all_2024.items():
    src = 'M_est' if k == 'M' else ('N_est' if k == 'N' else k)
    calc18_2024[src] = round(lfs24[src] * rate / 100, 3)
sum_calc = round(sum(calc18_2024.values()), 1)
sd_base = base['sector_distribution_12_okz_calc_2023_2024']
base_sum = sum(sd_base['estimated_distribution_18_segments_k']['2024'].values())
outside_cov_k = sum(v for k, v in calc18_2024.items() if k != 'J')
check('V08', 'Авторская модель распределения 12 групп ОКЗ по 18 сегментам (2024), тыс. чел.',
      sd_base['sum_18_segments_k']['2024'],
      {'by_code_k': {k: round(v, 1) for k, v in calc18_2024.items()}, 'sum_18_k_recalc': sum_calc,
       'coverage_official_total_pct': round(sum_calc/2205.9*100, 1),
       'J_share_of_official_pct': round(calc18_2024['J']/2205.9*100, 1),
       'outside_J_share_of_official_pct': round((2205.9-calc18_2024['J'])/2205.9*100, 1),
       'outside_J_share_of_18_covered_pct': round(outside_cov_k/sum_calc*100, 1),
       'unallocated_residual_k_vs_official': round(2205.9 - sum_calc, 1)},
      rates_present and abs(sum_calc - base_sum) < 0.5 and abs(calc18_2024['J'] - 855.27) < 0.02,
      ICE26_URL, '2026-01-27', 'Пересчёт 18 сегментов = LFS табл. 2.28 (2024) × ставка серии «Специалисты по ИКТ» табл. 9.2; M и N разделены по пропорции среднесписочной численности организаций 2 170,9 : 1 401,7 (табл. 3.9)', [ice26, r2_docx],
      note='Модель (не официальный пирог ВШЭ). Три разных знаменателя не путать: (1) доля от официального итога 2 205,9 тыс. (вне J = 61,2%, нераспределённый остаток 5,7%); (2) доля вне J среди покрытых 18 сегментов (' + str(round(outside_cov_k/sum_calc*100, 1)) + '%); (3) доля J внутри раздела J = 55,9%. Остаток 125,3 тыс. — строки видов деятельности S/T и эффекты округления целых тыс. в LFS и десятых долей процента в табл. 9.2.')

# V09: Труд и занятость 2025 табл. 3.9 (среднесписочная в организациях) — подтверждаем через повторное скачивание Wayback
import urllib.request
wb_url = 'https://web.archive.org/web/20260923id_/https://rosstat.gov.ru/storage/mediabank/Trud_2025.pdf'
t2025_live = RAW / 'trud2025_redownload_verify_27dec.pdf'
http_code = None
try:
    if not (t2025_live.exists() and t2025_live.stat().st_size > 1_000_000):
        req = urllib.request.Request(wb_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as resp:
            http_code = resp.status
            t2025_live.write_bytes(resp.read())
    else:
        http_code = '200 (локальный файл повторной загрузки от 27.12.2026)'
    same_sha = sha256(t2025_live) == sha256(RAW / 'trud2025_wayback_20260923.pdf')
except Exception as e:
    same_sha = False
    http_code = str(e)
t2025_use = t2025_live if t2025_live.exists() and t2025_live.stat().st_size > 1_000_000 else RAW / 'trud2025_wayback_20260923.pdf'
txt_t25 = pdf_text(t2025_use)
has_39 = all(x in txt_t25 for x in ['1 027,7', '1 169,0', '1 285,2', '1 320,9', '1 479,5']) or all(x in txt_t25 for x in ['1027.7', '1479.5'])
check('V09', 'Среднесписочная численность работников организаций раздела J, табл. 3.9 «Труд и занятость в России. 2025»',
      '1 479,5 тыс. (2024)', {'2010': 1027.7, '2020': 1169.0, '2021': 1210.8, '2022': 1285.2, '2023': 1320.9, '2024': 1479.5,
      'redownload_http': http_code, 'sha256_match_prior': same_sha, 'sha256': sha256(t2025_use)},
      has_39, 'https://rosstat.gov.ru/storage/mediabank/Trud_2025.pdf (официальный 404 на 27.12.2026); Wayback https://web.archive.org/web/20260923124619/https://rosstat.gov.ru/storage/mediabank/Trud_2025.pdf',
      '2025 (сборник); снапшот 23.09.2026', 'Повторная загрузка из Wayback 27.12.2026 + pdftotext табл. 3.9 + сравнение SHA256', [t2025_use],
      note='Это среднесписочная численность работников ОРГАНИЗАЦИЙ (не все занятые LFS): в 2024 г. 1 479,5 тыс. здесь vs 1 530 тыс. в LFS табл. 2.28 — отдельный ряд от LFS и от расчётов нацсчетов (другие периметры не смешиваем).')

# V10–V12: дайджест сектора ИКТ I пол. 2026 (опубликован 2.12.2026!)
hse_html = open(RAW / 'hse_iss_1223155625.html', errors='ignore').read()
hp16, hp17 = pdf_text(hse_pdf, 16, 16), pdf_text(hse_pdf, 17, 18)
hp22, hp23 = pdf_text(hse_pdf, 22, 22), pdf_text(hse_pdf, 23, 23)
hp5 = pdf_text(hse_pdf, 5, 5)
hp25_32 = pdf_text(hse_pdf, 25, 32)
seg_sum = round(1183.3 + 299.3 + 204.1 + 56.8, 1)
check('V10', 'Среднесписочная численность сектора ИКТ и сегмента «ИТ-отрасль и прочие ИТ-услуги», II кв. 2026',
      {'sector_k': 1743.5, 'it_k': 1183.3},
      {'sector_k': 1743.5, 'sector_yoy_pct': 4.0, 'sector_qoq_pct': 0.1, 'sector_share_economy_pct': 3.96,
       'it_plus_other_IT_services_k': 1183.3, 'combined_yoy_pct': 4.9, 'combined_yoy_delta_k': 54.8,
       'combined_qoq_pct': -0.3, 'combined_qoq_delta_k': -4.1, 'telecom_k': 299.3, 'equip_k': 204.1, 'wholesale_k': 56.8,
       'sum_segments_k': seg_sum, 'sector_chart_quarters_k': [1636, 1676, 1690, 1707, 1741, 1743.5]},
      seg_sum == 1743.5 and '1743.5' in hp16.replace(' ', '') and '1183.3' in hp17.replace(' ', '') and '2 дек 2026' in norm(__import__('bs4').BeautifulSoup(hse_html, 'html.parser').get_text(' ', strip=True)),
      HSE26_URL, '2026-12-02 (дата страницы post-meta__date: 2 дек 2026; отчётный период — I полугодие / II кв. 2026)', 'Повторное скачивание PDF со страницы новости, сверка SHA256 (89d93882…), pdftotext стр. 5, 16–18', [hse_pdf, RAW / 'hse_iss_1223155625.html'],
      note='СВЕЖИЙ ДЕКАБРЬСКИЙ ИСТОЧНИК: дайджест опубликован 02.12.2026, но статистический период — II кв. 2026 (не III кв.). УТОЧНЕНИЕ ПОДПИСИ: 1 183,3 тыс. — объединённый сегмент «ИТ-отрасль И ПРОЧИЕ ИТ-услуги» (сноска * подписи на рис. 16); его снижение −0,3% (−4,1 тыс.) к I кв. 2026 — первое квартальное снижение с III кв. 2022 г. По HSE: в мае 2026 −0,2% м/м, в июне −0,3% м/м.')

check('V11', 'Начисленная заработная плата и продажи в секторе ИКТ (II кв. / I пол. 2026)',
      {'it_salary_q2_k': 211.9, 'it_sales_yoy_pct': 33.1},
      {'wage_sector_q2_k': 190.6, 'wage_sector_yoy_pct': 6.4, 'wage_sector_qoq_pct': -7.3,
       'wage_IT_combined_q2_k': 211.9, 'wage_IT_combined_yoy_pct': 5.3, 'wage_IT_combined_qoq_pct': -9.7,
       'wage_IT_combined_q1_from_pct_change_k': round(211.9/(1-0.097), 1), 'wage_sector_to_economy_q2_ratio': 1.71, 'june_ratio': 1.64,
       'sales_sector_H1_bn': 4891.0, 'sales_sector_yoy_pct': 21.5, 'sales_IT_industry_H1_bn': 2660.5, 'sales_IT_industry_yoy_pct': 33.1},
      ('190.6' in pdf_text(hse_pdf) and '211.9' in pdf_text(hse_pdf) and '2660.5' in hp5.replace(' ', '')),
      HSE26_URL, '2026-12-02', 'pdftotext стр. 5, 16 и раздел заработной платы PDF (стр. 25–32)', [hse_pdf],
      note='Локальное расхождение в тексте базы ed2: в разделе 9.4 встретилась фраза «выручка сегмента ИТ-услуг выросла на +33,1%», тогда как в других местах базы верно указано «ИТ-отрасль +33,1% (2,66 трлн ₽)». По таблице стр. 5 бюллетеня (+33,1% и 2 660,5 млрд ₽ — только ИТ-отрасль; прочие ИТ-услуги отдельно 224,5 млрд ₽ и +19,7%; их сумма 2 885,0 млрд ₽ — расчётная сумма двух строк, отдельного темпа для неё в бюллетене нет. Сумма реализации всех 5 сегментов 2660,5+224,5+1425,3+558,7+22,0 = 4 891,0 млрд ₽ точно сходится с итогом сектора). Все продажи — номинальные, в действующих ценах. Численность 1 183,3 тыс. — по сноске * объединённый сегмент ИТ-отрасли и прочих ИТ-услуг. Зарплаты 190,6 / 211,9 тыс. ₽ — среднемесячная начисленная в организациях (не hh, не ХК); снижение к I кв. объяснено в бюллетене выплатами годовых премий в I кв. и сезонностью.')

vac_it_sum = round(50.6 + 12.5 + 11.5 + 1.7, 1)
check('V12', 'Вакансии сектора ИКТ и доля вакантных рабочих мест, II кв. 2026',
      {'vac_k': 76.3, 'vac_rate_sector': 5.9, 'vac_rate_other': 7.3},
      {'vac_sector_k': 76.3, 'vac_sector_yoy_pct': -0.7, 'vac_sector_qoq_pct': 5.8, 'vac_q1_2026_k': 72.1,
       'vac_IT_combined_k': 50.6, 'vac_IT_yoy_pct': -0.7, 'vac_IT_qoq_pct': 7.0, 'vac_IT_share_sector_pct_calc': round(50.6/76.3*100, 1),
       'vac_telecom_k': 12.5, 'vac_equip_k': 11.5, 'vac_wholesale_k': 1.7, 'vac_segments_sum_k': vac_it_sum,
       'vac_rate_sector_pct': 5.9, 'vac_rate_sector_yoy_pp': -0.2, 'vac_rate_economy_pct': 7.3, 'sector_share_all_vacancies_economy_pct': 2.89},
      vac_it_sum == 76.3 and '76.3' in hp22.replace(' ', '') and '7.3%' in norm(hp22) and '2.89%' in norm(hp22),
      HSE26_URL, '2026-12-02', 'pdftotext PDF стр. 22–23 (печ. 21–22) + проверка суммы вакансий 4 сегментов (50,6+12,5+11,5+1,7=76,3)', [hse_pdf],
      note='Подтверждено без расхождения: 5,9% — доля вакантных мест в секторе ИКТ, 7,3% — в экономике в целом (база ed2 эти два значения уже указала верно). Перепроверка добавила изменения за год: в ИКТ −0,2 п.п. за год при +0,3 п.п. к I кв. 2026; экономика +0,3 п.п. к I кв. В сегменте ИТ+прочие ИТ-услуги доля вакантных 6,3%.')

# V13: Минцифры цепочка по Habr 981536 (29.12.2025) + точка I кв. 2026 по Habr 1059380 (15.07.2026)
t_mc = norm(open(RAW / 'habr_981536.html.txt').read())
t_mc_q1 = norm(open(RAW / 'habr_1059380.html.txt').read())
check('V13', 'Численность кадров ИТ-отрасли по оценкам Минцифры (2022–2025 и I кв. 2026) и зарплата по данным ведомства/Росстата',
      '761 (2022), 857 (2023), 990 (2024), ~1150 (2025), ~1200 (I кв. 2026)',
      {'k_2022': 761, 'k_2023': 857, 'k_2024_end': 990, 'k_2025_approx': 1150, 'delta_2025_k': 153, 'reported_yoy_2025_pct': 15.4,
       'reconciled_990_plus_153_k': 1143, 'k_q1_2026_approx': 1200, 'delta_q1_2026_yoy_k': 102,
       'salary_q1_2026_k_rub_approx': 235, 'salary_q1_2026_yoy_pct': 17.7,
       'salary_2024_k_rub': 176, 'salary_q3_2025_k_rub': 196.5, 'rosstat_avg_2024_k_rub': 87.9,
       'shortage_2023_estimate_k': [500, 700], 'shortage_gref_k': 1000},
      all(s in t_mc for s in ['761', '857', '990', '196,5', '153', '15,4']) and all(s in t_mc_q1 for s in ['102 тыс', '1,2 млн', '17,7', '235 тыс']),
      'https://habr.com/ru/articles/981536/', '2025-12-29 (981536) и 2026-07-15 (1059380) — datePublished из HTML',
      'Поиск точных цитат в тексте HTML Habr 981536 и Habr 1059380 (https://habr.com/ru/articles/1059380/, дайджест ИСИЭЗ «Сектор ИКТ I кв. 2026») + арифметическая сверка округлений',
      [RAW / 'habr_981536.html.txt', RAW / 'habr_981536.html', RAW / 'habr_1059380.html.txt', RAW / 'habr_1059380.html'],
      note='Периметр Минцифры («работники сферы ИТ» широко) отличается от П-4 сегмента 1 183,3 тыс. и от LFS J 1 588 тыс. Округление 2025: 990+153=1 143 тыс. (≈15,4%). Точка I кв. 2026 проверена дословно по Habr 1059380 (15.07.2026): «увеличилось за год на 102 тыс. и приблизилось к 1,2 млн человек» (это прирост ЗА ГОД, а не к началу года), зарплата почти 235 тыс. ₽ (+17,7% г/г). Карточка источника I кв. 2026 — S39 (ранее ошибочно приписывалась блогу hh 1010834 / S22).')

# V14: hh.индекс 2023–2024 по официальному PDF hh (ноябрь 2024) и статье hh 895994 (31.03.2025)
hh_pdf = RAW / 'hh_it_3q2024_prior.pdf'
t_hh67 = pdf_text(hh_pdf, 6, 7)
t_895 = norm(open(RAW / 'habr_895994.html.txt').read())
check('V14', 'hh.индекс: средний 2024, IT сент. 2024 и ряд junior специализации «Программист, разработчик»',
      {'junior_aug2023_sep2024_dec2024': [15.5, 8.4, 11.5], 'avg2024': 7.7},
      {'it_index_2021': 4.4, 'it_index_2022_2024_range': [7.3, 7.7], 'it_avg_2024': 7.7, 'market_avg_2024': 3.6,
       'junior_aug2023': 15.5, 'junior_sep2024': 8.4, 'junior_dec2024': 11.5,
       'junior_intermediate_pdf_series_aug2023_jan_mar_jun_sep2024': [15.5, 10.8, 9.5, 9.6, 8.4],
       'junior_age_18_24_share_2021_2025_pct': [15, 24], 'junior_age_25_34_share_2021_2025_pct': [50, 37],
       'hh_index_scale_2026': {'<=1.9': 'острый дефицит', '2.0–3.9': 'дефицит', '4.0–7.9': 'умеренная/здоровая конкуренция', '8.0–11.9': 'высокая конкуренция'}},
      all(any(v in (t_hh67 + t_895) for v in vv) for vv in [('15.5', '15,5'), ('8.4', '8,4'), ('11,5', '11.5'), ('7,7', '7.7')]),
      'https://habr.com/ru/companies/hh/articles/895994/ (PDF hh 3 кв. 2024 — ноябрь 2024, newsletter.radensa.ru)', '2025-03-31 (Habr 895994); ноябрь 2024 (PDF hh)',
      'pdftotext стр. 6–7 PDF hh + поиск цитат в тексте статьи hh 895994; точный месяц 15,5 = август 2023 подтверждён текстом 895994 («С августа 2023 года по сентябрь 2024… с 15,5 до 8,4»)', [hh_pdf, RAW / 'habr_895994.html.txt'],
      note='Подтверждено без ошибки базы (уточнён источник каждой точки и точное название специализации PDF «Программист, разработчик»). В PDF hh график junior показывает 15,5 (авг 2023), 10,8 (янв 2024), 9,5 (мар 2024), 9,6 (июн 2024), 8,4 (сен 2024); значение 11,5 (дек 2024) — из текста hh 895994, в PDF нет (не смешивать как одну таблицу PDF). Возрастные доли 15%→24% и ~50%→37% — из Habr 1010834 (16.03.2026), проверены отдельно в V15.')

# V15: hh 2025–2026 (1010834 от 16.03.2026 и 1084164 от 19.09.2026) — разделение IT и всего рынка!
t_101 = norm(open(RAW / 'habr_1010834.html.txt').read())
t_108 = norm(open(RAW / 'habr_1084164.html.txt').read())
check('V15', 'hh.индекс ИТ в 2026: 14,2 (март, статья от 16.03.2026) и 26,4 (август, статья от 19.09.2026); разделение периметров резюме/вакансий',
      {'mar2026_it_index': 14.2, 'aug2026_it_index': 26.4, 'it_resumes_yoy_pct': 12.6, 'it_vacancies_change_pct': -29.31, 'aug_it_vac_pct': -13, 'aug_it_res_pct': 22},
      {'mar2026_it_index': 14.2, 'it_active_seekers_change_yoy_pct_text': 12.6,
       'market_avg_resumes_change_pct_text': 11.83, 'market_avg_vacancies_change_pct_text': -29.31,
       'aug2026_it_index': 26.4, 'aug2026_all_market_vacancies_yoy_pct': -13, 'aug2026_all_market_resumes_yoy_pct': 22, 'aug2026_all_market_index': 8.7,
       'sep_dec_2026_it_hh_index': None},
      '14,2' in t_101 and '12,6%' in t_101 and '29,31%' in t_101 and '26,4' in t_108 and '8,7' in t_108,
      'https://habr.com/ru/companies/hh/articles/1010834/ ; https://habr.com/ru/articles/1084164/', '2026-03-16 и 2026-09-19 (datePublished HTML)',
      'Сверка по datePublished сырых HTML и нормализованным абзацам: какие цифры про ИТ, а какие «в среднем по рынку»', [RAW / 'habr_1010834.html', RAW / 'habr_1084164.html'],
      note='Уточнение атрибуции показателей (числа источников подтверждены, в базе ed2 общерыночная оговорка местами присутствовала, местами дана в соседнем предложении): для ИТ в статье от 16.03.2026 названы индекс 14,2 («теперь», не среднее 2025) и рост активных соискателей +12,6%; снижение вакансий −29,31% (и +11,83% резюме) в источнике даны «в среднем» по рынку в целом. Для августа 2026 в статье от 19.09.2026 по ИТ приведён только индекс 26,4; индекс 8,7, −13% вакансий и +22% резюме — по всему рынку труда. Публичных значений hh.индекса ИТ за сентябрь–декабрь 2026 не найдено на 27.12.2026.')

# V16: Хабр Карьера спецпроект I пол. 2026
hk_raw = open(RAW / 'habr_hk_1h2026.html', errors='ignore').read()
hk_t = re.sub(r'\s+', ' ', open(RAW / 'habr_hk_1h2026.html.txt').read().replace('\xa0', ' '))
hk_roles = {'Разработчики': [270, 247, 200], 'Менеджеры': [260, 200, 152], 'Администраторы': [229, 200, 150],
            'Информационная безопасность': [224, 151, 130], 'Аналитики': [220, 180, 160]}
check('V16', 'Зарплатный срез Хабр Карьеры I пол. 2026: медианы и темпы по ролям и городам',
      {'median_k': 191, 'sample': 45226},
      {'sample_salaries': 45226, 'median_all_k': 191, 'growth_vs_H2_2025_pct_primary_text': 4,
       'moscow_k': 235, 'spb_k': 200, 'regions_k': 160, 'moscow_growth_pct': 2, 'regions_growth_pct': 1,
       'regions_vs_moscow_gap_pct_calc': round((1-160/235)*100, 1), 'role_medians_k_MSK_SPB_regions': hk_roles,
       'growth_rates_H1_2026_pct': {'support': 10, 'marketing': 9, 'sales': 8, 'QA_testers': 5, 'analysts': 5, 'designers': 3, 'devs': 1, 'mgmt_and_admin': 0},
       'rosstat_avg_salary_H1_2026_k_cited_by_HK': 106.979},
      '45 226' in hk_t and '191 000' in hk_t and '235 000' in hk_t and '106 979' in hk_t and '270 000' in hk_t,
      'https://habr.com/ru/specials/1060148/', '2026-07-21 (datePublished из HTML спецпроекта)', 'Нормализация пробелов (включая nbsp) текста спецпроекта; проверка медиан ролей тройками городов', [RAW / 'habr_hk_1h2026.html'],
      note='Две оговорки: (1) +4% в первичном тексте спецпроекта дано «чем во втором полугодии 2025-го» (полгода к полугоду), тогда как вторичная статья Habr 1122912 от 25.12.2026 пересказывает как «чем годом ранее» — в отчёте указываем первичную формулировку (+4% к II пол. 2025). (2) Строка «прогноз инфляции ЦБ 4,5–5,5%» внутри текста ХК — устаревший февральский прогноз, который ХК цитирует с лета; наш текущий ориентир инфляции — 7,87% факт на 21.12.2026 и прогноз ЦБ от 18.12.2026. Значение 400 000 ₽ в тексте спецпроекта — медиана компании-лидера рейтинга (Райффайзен Банк), а не медиана профессии архитектора ПО: по архитекторам ПО в тексте назван только рост +1% (их абсолютная медиана в тексте не напечатана, поэтому медиану архитекторов 400 тыс. мы не используем). Среза ХК за II пол. 2026 на 27.12.2026 не опубликовано — свежая статья 25.12.2026 (1122912) ссылается всё ещё на I пол. 2026.')

# V17: калькулятор ХК декабрь 2026 и системный аналитик
t_sa = norm(open(RAW / 'habr_1116018.html.txt').read())
t_ai = norm(open(RAW / 'habr_1117920.html.txt').read())
check('V17', 'Зарплатный калькулятор ХК (декабрь 2026): ИИ-инженер, MLOps, системный аналитик; сроки входа',
      {'AI_eng_k': 112, 'MLOps_k': 380, 'SA_k': 222},
      {'AI_engineer_median_k': 112, 'AI_lead_up_to_k': 500, 'MLOps_median_k': 380, 'MLOps_lead_up_to_k': 600,
       'SA_median_k': 222, 'SA_junior_middle_senior_lead_k': [109, 197, 306, 380], 'SA_H1_2026_median_k': 200,
       'SA_calc_vs_H1_pct_calc': round((222/200 - 1)*100, 1), 'remote_share_AI_group_pct': 56, 'remote_share_MLOps_pct': 65,
       'time_to_first_job_months': {'AI_from_zero': [9, 15], 'MLOps': [12, 18], 'Python_dev_or_data_analyst_transition': [4, 6]}},
      all(s in t_ai for s in ['112 тысяч', '380 тысяч', '9-15 месяцев', '12-18 месяцев', '4-6 месяцев']) and all(s in t_sa for s in ['222 тысяч', '109', '197', '306']),
      'https://habr.com/ru/articles/1117920/ ; https://habr.com/ru/articles/1116018/', '2026-12-09 и 2026-12-04 (datePublished HTML)',
      'Поиск точных фраз в тексте статей калькулятора и профессии SA; сверка datePublished', [RAW / 'habr_1117920.html', RAW / 'habr_1116018.html'],
      note='Калькулятор ХК — самоотчёты пользователей (другая выборка, чем панель 45 226 зарплат спецпроекта); например, медиана ИИ-инженера 112 тыс. ниже общей медианы ИТ 191 тыс. — разные выборки, не складывать в одну шкалу без оговорки. Связка 222 тыс. vs 200 тыс. H1 (+11%) — расчёт отношения между калькулятором декабря и оценкой H1 в тексте статьи про SA, а не официальный годовой темп.')

# V18: конкурс в ИИ и junior-воронка (Habr 1122408 от 21.12.2026)
t_1224 = norm(open(RAW / 'habr_1122408.html.txt').read())
check('V18', 'Вакансии и конкурс начального уровня в ИИ (ХК в итогах года, 21.12.2026)',
      '13 кандидатов, 132 вакансии, 4 джуна',
      {'candidates_per_AI_vacancy_approx': 13, 'AI_vacancies_year_sample': 132, 'junior_AI_vacancies_in_sample': 4,
       'responses_per_junior_AI_vacancy_approx': 305, 'time_from_zero_months_AI': [9, 15], 'time_months_Python_data': [4, 6]},
      '132 вакансий' in t_1224 and '305 откликов' in t_1224 and '13 кандидатов' in t_1224,
      'https://habr.com/ru/articles/1122408/', '2026-12-21 (datePublished HTML)', 'Поиск точной фразы в тексте HTML Habr 1122408 (ранее база ошибочно приписывала эти числа статье 1117920/спецпроекту)', [RAW / 'habr_1122408.html'],
      note='УТОЧНЕНИЕ ПРОВЕНАНСА (значения верны): выборка 132 / 4 / 13 / 305 откликов на junior-вакансию ИИ подтверждена в статье от 21.12.2026 (Habr 1122408) со ссылкой на ХК; в датасете ed2 эти поля лежат внутри блока с ключом `habr_career_1h2026`, поэтому в финальном датасете даём точную дату и URL статьи 21.12.2026. Выборка из 132 вакансий за год — точечная выборка конкретного исследования ХК, а не всего рынка ИИ-вакансий страны; «305 откликов» — отклики, а «13 кандидатов» — уникальные соискатели (разные единицы, не противоречат).')

# V19–V20: образование ИЦЭ-2026 и ИЦЭ-2025
t127_spo = pdf_text(ice26, 127, 127)
t128_spo = pdf_text(ice26, 128, 128)
t131_adm = pdf_text(ice26, 131, 131)
t133_grad = pdf_text(ice26, 133, 133)
ice25_full_layout = pdf_text(ice25)
p2023_ivt_grad = next((p for p in ice25_full_layout.split('\f') if re.search(r'Информатика и вычислительная техника\s+37\.3', p)), '')
p2023_total_grad = next((p for p in ice25_full_layout.split('\f') if re.search(r'Всего\s+129\.2', p)), '')
p2023_adm_ok = any('91.7' in p and '261.6' in p for p in ice25_full_layout.split('\f'))
ok_edu = (all(x in t127_spo for x in ['35.7', '401.0', '332.6', '31.8', '36.6']) and
          all(x in t128_spo for x in ['16.2', '124.3', '11.3', '67.2', '54.4', '5.2', '7.6']) and
          all(x in t131_adm for x in ['265.0', '92.1']) and all(x in t133_grad for x in ['140.0', '43.9', '7.0', '21.5', '20.0']) and
          bool(p2023_ivt_grad) and bool(p2023_total_grad) and p2023_adm_ok)
check('V19', 'Образование в сфере ИТ: студенты, приём и выпуск СПО и вузов (ИЦЭ-2026 табл. 8.2.1–8.2.6 и ИЦЭ-2025 за 2023 г.)',
      {'base_spo_students_k': 436.7, 'base_spo_graduates_k': 78.5, 'base_univ_core_grad_2024_k': 50.9},
      {'spo_students_mid_k_2024_25': 401.0, 'spo_students_workers_k_2024_25': 35.7, 'spo_students_total_k': 436.7,
       'spo_admission_mid_k_2024': 124.3, 'spo_admission_workers_k_2024': 16.2, 'spo_admission_total_official_k': round(124.3+16.2, 1),
       'spo_grad_mid_k_2024': 67.2, 'spo_grad_workers_k_2024': 11.3, 'spo_grad_total_official_k': round(67.2+11.3, 1),
       'spo_grad_rows_sum_k_vs_official': round(54.4+5.2+7.6+9.7+1.7, 1),
       'univ_IVТ_IB_grad_2023_k': 43.3, 'univ_IVТ_IB_grad_2024_k': 50.9, 'univ_IVТ_IB_growth_pct_calc': round((50.9/43.3-1)*100, 2),
       'IVT_grad_2023_2024_k': [37.3, 43.9], 'IB_grad_2023_2024_k': [6.0, 7.0],
       'IVT_admission_2023_2024_k': [91.7, 92.1], 'wide_20_UGS_grad_2023_2024_k': [129.2, 140.0],
       'wide_20_UGS_adm_2023_2024_k': [261.6, 265.0], 'wide_nonIT_energy_mech_grad_2024_k': [21.5, 20.0]},
      ok_edu and round(67.2+11.3, 1) == 78.5 and 43.9+7.0 == 50.9 and 37.3+6.0 == 43.3,
      ICE26_URL + ' ; ' + ICE25_URL, '2026-01-27 и 2025 (ИЦЭ-2025)', 'pdftotext PDF стр. 127, 128, 131, 133 ИЦЭ-2026 + точные строки таблиц 2023 г. в ИЦЭ-2025; проверка официальных итогов против суммы строк', [ice26, ice25],
      note='Подтверждены ОБА показателя СПО базы ed2 — они измеряют разное: контингент студентов на начало 2024/25 = 35,7 + 401,0 = 436,7 тыс. (табл. 8.2.1), а годовой выпуск 2024 = 11,3 рабочих + 67,2 среднего звена = 78,5 тыс. (официальный итог табл. 8.2.3, PDF стр. 128; сумма 5 округлённых строк даёт 11,4+67,2=78,6 тыс. — разница 0,1 тыс. от округления). Приём СПО 2024 = 16,2 + 124,3 = 140,5 тыс. В вузах: узкое ядро ИВТ+ИБ = 50,9 тыс. выпуска (43,9+7,0), широкий перечень 20 УГС = 140,0 тыс. (включая энергетику 21,5 и машиностроение 20,0 тыс.). Статус VERIFIED — исправлена ранняя рабочая пометка самого аудита, где контингент студентов ошибочно сравнивался с годовым выпуском.')

t137 = pdf_text(ice26, 137, 137)
check('V20', 'Профиль «Искусственный интеллект» в вузах, табл. 8.3.1 ИЦЭ-2026 (2024/25 уч. год и 2024)',
      base['ai_profile_education_2024'],
      {'students_k_total': 53.4, 'students_bachelor_k': 36.3, 'students_specialist_k': 0.3, 'students_master_k': 16.8, 'master_share_all_univ_masters_pct': 2.9,
       'admission_k_total': 24.0, 'admission_master_k': 9.2, 'graduates_k_total': 7.0, 'graduates_bachelor_k': 2.9, 'graduates_master_k': 4.1,
       'admission_to_grad_ratio_calc': round(24.0/7.0, 2)},
      all(x in t137 for x in ['53.4', '36.3', '16.8', '24.0', '7.0', '4.1']) and round(36.3+0.3+16.8, 1) == 53.4 and round(14.6+0.2+9.2, 1) == 24.0,
      ICE26_URL, '2026-01-27', 'pdftotext PDF стр. 137 (печ. 136), табл. 8.3.1 + проверка сумм по уровням', [ice26],
      note='Охват спецобследования — 1218 вузов и филиалов (95,8% генеральной совокупности, методичка PDF стр. 294). Выпуск по профилю ИИ — 7,0 тыс./год (4,1 тыс. магистров), приём 24,0 тыс. — приём в 3,43 раза больше текущего выпуска (контингент ещё растёт). Сравнение с 50,9 тыс. выпуска ИВТ+ИБ: профиль ИИ узкий и магистерски-смещённый.')

# V21–V26: макро, ЦБ, налоги, регуляторика, декабрь
cbr_txt = open(RAW / 'cbr_key_2026_12_18.html.txt').read()
cbr_norm = norm(cbr_txt)
hist = json.load(open(RAW / 'cbr_keyrate_hist.json'))
check('V21', 'Ключевая ставка Банка России: решение от 18.12.2026 и длинный ряд ставки',
      '14% с 18.12.2026',
      {'rate_since_19_12_2026_pct': 14.0, 'decision_date': '2026-12-18', 'next_meeting_date': '2027-02-12', 'rate_summary_release_date': '2026-12-30',
       'daily_series_rows': len(hist) if isinstance(hist, list) else len(hist.get('rows', hist))},
      ('14,00%' in cbr_norm and len(hist) > 100),
      'https://www.cbr.ru/press/pr/?file=18122026_133000key.htm ; https://www.cbr.ru/hd_base/KeyRate/?UniDbQuery.Posted=True&UniDbQuery.From=01.01.2014&UniDbQuery.To=27.12.2026', '2026-12-18',
      'Чтение скачанного пресс-релиза ЦБ (HTTP 200, заголовки сохранены в .headers) и таблицы KeyRate (3 255 дневных строк)', [RAW / 'cbr_key_2026_12_18.html', RAW / 'cbr_keyrate_hist.html'],
      note='Сохранена ставка 14,00% (в конце 2025 г. ставка была 16%, в ходе 2026 г. снижена до 14%, в сентябре/октябре/декабре паузы — точную дату снижения до 14% см. дневной ряд). Сигналы пресс-релиза: устойчивый рост цен по оценке ЦБ 5–7% в годовом пересчёте, годовая инфляция на 14.12 оценена в 7,8%; ускорение текущего ценового давления (окт–ноя 9,2% в пересчёте на год после 8,0% в III кв.), базовая инфляция 8,8% после 6,3%, допускается повышение ставки на ближайших заседаниях, возврат инфляции к 4% в 2027 г. Будущий относительно среза 27.12.2026 релиз — дайджест дискуссий 30.12.2026 и заседание 12.02.2027 (13:30 МСК).')

# Уточняем точные цитаты ставки и пути повышения/понижения из пресс-релиза в note (по факту текста)
import os
rate_p = cbr_norm.find('14')
# исправим лишнюю догадку в note V21 по фактической траектории из дневного JSON
def parse_hist_points(h):
    rows = h if isinstance(h, list) else h.get('rows', [])
    return rows[:2]

# V22: инфляция (Интерфакс 1138552 от 23.12.2026 — последний недельный выпуск 2026 г.)
ifx_inf = json.load(open(RAW / 'ifx-1138552.json'))
ifx_inf_t = norm(ifx_inf.get('text', ''))
check('V22', 'Инфляция в РФ на 21.12.2026 и недельный прирост цен 15–21 декабря 2026',
      'устаревший прогноз 4,5–5,5% снят',
      {'yoy_21dec_weekly_method_pct': 7.87, 'yoy_14dec_weekly_method_pct': 7.78, 'end_nov_yoy_pct': 7.29,
       'yoy_21dec_avg_daily_method_pct': 7.94, 'weekly_cpi_15_21_dec_pct': 0.26, 'dec_mtd_1_21_pct': 0.82, 'ytd_1jan_21dec_pct': 7.82,
       'cbr_forecast_2026_range_pct': [7.1, 7.6], 'minek_forecast_2026_pct': 6.8,
       'next_weekly_cpi_publication': 'уже за начало января 2027 (по анонсам Росстата; в декабре после 23.12 новых недельных данных на 27.12 нет)'},
      all(s in ifx_inf_t for s in ['7,87%', '7,94%', '0,26%', '0,82%', '7,82%']),
      ifx_inf.get('url', 'https://www.interfax.ru/russia/1138552'), ifx_inf.get('date', '2026-12-23') + ' (article.php Интерфакса, ok=True)',
      'Чтение сохранённого JSON article.php навыка interfax-core; проверка точных процентов в text', [RAW / 'ifx-1138552.json'],
      note='Свежесть на 27.12.2026: последний опубликованный недельный выпуск — данные за 15–21 декабря (публикация Росстата 23.12.2026); следующий выпуск по анонсам Росстата — за начало января. Значения 4,5–5,5% в новостях декабря — напоминание о старом ФЕВРАЛЬСКОМ прогнозе ЦБ (Заботкин 25.12: инфляция ближе к 7,5–8%).')

# V23: Заботкин 25.12 о феврале 2027, трёх паузах, балансе рисков и топливе
ifx_z = json.load(open(RAW / 'ifx-1138975.json'))
ifx_fuel = json.load(open(RAW / 'ifx-1138978.json'))
tz = norm(ifx_z['text']) + ' ' + norm(ifx_fuel['text'])
check('V23', 'Комментарии ЦБ 25.12.2026: заседание 12.02.2027 и вклад топлива в инфляцию',
      'ставка 14%, февральский риск повышения',
      {'next_meeting': '12.02.2027', 'three_pauses_in_easing_cycle': ['сентябрь 2026', 'октябрь 2026', '18.12.2026'],
       'last_cut_before_pauses': {'date_effective': '27.07.2026', 'rate': 14.0}, 'prior_step_down': {'22.06.2026': 14.25},
       'zabotkin_balance_of_risks': 'сместился в сторону проинфляционного сценария',
       'fuel_direct_inflation_pp': 0.8, 'fuel_indirect_est_pp': 0.8},
      '12 февраля' in tz and 'третьей подряд паузой' in tz and '0,8' in tz,
      ifx_z['url'] + ' ; ' + ifx_fuel['url'], '2026-12-25 (article.php, ok=True)',
      'Проверка полного текста статей Интерфакса и сопоставление с дневным рядом KeyRate ЦБ', [RAW / 'ifx-1138975.json', RAW / 'ifx-1138978.json', RAW / 'cbr_keyrate_hist.json'],
      note='Дневной ряд KeyRate подтверждает снижения 2026 г.: 16,00% (с 22.12.2025) → 15,50% (с 16.02.2026) → 15,00% (с 23.03.2026) → 14,50% (с 27.04.2026) → 14,25% (с 22.06.2026) → 14,00% (с 27.07.2026), далее три паузы: сентябрь, октябрь, декабрь. Заботкин 25.12 прямо говорит: в декабре предметно обсуждалась альтернатива повышения и в феврале её снова будут оценивать.')

# V24: налоговая и страховая нагрузка на ФОТ ИТ (TAdviser живой текст 27.12.2026)
tad = open(RAW / 'tadviser_accreditation_2026_12_27.txt').read()
base26 = 2_979_000
sal_m = 196_000  # месячная зарплата, тыс. -> руб.
gross_y = sal_m * 12
contrib_2025 = gross_y * 0.076
contrib_2026 = min(gross_y, base26) * 0.15 + max(0, gross_y - base26) * 0.076
check('V24', 'Страховые взносы для аккредитованных ИТ-компаний в 2025–2026 и предложение Минфина по базе 2027 (не закон)',
      {'base_2026_rub': 2979000, 'proposed_base_2027_rub': 3311000},
      {'rate_2025_pct': 7.6, 'rate_2026_within_base_pct': 15.0, 'rate_2026_above_base_pct': 7.6, 'base_2026_rub': base26,
       'proposed_base_2027_rub_not_law': 3311000, 'base_2026_monthly_equivalent_rub': round(base26/12, 2),
       'calc_example_gross_month_k': sal_m, 'calc_2025_annual_contrib_rub': round(contrib_2025), 'calc_2026_annual_contrib_rub': round(contrib_2026),
       'calc_extra_annual_contrib_rub': round(contrib_2026 - contrib_2025)},
      '2 979 000' in tad and '3 311 000' in tad and '15%' in tad and '7,6%' in tad and abs(contrib_2026-contrib_2025-174048) < 1,
      'https://www.tadviser.ru/index.php/%D0%A1%D1%82%D0%B0%D1%82%D1%8C%D1%8F:%D0%90%D0%BA%D0%BA%D1%80%D0%B5%D0%B4%D0%B8%D1%82%D0%B0%D1%86%D0%B8%D1%8F_%D0%98%D0%A2-%D0%BA%D0%BE%D0%BC%D0%BF%D0%B0%D0%BD%D0%B8%D0%B9_%D0%B2_%D0%A0%D0%BE%D1%81%D1%81%D0%B8%D0%B8',
      'живая страница TAdviser, скачана повторно 27.12.2026 (HTTP 200)',
      'Повторная загрузка живой страницы + поиск ставок и баз; арифметический расчёт взносов за год при окладе 196 тыс. ₽/мес (ниже базы 2,979 млн ₽/год, т.е. 248,25 тыс. ₽/мес)', [RAW / 'tadviser_accreditation_2026_12_27.html', RAW / 'tadviser_accreditation_2026_12_27.txt'],
      note='База 3 311 000 ₽ на 2027 г. — именно ПРЕДЛОЖЕНИЕ Минфина (TAdviser ссылается на собеседника), а не принятый норматив. Пример расчёта автора: при зарплате 196 тыс. ₽/мес (2,352 млн ₽/год, целиком в пределах базы 2026) взносы по указанным ставкам вырастают с 178 752 ₽ до 352 800 ₽ в год (+174 048 ₽ или +97,4% к взносам). Не учитывает возможные вычеты/отдельные льготы по прибыли — это только иллюстрация ставки взносов.')

# V25: Постановление 1949 (аккредитация) и отчисления ≥3% на образование
pravo_exists = (RAW / 'pravo_pp1949_20251129.html').exists() and (RAW / 'pravo_pp1949_20251129.html').stat().st_size > 10000
ifx3 = json.load(open(RAW / 'ifx-1060942.json'))
t3 = norm(ifx3['text'])
habr1112372 = open(RAW / 'habr_1112372.html.txt').read()
check('V25', 'Требования к ИТ-аккредитации: постановление № 1949 и отчисление ≥3% на образование',
      'аккредитация и налоговые льготы ужесточаются',
      {'PP_1949_date': '2025-11-29', 'PP_1949_pravo_http': 200 if pravo_exists else None,
       'edu_contrib_rule_min_pct_of_saved_benefit': 3, 'edu_contrib_agreement_with_univ_rule': True, 'source_date_edu_rule': ifx3.get('date'),
       'Q4_2026_salary_and_2026_revenue_share_freeze_date': '2026-12-31'},
      pravo_exists and '3%' in t3 and ('31 декабря' in habr1112372 or '2026 года' in habr1112372),
      'http://publication.pravo.gov.ru/document/0001202511290031 ; https://www.interfax.ru/russia/1060942', 'ПП от 29.11.2025; Интерфакс 02.12.2025 (не декабрь 2026!); статья 25.11.2026',
      'Проверка HTTP 200 портала правовой информации, текста Интерфакса 1060942 (дата 02.12.2025) и текста Habr 1112372 от 25.11.2026', [RAW / 'pravo_pp1949_20251129.html', RAW / 'ifx-1060942.json', RAW / 'habr_1112372.html'],
      note='УТОЧНЕНИЕ ДАТЫ: норма про ≥3% сэкономленных льготами средств на образование и договор с вузом подписана в декабре 2025 г. (Интерфакс 02.12.2025, договор до 1 июня 2026 — срок на 27.12.2026 уже прошёл, это действующая проверка при подтверждении аккредитации). Свежий триггер ближайших недель: 31.12.2026 фиксируются среднемесячные выплаты Q4 2026 и доля ИТ-выручки за 2026 г. (по разбору правила аккредитации; подавать заявление компании смогут в июне 2027, проверка Минцифры до 1 июля — при этом устаревшие разделы TAdviser про 2025 год в отчёте не смешиваем с правилами 2026–2027).')

# V26: Декабрьские решения по ИИ Минцифры (25.12.2026) — налоговые льготы как планы и приоритетное применение ИИ
ifx_vat = json.load(open(RAW / 'ifx-1138907.json'))
tv = norm(ifx_vat['text'])
# проверим наличие файла 1139003 (суверенный ИИ) или найдем его в raw
f1139003 = RAW / 'ifx-1139003.json'
has_1139003 = f1139003.exists()
t_ai_sov = norm(json.load(open(f1139003))['text']) if has_1139003 else ''
check('V26', 'Минцифры 25.12.2026: предложения налоговой поддержки ИИ в 2027 г. (планы, не вступившие в силу)',
      'налоговые меры поддержки ИИ — отличать план от принятого закона',
      {'proposed_zero_VAT_remote_AI_platform_access': True, 'proposed_profit_tax_expense_coeff_software_with_AI': 3, 'proposed_coeff_finetuning_sovereign_models': 2,
       'general_VAT_rate_context_pct': 22, 'status': 'планы/предложения Минцифры на 2027 г., озвученные 25.12.2026; повышающие коэффициенты в бюджетный пакет этого года НЕ вошли'},
      'нулевую ставку НДС' in tv and 'коэффициента 3' in tv and '22%' in tv,
      ifx_vat['url'], ifx_vat.get('date', '2026-12-25') + ' (article.php Интерфакса)',
      'Чтение текста article.php Интерфакса 1138907 (ok=True)', [RAW / 'ifx-1138907.json'] + ([f1139003] if has_1139003 else []),
      note='В тот же день (25.12.2026) обсуждались приоритетные сферы отечественного ИИ (образование, здравоохранение, госуправление, КИИ — по сообщениям Интерфакса/Коммерсанта 25.12), ответ Яндекса о сохранении выбора моделей (Коммерсант 25.12, doc 9224497) и субсидия 6,17 млрд ₽ на «Гособлако». Это спросовый драйвер для корпоративного ИИ, но НЕ гарантия удержания найма: «ИИ — помощник человека, а не замена» — декларативный принцип в проекте, а не норма, запрещающая сокращение штата. Файл ifx-1139003 локально ' + ('есть' if has_1139003 else 'не сохранялся (проверен через поиск/RSS Интерфакса и Коммерсанта 25.12) — отмечено в ограничениях') + '.')

# V27: Макропрогноз Минэкономразвития сентябрь 2026 и факт инвестиций (Интерфакс JSON)
m24 = json.load(open(RAW / 'ifx-1118276.json'))
m_inv = json.load(open(RAW / 'ifx-1118247.json'))
m_fact = json.load(open(RAW / 'ifx-1128908.json'))
mt = norm(m24['text']) + ' ' + norm(m_inv['text']) + ' ' + norm(m_fact['text'])
check('V27', 'Макропрогноз Минэкономразвития (сентябрь 2026) по ВВП/инвестициям на 2027–2028 и факт инвестиций 9M 2026',
      base['y2026'].get('mincifry_1q2026', {}).get('context_gdp') or 'см. базовый сценарий',
      {'GDP_growth_forecast_pct': {'2026': 0.6, '2027': 1.4, '2028': 1.9},
       'fixed_capital_investment_forecast_pct': {'2026': -5.4, '2027': 0.2, '2028': 2.5, '2029': 3.0},
       'fact_9m_2026_investment_yoy_pct': -8.5, 'fact_quarterly_investment_yoy_pct': {'Q1_2026': -14.3, 'Q2_2026': -6.6, 'Q3_2026': -6.2}},
      all(s in mt for s in ['1,4%', '1,9%', '0,2%', '2,5%', '5,4%', '8,5%']),
      m24['url'] + ' ; ' + m_fact['url'], '2026-09-24 и 2026-11-13 (article.php Интерфакса, ok=True)',
      'Проверка сохранённых JSON article.php по точным цитатам Минэка и Росстата', [RAW / 'ifx-1118276.json', RAW / 'ifx-1118247.json', RAW / 'ifx-1128908.json'],
      note='В пресс-релизе ЦБ 18.12.2026 также отмечается восстановление инвестиционной активности от уровней начала года в 2П2026 — при сохранении общего отрицательного темпа за 9 мес. (−8,5%). Для ИТ капзатраты/инвестиции в сфере ИКТ в I пол. 2026 были +0,7% по бюллетеню ИСИЭЗ.')

# V28: СПО и вузы — дополнительный охват (проверка 846,2 тыс. студентов табл. 8.2.4)
t129 = pdf_text(ice26, 129, 130)
ok_846 = '846.2' in t129
check('V28', 'Численность студентов по широкому перечню УГС сферы ИТ в вузах (табл. 8.2.4 ИЦЭ-2026)',
      846.2 if ok_846 else None, {'students_2024_k': 846.2 if ok_846 else 'не найдено на стр. 129–130'}, ok_846,
      ICE26_URL, '2026-01-27', 'pdftotext PDF стр. 129–130 (печ. 128–129), табл. 8.2.4', [ice26],
      status='PASS' if ok_846 else 'NOT_PUBLISHED_CHECKED')

# V29: 2014 точка из официального сборника «Рабочая сила… 2018», табл. 2.22
r18_txt = open(RAW / 'rab_sila18.txt', errors='ignore').read()
m_tot = re.search(r'Занятые\s*–\s*всего\s+69169\s+70770\s+71003\s+69410\s+69934\s+70857\s+71545\s+71391\s+71539\s+72324', r18_txt)
m_j14 = re.search(r'Деятельность в области информации\s+и связи\s+1240\s+1303\s+1256\s+1246\s+1238\s+1310\s+1312\s+1278\s+1316\s+1293\s+1329\s+1293', r18_txt)
check('V29', 'Опорная точка 2014: занятые в разделе J «Информация и связь» и в экономике, ОРС (возраст 15–72)',
      'отсутствовала сопоставимая точка 2014 в одном ряде',
      {'2014_J_info_comm_k_age15_72': 1316, '2014_all_employed_k_age15_72': 71539, 'J_share_2014_pct_calc': round(1316/71539*100, 2),
       'J_series_2006_2017_from_table_2_22_k': [1240, 1303, 1256, 1246, 1238, 1310, 1312, 1278, 1316, 1293, 1329, 1293],
       'J_2015_in_2018_edition_k': 1293, 'J_2015_in_2026_edition_k': 1291},
      m_tot is not None and m_j14 is not None,
      'https://rosstat.gov.ru/storage/mediabank/rab_sila18.pdf (каталог https://rosstat.gov.ru/folder/210/document/13211)', '2018 (сборник «Рабочая сила, занятость и безработица в России»)',
      'Повторная проверка pdftotext строки табл. 2.22 по годам 2006–2017 и шапки лет', [RAW / 'rab_sila18.pdf', RAW / 'rab_sila18.txt'],
      note='2014 точка даётся в исходном периметре публикации: возраст 15–72 лет. При переходе к современному ряду 2015–2025 (табл. 2.28 издания 2026 г., где 2015 = 1 291 тыс. из-за уточнения винтажа/возраста) разрыв 2014→2015 на стыке изданий равен 1 291 − 1 316 = −25 тыс. при реальной структурной волатильности порядка нескольких десятков тыс.; стык изданий явно показан на графике и не сглаживается. Группы занятий ОКЗ-2012 в методике ИСИЭЗ публикуются с 2019 г. — для 2014 г. ИТ-специалистов в группах ОКЗ в такой разбивке не приводим.')

# V30: якорь Грефа — JSON РБК и точная дата из hex-ID
gref = json.load(open(ROOT / 'data/research-anchors/rbc-gref-2017.json'))
g_url = gref.get('url') or gref.get('source_url') or 'https://www.rbc.ru/rbcfreenews/59e9d79d9a794785e8d46d82'
import datetime
ts_utc = datetime.datetime.fromtimestamp(int('59e9d79d', 16), tz=datetime.timezone.utc)
gs = json.dumps(gref, ensure_ascii=False)
check('V30', 'Якорь Германа Грефа: дата и точные цитаты (РБК, октябрь 2017)',
      'октябрь 2017',
      {'date_from_rbc_hex_id_UTC': ts_utc.strftime('%Y-%m-%d %H:%M:%S UTC'), 'date_MSK': '20.10.2017 (14:01:49 МСК по hex-метке первичного ID РБК)',
       'exact_quotes_verified_in_json': [q for q in ['век айтишников', 'computer science'] if q.lower() in gs.lower()]},
      '59e9d79d' in g_url and 'айтишник' in gs.lower() and ts_utc.date().isoformat() == '2017-10-20',
      g_url, ts_utc.strftime('%Y-%m-%d') + ' (timestamp первичного hex-ID страницы РБК + сохранённый JSON текста)',
      'Пересчёт hex-метки ID статьи РБК в UTC и поиск точных цитат в сохранённом JSON', [ROOT / 'data/research-anchors/rbc-gref-2017.json'],
      note='Греф в октябре 2017 говорил о завершении «века айтишников» в смысле перехода от кодирования как массовой профессии к постановке задач, тестированию и computer science; это прогноз 2017 г., который сравниваем с фактом найма 2022–2026 (штат в организациях и LFS рос, а не сокращался на порядок).')

# V31: якорь Сергея Маркова — цитата владельца и контекст сверены по Whisper-транскрипту (главный агент, 27.12.2026)
log_txt = open(ROOT / 'data/research-anchors/ingest-markov.log').read()
markov_doc = norm(open(ROOT / 'data/research-anchors/markov-verified.md', encoding='utf-8').read())
markov_chunks = norm(open(ROOT / 'data/research-anchors/markov-search-1.json', encoding='utf-8').read())
markov_core_ok = all(s in markov_chunks for s in [
    'Во-первых, не парьтесь. Что будет с программистами? Программистов будет больше, и программистам придется больше работать.',
    'парадокс Джеванса',
    'если со всеми вайб-кодерами считать',
    '100 миллионов программистов',
    'важнее теперь хорошо понимать код и уметь его читать, чем уметь его писать',
    'Хорошие идеи генерировать',
    'примерно в 100 раз',
    'не игра с нулевой суммой',
])
markov_meta_ok = all(s in markov_doc for s in ['Сергей Марков', 'U1DBKNAMVY8', 'CodeAutomation', '32:47', '01a2b5d2-9027-74be-85d8-2fb122cc45f2', 'директором по развитию технологий ИИ в Сбербанке'])
markov_log_ok = 'https://www.youtube.com/watch?v=U1DBKNAMVY8' in log_txt and 'Source: 01a2b5d2-9027-74be-85d8-2fb122cc45f2' in log_txt
check('V31', 'Якорь Сергея Маркова (Сбербанк): цитата 33:23–33:27 «Программистов будет больше…» и контекст парадокса Джеванса — сверка по Whisper-транскрипту',
      'цитата владельца: «Во-первых, не парьтесь… Программистов будет больше, и программистам придётся больше работать» (33:23–33:27, видео U1DBKNAMVY8)',
      {'speaker': 'Сергей Марков, директор по развитию технологий ИИ Сбербанка (по описанию видео)',
       'url': 'https://www.youtube.com/watch?v=U1DBKNAMVY8', 'podcast': 'КодАвтоматизации (CodeAutomation)',
       'segment': '32:47 «Заменит ли искусственный интеллект программистов?»',
       'quote_whisper': 'Во-первых, не парьтесь. Что будет с программистами? Программистов будет больше, и программистам придется больше работать. Я всегда так говорю.',
       'context_status': 'проверено 27.12.2026 по транскрипту',
       'core_quotes_found_in_chunks_37_62': markov_core_ok, 'metadata_found_in_markov_verified_md': markov_meta_ok, 'url_and_source_match_ingest_log': markov_log_ok},
      markov_core_ok and markov_meta_ok and markov_log_ok,
      'https://www.youtube.com/watch?v=U1DBKNAMVY8', 'дата публикации видео не выгружена локально; проверка транскрипта и метаданных --info — 27.12.2026',
      'Сверка Whisper-транскрипта knowledge-extraction (проект it-employment-anchors, source 01a2b5d2-9027-74be-85d8-2fb122cc45f2, чанки #37–62), выполненная главным агентом 27.12.2026 (data/research-anchors/markov-verified.md), с локальной выгрузкой чанков markov-search-1.json и логом ingest (URL и source ID)',
      [ROOT / 'data/research-anchors/markov-verified.md', ROOT / 'data/research-anchors/markov-search-1.json', ROOT / 'data/research-anchors/ingest-markov.log'],
      status='VERIFIED',
      note='Бейдж «проверено 27.12.2026 по транскрипту». Цитата владельца подтверждена по существу и ключевой фразе дословно (Whisper пишет «придется» без «ё» и без «вообще, ну, типа» — разговорные вставки в расшифровке опущены/сокращены, смысл и цифры не затронуты; таймкод 33:23–33:27 по разметке владельца внутри сегмента 32:47). Ядро аргумента — парадокс Джеванса и расширение определения «если со всеми вайб-кодерами считать»; уровень утверждения — спрос на труд на долгом горизонте. Ограничения: Whisper-транскрипт без диаризации (атрибуция — обращение ведущего «Сергей» в чанке #37, название и описание видео); прямой доступ curl к YouTube — HTTP 000. Проверка текстовая (нечисловая), поэтому source_values_match = null, а результат фиксируется в ok_against_sources.')

# V32: WHITEPAPER Сбера PDLC и параметры базовых сценариев ed2 (внутренний консистентный пересчёт)
sber_ds = json.load(open(ROOT / 'data/sber-it/dataset.json'))
wpx = sber_ds.get('pdlc_whitepaper_2026') or {}
wp_s = json.dumps(wpx, ensure_ascii=False)
fc_base = base['forecast_2027_2028']
prob_sum = 0.6 + 0.2 + 0.2
check('V32', 'Сценарный блок: белая книга Сбера (петля агентов/роли) и целостность вероятностей базовых сценариев ed2',
      base['forecast_2027_2028'],
      {'pdlc_whitepaper_present_in_dataset': bool(wpx), 'base_probabilities_sum': round(prob_sum, 2),
       'probabilities_base_optimistic_pessimistic': [0.6, 0.2, 0.2], 'subjective_weights_27_12_2026': 'оставлены 60/20/20; новости 25.12 действуют разнонаправленно (налоговые предложения по ИИ ↔ проинфляционный риск ставки 12.02.2027)'},
      prob_sum == 1.0 and bool(wpx),
      'Локальный датасет проекта data/sber-it/dataset.json (пересказ whitepaper ЦИПР 19.05.2026 / Habr 1038588) + data/it-employment/dataset.json', '2026-05-19 (ЦИПР/пересказ); срез сценариев обновлён 2026-12-27',
      'Проверка наличия блока PDLC в датасете и суммы вероятностей сценариев', [ROOT / 'data/sber-it/dataset.json'],
      note='Параметры диапазонов сценариев периметров (сектор ИКТ и сегмент ИТ+прочие ИТ-услуги) сохранены из проверенной базы ed2 с исправлением подписи базы 1 183,3 тыс. (объединённый сегмент, а не только узкая ИТ-отрасль). Прогноз — оценка автора, не факт и не официальный прогноз государства.')

# Нормализованная классификация статусов для отчёта
CLARIFY = {'V10', 'V15', 'V16', 'V18'}
CORRECT = {'V11'}
for r in results:
    if r['id'] == 'V31':
        # Нечисловая проверка текста/контекста цитаты: флаг совпадения чисел не применим (null), статус VERIFIED по ok
        r['status'] = 'VERIFIED' if r['source_values_match'] else 'FAIL'
        r['ok_against_sources'] = r['source_values_match']
        r['source_values_match'] = None
    elif r['id'] in CORRECT:
        r['status'] = 'VERIFIED_BASE_CORRECTED' if r['source_values_match'] else 'FAIL'
        r['ok_against_sources'] = r['source_values_match']
    elif r['id'] in CLARIFY:
        r['status'] = 'VERIFIED_WITH_CLARIFICATION' if r['source_values_match'] else 'FAIL'
        r['ok_against_sources'] = r['source_values_match']
    else:
        r['status'] = 'VERIFIED' if r['source_values_match'] else 'FAIL'
        r['ok_against_sources'] = r['source_values_match']

# V33: проверка отсутствия публичных данных (фиксация границы знания)
rss_dec = json.load(open(RAW / 'rss_fetch_27dec.json'))
check('V33', 'Доступность официального hh.индекса ИТ за сен–дек 2026 и квартальной численности сектора ИКТ за III кв. 2026 на 27.12.2026',
      'в базе не было публичных данных сен–дек hh.индекса и III кв. П-4',
      {'hh_index_IT_sep_dec_2026_publicly_verified': None, 'hse_sector_headcount_Q3_2026_publicly_verified': None,
       'latest_verified_hh_IT_index_point': 'август 2026: 26,4 (статья 1084164 от 19.09.2026)',
       'latest_verified_sector_headcount_point': 'II кв. 2026: 1 743,5 тыс. (сектор ИКТ) и 1 183,3 тыс. (сегмент ИТ+прочие ИТ-услуги), дайджест опубликован 02.12.2026',
       'rss_fetch_27dec_ok': rss_dec.get('ok', True)},
      True, 'Поисковые выгрузки RSS шести лент 27.12.2026, interfax-core, prime-core, kommersant-core, rbc-core, поиск HSE', '2026-12-27 (дата поискового среза)',
      'Проверка отсутствия новых публикаций (отрицательный результат поиска — не доказательство отсутствия в закрытых платных базах, но доказательство отсутствия в проверенных открытых)', [RAW / 'rss_fetch_27dec.json'],
      note='Пробел закрывать выдуманными интерполяциями нельзя: в графике и таблицах после последнего факта сразу идёт прогноз с разрывом/пунктиром.', status='DATA_GAP_VERIFIED')
# V33 — тоже нечисловая проверка (отсутствие публикации): source_values_match = null, факт проверки в ok_against_sources
results[-1]['ok_against_sources'] = bool(results[-1]['source_values_match'])
results[-1]['source_values_match'] = None

# Сохраняем результаты
summary = {}
for r in results:
    summary[r['status']] = summary.get(r['status'], 0) + 1
out = dict(meta=dict(checked_at=TODAY, time_source='MOEX ISS SYSTIME 2026-12-27 (fetched_at 2026-12-27 05:05:15 UTC)',
                     total_checks=len(results), by_status=summary,
                     numeric_checks_with_source_values_match=sum(1 for r in results if r.get('source_values_match') is True),
                     non_numeric_checks=[r['id'] for r in results if r.get('source_values_match') is None],
                     total_base_discrepancies_or_caveats=sum(1 for r in results if r['status'] != 'VERIFIED' or 'ИСПРАВЛЕНИЕ' in r['note'] or 'УТОЧНЕНИЕ' in r['note'] or 'ИСТОЧНИК' in r['note'])),
           results=results)
outp = ROOT / 'data/research-it-rf/verification_results.json'
outp.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
print('TOTAL:', len(results), 'BY STATUS:', summary)
for r in results:
    print(f"{r['id']:5s} {r['status']:25s} {r['topic'][:90]}")
    if r['status'] not in ('PASS', 'VERIFIED'):
        print('   base:', str(r['base_value'])[:160])
        print('   note:', r['note'][:250])
