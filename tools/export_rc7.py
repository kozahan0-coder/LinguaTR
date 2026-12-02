"""Development-only export. Requires Playwright and Chromium; not used by native app."""
import argparse, json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('out');p.add_argument('--chromium',default='/usr/bin/chromium');a=p.parse_args()
html=Path(a.html).read_text().replace('// Initial render','window.export9=()=>({lesson:COURSE7,vocab:VOCAB_BANK,question:WB510,model:COLL58,immersion:IMMERSION74,speaking:SP75_ALL,exam:ASSESS79,placement:PLACEMENT_QUESTIONS,pedagogy:WB96_ALL,context:CONTENT73,audio:IMAUDIO74,cefr:CEFR71}); // Initial render')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=a.chromium,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page();page.goto('about:blank');page.evaluate('''()=>{window.store={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>delete store[k]}});}''');page.set_content(html,wait_until='load',timeout=120000);data=page.evaluate('()=>window.export9()');Path(a.out).write_text(json.dumps(data,ensure_ascii=False));b.close()
