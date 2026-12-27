# Проверка отчёта в реальном Chrome (Playwright): JS-ошибки, графики, контейнеры, якоря, обязательные оговорки, скриншоты
import json
from playwright.sync_api import sync_playwright

url = 'file:///home/dp/MyProjects/fin-advisor/reports/2026-12-27-sber-it-employment.html'
res = {'url': url, 'errors': [], 'console_errors': []}
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True, args=['--disable-blink-features=AutomationControlled'])
    page = browser.new_page(viewport={'width': 1280, 'height': 960})
    page.on('pageerror', lambda e: res['errors'].append(str(e)))
    page.on('console', lambda m: res['console_errors'].append(m.text) if m.type == 'error' else None)
    page.route('https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js', lambda route: route.fulfill(path='/tmp/echarts.min.js', content_type='application/javascript'))
    page.goto(url, wait_until='load')
    page.wait_for_timeout(1200)
    res['charts'] = page.evaluate('''() => (window.__charts||[]).map(x => {
        const el = document.getElementById(x.id);
        const canv = el.querySelectorAll('canvas');
        const opt = x.ch.getOption();
        return {id: x.id, w: el.clientWidth, h: el.clientHeight, canvas: canv.length, series: (opt.series||[]).filter(s=>s.name==null || s.name.indexOf('_band')!==0).length};
    })''')
    res['agent_metrics_text'] = page.inner_text('#agent-metrics').strip()
    res['has_footer_disclaimer'] = 'Не является инвестиционной рекомендацией. Бумага: SBER (ПАО Сбербанк).' in page.inner_text('body')
    body_text = page.inner_text('body')
    req_subs = ['37 964', '296 585', '308 092', '286 771', '3,64', '52%', '55%', '1,75 трлн', 'до 1 января закончим сокращение 20%', 'Программистов будет больше', 'за исключением банков', 'Enabling Teams', 'Qrator', 'пересказ', 'Органическое снижение' if 'Органическое снижение' in body_text else 'органическ']
    res['required_text_presence'] = {s: (s in body_text) for s in req_subs}
    res['broken_hash_links'] = page.evaluate('''() => Array.from(document.querySelectorAll('a[href^="#"]')).filter(a => !document.getElementById(a.getAttribute('href').slice(1))).map(a => a.getAttribute('href'))''')
    res['external_links_count'] = page.evaluate('''() => document.querySelectorAll('a[href^="http"]').length''')

    page.screenshot(path='/tmp/sber_rep_top.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 900}, full_page=True)
    def ydoc(sel, dy=0):
        return max(0, page.locator(sel).evaluate('(e)=>e.getBoundingClientRect().top+window.scrollY') + dy)
    for sel, out, h in [('#c_circles_it', '/tmp/sber_rep_s3.png', 1100), ('#c_ifrs_fte', '/tmp/sber_rep_s4.png', 1250), ('#s7 h3:nth-of-type(1)', '/tmp/sber_rep_s7.png', 1250), ('#c_fc_it_pao', '/tmp/sber_rep_s9_pao.png', 620), ('#c_fc_ai_a', '/tmp/sber_rep_fc_ai_a.png', 620), ('#s6', '/tmp/sber_rep_s6_top.png', 1200)]:
        page.screenshot(path=out, clip={'x': 0, 'y': ydoc(sel, -80), 'width': 1280, 'height': h}, full_page=True)
    browser.close()

res['ok'] = (len(res['errors']) == 0 and len(res['charts']) == 13 and all(c['canvas'] >= 1 and c['w'] > 0 and c['h'] > 0 for c in res['charts']) and all(res['required_text_presence'].values()) and len(res['broken_hash_links']) == 0 and res['has_footer_disclaimer'])
json.dump(res, open('data/research-sber/html-verification.json', 'w'), ensure_ascii=False, indent=2)
print('OK:', res['ok'])
print('page errors:', res['errors'])
print('console errors:', res['console_errors'])
print('charts:', [(c['id'], c['w'], c['h'], c['canvas'], c['series']) for c in res['charts']])
print('agent_metrics_text:', repr(res['agent_metrics_text']))
print('required missing:', [k for k,v in res['required_text_presence'].items() if not v])
print('broken hash:', res['broken_hash_links'])
print('external links:', res['external_links_count'])
