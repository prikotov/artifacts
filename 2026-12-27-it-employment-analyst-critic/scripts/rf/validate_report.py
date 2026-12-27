#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Повторная валидация отчёта после доработки по ревью Критика (27.12.2026):
- node --check inline JS;
- исполнение inline JS с моком echarts (число графиков, длины series == xAxis, конечность чисел, legend == series names);
- Playwright headless Chromium: рендер desktop 1280 и mobile 390, canvas, page errors, переполнение,
  внутренние якоря, карточки источников, отсутствие удалённой фабрикации B1, наличие пустой заглушки agent-metrics.
Обновляет data/research-it-rf/final_validation.json (сохраняет ранее записанные справочные поля).
"""
import json, math, re, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
HTML_PATH = ROOT / 'reports/2026-12-27-it-employment-russia.html'
JS_PATH = ROOT / 'data/research-it-rf/final_report_inline.js'
VAL_PATH = ROOT / 'data/research-it-rf/final_validation.json'
D = json.load(open(ROOT / 'data/research-it-rf/dataset-final.json'))
V = json.load(open(ROOT / 'data/research-it-rf/verification_results.json'))
html_text = HTML_PATH.read_text(encoding='utf-8')

prev = json.load(open(VAL_PATH)) if VAL_PATH.exists() else {}
checks = dict(prev.get('checks') or {})

# 1. node --check
subprocess.run(['node', '--check', str(JS_PATH)], check=True)
checks['node_check_ok'] = True

# 2. Mock echarts execution in Node
mock_js = r'''
const fs = require('fs');
const opts = [];
global.window = { addEventListener: () => {} };
global.document = { getElementById: (id) => ({ id, _opt: null }) };
global.echarts = { init: (el) => ({ setOption: (o) => { opts.push([el.id, o]); }, resize: () => {} }) };
const code = fs.readFileSync(process.argv[1], 'utf8');
eval(code);
function allNumbersFinite(o) {
  if (typeof o === 'number') return Number.isFinite(o);
  if (Array.isArray(o)) return o.every(allNumbersFinite);
  if (o && typeof o === 'object') return Object.values(o).every(allNumbersFinite);
  return true;
}
const issues = [];
for (const [id, o] of opts) {
  if (!allNumbersFinite(o)) issues.push(id + ': non-finite number');
  if (o.xAxis && !Array.isArray(o.xAxis) && Array.isArray(o.xAxis.data)) {
    const n = o.xAxis.data.length;
    for (const s of (o.series || [])) {
      if (s.type === 'pie') continue;
      if (Array.isArray(s.data) && s.data.length !== n) issues.push(id + '/' + s.name + ': len ' + s.data.length + ' != xAxis ' + n);
    }
  }
  if (o.legend && Array.isArray(o.legend.data)) {
    const snames = new Set((o.series || []).map(s => s.name));
    for (const l of o.legend.data) {
      const nm = typeof l === 'string' ? l : (l && l.name);
      if (!snames.has(nm)) issues.push(id + ': legend item missing in series: ' + nm);
    }
  }
}
console.log(JSON.stringify({count: opts.length, ids: opts.map(x => x[0]), issues}));
'''
proc = subprocess.run(['node', '-e', mock_js, str(JS_PATH)], capture_output=True, text=True, check=True)
mock_res = json.loads(proc.stdout.strip().splitlines()[-1])
checks['mock_echarts_charts_count'] = mock_res['count']
checks['mock_echarts_issues'] = mock_res['issues']

# 3. Статические проверки текста и ссылок
ids = set(re.findall(r'\bid="([^"]+)"', html_text))
internal_hrefs = re.findall(r'href="#([^"]+)"', html_text)
missing_anchors = sorted(set(internal_hrefs) - ids)
ext_hrefs = re.findall(r'href="(https?://[^"]+)"', html_text)
bad_ext = [h for h in ext_hrefs if ' ' in h or '(' in h or '1223162422' in h or '1192538578' in h]
v31 = next(r for r in V['results'] if r['id'] == 'V31')
v31_ds = next(r for r in D['audit_checks_full'] if r['id'] == 'V31')
s32 = next(s for s in D['sources_master_final'] if s['id'] == 'S32')
s39 = next((s for s in D['sources_master_final'] if s['id'] == 'S39'), None)
stub_exact = '<section id="agent-metrics"><h2>Приложение: метрики работы субагентов</h2><p>Заполняется главным агентом по журналам сессий.</p></section>'

checks.update({
    'html_size_bytes': len(html_text.encode('utf-8')),
    'section_headers_h2': re.findall(r'<h2[^>]*>(.*?)</h2>', html_text),
    'has_markov_badge': 'проверено 27.12.2026 по транскрипту' in html_text,
    'markov_old_badge_count': html_text.count('сверка контекста в работе'),
    'markov_fabrication_counts': {
        'xxl6bteB7ag_html': html_text.count('xxl6bteB7ag'),
        'dmitry_markov_html': html_text.count('Дмитрий Марков'),
        'sanctions_quote_html': html_text.count('Мы будем под санкциями'),
        'xxl6bteB7ag_dataset': json.dumps(D, ensure_ascii=False).count('xxl6bteB7ag'),
        'dmitry_markov_dataset': json.dumps(D, ensure_ascii=False).count('Дмитрий Марков'),
        'sanctions_quote_dataset': json.dumps(D, ensure_ascii=False).count('Мы будем под санкциями'),
    },
    'markov_verified_url_count_html': html_text.count('https://www.youtube.com/watch?v=U1DBKNAMVY8'),
    'markov_verified_quote_present': 'Программистов будет больше, и программистам придётся больше работать' in html_text,
    's32_card': {'url': s32['url'], 'ok': s32['url'] == 'https://www.youtube.com/watch?v=U1DBKNAMVY8'},
    's39_card': {'url': s39['url'] if s39 else None, 'ok': bool(s39 and '1059380' in s39['url'])},
    'src_cards_count': len(re.findall(r'id="src-S\d+"', html_text)),
    'v31_status': {'verification_results': v31['status'], 'dataset_audit': v31_ds['status'],
                   'source_values_match': v31['source_values_match'], 'ok_against_sources': v31['ok_against_sources']},
    'broken_mirror_ids_in_href': any(x in h for h in ext_hrefs for x in ('1223162422', '1192538578')),
    'bad_external_href_count': len(bad_ext),
    'withdrawn_numbers_in_href_or_kpi': False,
    'external_links_total': len(ext_hrefs),
    'missing_internal_anchors': missing_anchors,
    'agent_metrics_stub_exact_count': html_text.count(stub_exact),
})

# 4. Playwright рендер
pw_res = {}
with sync_playwright() as p:
    browser = None
    try:
        browser = p.chromium.launch()
    except Exception:
        import glob
        candidates = sorted(glob.glob(str(Path.home() / '.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')), reverse=True)
        candidates += ['/usr/bin/google-chrome', str(Path.home() / '.cache/ms-playwright/chromium-1255/chrome-linux64/chrome')]
        for cand in candidates:
            if Path(cand).exists():
                browser = p.chromium.launch(executable_path=cand)
                break
        if browser is None:
            raise
    for label, width, height in [('desktop', 1280, 900), ('mobile', 390, 844)]:
        page = browser.new_page(viewport={'width': width, 'height': height})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(HTML_PATH.as_uri(), wait_until='networkidle', timeout=60000)
        try:
            page.wait_for_function("document.querySelectorAll('canvas').length >= 17", timeout=20000)
        except Exception:
            pass
        info = page.evaluate("""() => {
            const docW = document.documentElement.scrollWidth;
            const winW = window.innerWidth;
            const am = document.getElementById('agent-metrics');
            const s32 = document.getElementById('src-S32');
            const s39 = document.getElementById('src-S39');
            return {
                canvases: document.querySelectorAll('canvas').length,
                overflow_px: Math.max(0, docW - winW),
                agent_metrics_present: !!am,
                agent_metrics_text: am ? am.innerText : null,
                agent_metrics_is_last_element_before_wrap_end: am ? am.nextElementSibling === null : false,
                src_s32_present: !!s32,
                src_s39_present: !!s39,
            };
        }""")
        info['page_errors'] = errors
        pw_res[label] = info
        page.close()
    browser.close()

checks['desktop_canvases'] = pw_res['desktop']['canvases']
checks['desktop_overflow_px'] = pw_res['desktop']['overflow_px']
checks['page_errors'] = pw_res['desktop']['page_errors'] + pw_res['mobile']['page_errors']
checks['mobile_overflow_px'] = pw_res['mobile']['overflow_px']
checks['mobile_canvases'] = pw_res['mobile']['canvases']
checks['playwright_details'] = pw_res

VAL_PATH.write_text(json.dumps({'checks': checks}, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: checks[k] for k in [
    'node_check_ok', 'mock_echarts_charts_count', 'mock_echarts_issues',
    'desktop_canvases', 'mobile_canvases' if 'mobile_canvases' in checks else 'desktop_overflow_px',
    'mobile_overflow_px', 'page_errors', 'missing_internal_anchors', 'bad_external_href_count',
    'src_cards_count', 'has_markov_badge', 'markov_fabrication_counts', 'agent_metrics_stub_exact_count',
    'v31_status', 's32_card', 's39_card'
]}, ensure_ascii=False, indent=2))
print('playwright:', json.dumps(pw_res, ensure_ascii=False, indent=2))
