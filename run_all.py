"""Run both projects and package their offline reports as a single HTML file."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
docs = []
for folder in ('retention-experiment','bike-demand'):
    project = ROOT / folder
    subprocess.run([sys.executable, str(project/'analyze.py')], check=True)
    docs.append((project/'report.html').read_text(encoding='utf8'))

nav = """<nav aria-label="Select project">
<button data-page="experiment" aria-pressed="true">01 &nbsp; Player retention</button>
<button data-page="demand" aria-pressed="false">02 &nbsp; Bike demand</button>
</nav>"""
head = docs[0].split('<main')[0].split('<span style="font-size:14px">Data analytics portfolio')[0]
head = head.replace('Player retention ·','Analytics portfolio ·') + nav + '</div></header>'
toggle = """<script>
const buttons=document.querySelectorAll('nav button');
function page(){
 const active=location.hash==='#demand'?'demand':'experiment';
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.page===active)));
 document.querySelectorAll('main').forEach(m=>m.hidden=m.id!==active);
 window.dispatchEvent(new Event('tabchange'));window.scrollTo(0,0);
}
buttons.forEach(b=>b.onclick=()=>{location.hash=b.dataset.page;page()});
window.addEventListener('hashchange',page);page();
</script></body></html>"""
reports = ''.join('<main'+doc.split('<main',1)[1].split('</body>')[0] for doc in docs)
(ROOT/'Sanjay_Raja_Analytics_Portfolio.html').write_text(head+reports+toggle,encoding='utf8')
