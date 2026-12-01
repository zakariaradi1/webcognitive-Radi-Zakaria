"""Contrôle navigateur optionnel : python scripts/browser_smoke.py."""
import argparse,json,os,subprocess,sys,time
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--with-search',action='store_true');p.add_argument('--with-chat',action='store_true');p.add_argument('--output-dir',type=Path,default=ROOT.parent.parent/'tmp/ui');args=p.parse_args()
args.output_dir.mkdir(parents=True,exist_ok=True)
from playwright.sync_api import sync_playwright,expect
log=(args.output_dir/'server.log').open('w')
server=subprocess.Popen([sys.executable,'launch.py','--port','8123'],cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=log)
try:
    with httpx.Client(trust_env=False) as client:
        for _ in range(100):
            try:
                if client.get('http://127.0.0.1:8123/api/health',timeout=1).status_code==200:break
            except httpx.HTTPError:pass
            time.sleep(.2)
        else:raise RuntimeError('Le serveur de test ne démarre pas')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.goto('http://127.0.0.1:8123');expect(page.locator('#intro-doc-count')).to_have_text('31',timeout=60000)
        assert page.locator('#intro-doc-count').inner_text()=='31'
        page.screenshot(path=str(args.output_dir/'assistant-desktop.png'),full_page=True)
        page.locator('[data-view=dashboard]').click();assert page.locator('#metric-chunks').inner_text().replace('\u202f','').replace(' ','')=='7524'
        assert page.locator('#formats-chart svg rect').count()==8
        page.screenshot(path=str(args.output_dir/'dashboard-desktop.png'),full_page=True)
        page.locator('[data-view=corpus]').click();page.locator('#corpus-filter').fill('arxiv');assert page.locator('#corpus-body tr').count()==7
        with page.expect_download() as download:page.locator('#corpus-body a').first.click()
        assert download.value.suggested_filename.endswith('.pdf')
        page.locator('[data-view=search]').click();assert page.locator('#search-source option').count()==32
        if args.with_search:
            page.locator('#search-question').fill('Que dit l’AI Act sur la reconnaissance des émotions au travail ?')
            page.locator('#search-send').click();page.wait_for_selector('.result-card',timeout=240000)
            assert page.locator('.result-card').count()==5
            page.screenshot(path=str(args.output_dir/'search-desktop.png'),full_page=True)
        if args.with_chat:
            page.locator('[data-view=chat]').click();page.locator('#chat-question').fill('Que dit l’AI Act sur la reconnaissance des émotions au travail ?')
            page.locator('#chat-send').click();page.wait_for_selector('.message.assistant .source-detail',timeout=240000)
            assert page.locator('.message.assistant .message-text').last.inner_text()
            page.locator('.message.assistant .source-detail').first.locator('summary').click()
            assert page.locator('.message.assistant blockquote').first.is_visible()
            page.screenshot(path=str(args.output_dir/'chat-real-desktop.png'),full_page=True)
        page.set_viewport_size({'width':390,'height':844});page.locator('[data-view=chat]').click()
        assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        page.screenshot(path=str(args.output_dir/'assistant-mobile.png'),full_page=True)
        page.locator('[data-view=dashboard]').click();assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        page.screenshot(path=str(args.output_dir/'dashboard-mobile.png'),full_page=True)
        assert errors==[],errors
        browser.close()
    report={'status':'passed','browser':'Chromium','desktop':'1440×1000','mobile':'390×844','documents':31,'checks':['Navigation','Statistiques réelles','Graphiques','Filtrage des documents','Téléchargement','Absence de débordement mobile','Absence d’erreur JavaScript']+(['Recherche réelle'] if args.with_search else [])+(['Chat réel avec citations'] if args.with_chat else [])}
    (args.output_dir/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
finally:
    server.terminate()
    try:server.wait(timeout=10)
    except subprocess.TimeoutExpired:server.kill()
    log.close()
