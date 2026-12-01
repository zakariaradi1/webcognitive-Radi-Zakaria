"""Contrôle réel du dashboard local (dépendances requirements-dev.txt et Chromium)."""
from pathlib import Path
import json
from datetime import datetime, timezone
import subprocess
import sys
import time
import httpx
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8137'


def main():
    log = (ROOT/'docs/analytics_server.log').open('w')
    server = subprocess.Popen([sys.executable, 'launch.py', '--port', '8137'], cwd=ROOT, stdout=log, stderr=log)
    errors, external = [], []
    checks = {}
    try:
        with httpx.Client(trust_env=False) as client:
            for _ in range(180):
                try:
                    if client.get(BASE+'/api/health', timeout=2).status_code == 200:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(.2)
            else:
                raise RuntimeError('Serveur indisponible ; consulter analytics_server.log')
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            context = browser.new_context(viewport={'width': 1440, 'height': 1050})
            def local_only(route):
                if route.request.url.startswith(BASE+'/'):
                    route.continue_()
                else:
                    external.append(route.request.url); route.abort()
            context.route('**/*', local_only)
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('console', lambda message: errors.append(message.text) if message.type == 'error' else None)
            page.goto(BASE+'/#dashboard')
            expect(page.locator('#analytics-status')).to_contain_text('31 documents', timeout=30000)
            assert page.locator('.plot-chart.js-plotly-plot').count() == 5
            checks['five_interactive_charts'] = True
            checks['full_summary'] = page.locator('#analytics-status').inner_text()
            screenshot = ROOT.parent/'analytics-desktop.png'
            page.screenshot(path=str(screenshot), full_page=True)
            page.select_option('#analytics-format', 'pdf')
            expect(page.locator('#analytics-status')).to_contain_text('12 documents')
            checks['format_filter'] = True
            page.select_option('#analytics-source', 'notes_ai_act_emotions.txt')
            expect(page.locator('#analytics-status')).to_contain_text('0 documents')
            assert page.locator('#formats-chart').inner_text() == 'Aucun document pour ces filtres.'
            checks['empty_combined_filter'] = True
            page.locator('#analytics-reset').click()
            expect(page.locator('#analytics-status')).to_contain_text('31 documents')
            page.select_option('#analytics-source', 'notes_ai_act_emotions.txt')
            expect(page.locator('#analytics-status')).to_contain_text('1 documents')
            page.select_option('#analytics-normalized', 'true')
            expect(page.locator('#keywords-chart')).to_contain_text('Occurrences / 1 000 mots')
            with page.expect_download() as download:
                page.locator('#analytics-export').click()
            exported = json.loads(Path(download.value.path()).read_text())
            assert exported['normalized'] and exported['summary']['documents'] == 1
            assert exported['by_document'][0]['filename'] == 'notes_ai_act_emotions.txt'
            checks['normalized_export_matches_filter'] = True
            page.locator('#analytics-reset').click()
            expect(page.locator('#analytics-status')).to_contain_text('31 documents')
            # Émission de l'événement Plotly avec les données réelles de la première barre.
            page.evaluate("() => {const d=document.getElementById('documents-chart');d.emit('plotly_click',{points:[{customdata:d.data[0].customdata[0]}]});}")
            expect(page.locator('#analytics-status')).to_contain_text('1 documents')
            checks['chart_click_filters_document'] = True
            mobile = context.new_page()
            mobile.set_viewport_size({'width': 390, 'height': 844})
            mobile.on('pageerror', lambda error: errors.append(str(error)))
            mobile.goto(BASE+'/#dashboard')
            expect(mobile.locator('#analytics-status')).to_contain_text('31 documents', timeout=30000)
            assert mobile.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            assert mobile.locator('.plot-chart.js-plotly-plot').count() == 5
            mobile.screenshot(path=str(ROOT.parent/'analytics-mobile.png'), full_page=True)
            checks['mobile_no_horizontal_overflow'] = True
            page.locator('[data-view=chat]').click()
            expect(page.locator('#view-chat')).to_be_visible()
            page.locator('[data-view=corpus]').click()
            expect(page.locator('#corpus-body tr')).to_have_count(31)
            checks['existing_navigation_and_documents'] = True
            browser.close()
        assert not errors, errors
        assert not external, external
        checks['no_browser_errors'] = True
        checks['no_external_requests'] = True
        result = {'status': 'passed', 'checks': checks, 'browser_errors': errors, 'external_requests': external,
                  'llm_tested': False, 'environment': 'Linux CPU / Chromium', 'executed_at': datetime.now(timezone.utc).isoformat()}
        (ROOT/'docs/analytics_ui_validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        log.close()

if __name__ == '__main__':
    main()
