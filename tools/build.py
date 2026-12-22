import re,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if os.path.exists('work.html'): raise SystemExit('already built')
h=open('index.html').read()
BASE='https://haseebmeerza.github.io/portfolio/'
M={'overview':'index.html','showcase':'work.html','apps':'apps.html','experience':'experience.html','contact':'contact.html'}
os.makedirs('assets',exist_ok=True)
css=re.findall(r'<style>(.*?)</style>',h,re.S)
extra='''a.nav-btn{display:block}
.sl{display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.sl button{background:#2563eb;color:#fff;border-radius:12px;padding:10px 18px;font-size:13px;font-weight:700}
#view-showcase article[hidden]{display:none}
.apps{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.tabbar,.tabs{grid-template-columns:repeat(5,1fr)!important}
'''
open('assets/site.css','w').write('\n'.join(css)+extra)
i=h.index('<style>'); j=h.rindex('</style>')+8
h=h[:i]+'<link rel="stylesheet" href="assets/site.css">'+h[j:]
# links instead of buttons in menus
def link(m):
    a,pid,b,inner=m[1],m[2],m[3],m[4]
    if not re.search('nav-btn|tab-btn',a+b): return m[0]
    out=f'<a href="{M[pid]}"{a}data-nav="{pid}"{b}>{inner}</a>'.replace(' aria-current="page"','')
    if pid=='showcase': out+='\n'+out.replace('work.html','apps.html').replace('data-nav="showcase"','data-nav="apps"').replace(inner,'Download apps' if 'nav-btn' in a+b else re.sub(r'<svg.*?</svg>','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v12m-5-5 5 5 5-5M4 21h16"/></svg>',inner,flags=re.S).replace('>Work','>Apps'))
    return out
h=re.sub(r'<button([^>]*?)data-page="(\w+)"([^>]*)>(.*?)</button>',link,h,flags=re.S)
# pages now navigate
h=re.sub(r'function switchPage\(id, anchor\) \{.*?\n      \}\n','function switchPage(id, anchor) { location.href = '+str(M)+'[id] + (anchor ? "#" + anchor : ""); }\n',h,flags=re.S)
h=re.sub(r"\n      var start = location\.hash.*?switchPage\(start\);",'',h,flags=re.S)
starts={k:h.index(f'<div id="view-{k}"') for k in ['overview','showcase','experience','contact']}
foot=h.index('<footer'); order=sorted(starts,key=starts.get)
views={k:h[starts[k]:(starts[order[n+1]] if n<3 else foot)] for n,k in enumerate(order)}
pre,post=h[:starts[order[0]]],h[foot:]
def card(t,d,btns):
    return f'<div class="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-3"><h2 class="text-sm font-bold text-white">{t}</h2><p class="text-xs text-slate-400 leading-relaxed">{d}</p><div class="flex flex-wrap gap-2">'+''.join(f'<a href="{u}" target="_blank" rel="noopener" class="bg-blue-600 text-white font-semibold text-xs px-4 py-2.5 rounded-xl">{l}</a>' for l,u in btns)+'</div></div>'
apps=[('My Study 9&amp;10 (Android APK)','Study app for Grade 9 and 10. Android phones; allow installs from your browser when asked.',[('Download APK','https://github.com/mystudymf/mystudyapp/releases/latest/download/My-Study-App.apk')])]
for f,t,d in [('print-shop-pos','Shop POS','Sales, stock, expenses and customer balances. Demo password: demo.'),('mess-control','Mess and tiffin manager','Subscriptions for mess and tiffin services.'),('investment-tracker','Investment tracker','Daily gain or loss with dummy data.'),('daily-planner','Team daily planner','Tasks and attendance.'),('health-records','Family health records','Keep family records in one place.')]:
    apps.append((t+' (web demo)',d+' Runs in your browser, nothing to download.',[('Open demo',f'demos/{f}.html')]))
views['apps']='<div id="view-apps" class="page-view space-y-6"><div class="space-y-1"><h1 class="text-2xl font-black text-white">Download apps and try live demos</h1><p class="text-xs text-slate-400">Only install APK files downloaded from the links on this page.</p></div><div class="apps">'+''.join(card(*a) for a in apps)+'</div></div>\n'
slider='''<script>(function(){var box=document.getElementById('view-showcase'),a=[].slice.call(box.querySelectorAll('article')),n=0;
var bar=document.createElement('div');bar.className='sl';bar.innerHTML='<button type="button">← Previous</button><span aria-live="polite" class="text-xs text-slate-400"></span><button type="button">Next →</button>';
a[0].before(bar);var b=bar.querySelectorAll('button'),t=bar.querySelector('span');
function show(i,quiet){n=(i+a.length)%a.length;a.forEach(function(e,k){e.hidden=k!==n});t.textContent='Project '+(n+1)+' of '+a.length;if(!quiet)history.replaceState(null,'','#'+a[n].id)}
b[0].onclick=function(){show(n-1)};b[1].onclick=function(){show(n+1)};
addEventListener('keydown',function(e){if(e.key==='ArrowLeft')show(n-1);if(e.key==='ArrowRight')show(n+1)});
function fromHash(){var i=a.findIndex(function(e){return '#'+e.id===location.hash});show(i<0?0:i,true)}
addEventListener('hashchange',fromHash);fromHash()})();</script>
'''
meta={'overview':None,'showcase':('Business App Portfolio: POS, Trackers, Android Apps | Haseeb Mirza','Browse apps built by Haseeb Mirza: shop POS, mess manager, planner, trackers and Android study app, with live demos.'),
'apps':('Download Apps and Free Live Demos | Haseeb Mirza','Download the Android study app and try shop POS, planner and tracker demos in your browser.'),
'experience':('Accounts Receivable and Credit Control CV (UAE) | Haseeb Mirza','17+ years in accounts receivable, credit control and Power BI reporting in the UAE. Download the CV.'),
'contact':('Hire a Business App Developer and AR Specialist | Haseeb Mirza','Contact Haseeb Mirza on WhatsApp, email or Fiverr for shop apps, dashboards and receivables work.')}
for k,f in M.items():
    v=re.sub(r'class="page-view(?: active)?',' class="page-view active',views[k],1).replace('<div id="view-'+k+'"  class','<div id="view-'+k+'" class')
    p=pre
    if meta[k]:
        t,d=meta[k]
        p=re.sub(r'<title>.*?</title>',f'<title>{t}</title>',p,flags=re.S)
        p=re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',lambda m:m[1]+d,p)
        p=re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*',lambda m:m[1]+t,p)
        p=re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")[^"]*',lambda m:m[1]+BASE+f,p)
        p=re.sub(r'<script type="application/ld\+json">.*?</script>','',p,flags=re.S)
    p=p.replace(f'data-nav="{k}"',f'data-nav="{k}" aria-current="page"')
    if k=='overview':
        p=p.replace('<head>','<head><script>var o={showcase:"work",experience:"experience",contact:"contact"}[location.hash.slice(1)];if(o)location.replace(o+".html")</script>',1)
    q=post.replace('</body>',slider+'</body>') if k=='showcase' else post
    open(f,'w').write(p+v+q)
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE}{"" if f=="index.html" else f}</loc></url>\n' for f in M.values())+'</urlset>\n')

for f in ['index.html','work.html']:
    s=open(f).read().replace('MCQ-Test/releases/latest/download/MCQ-Quiz.apk','mystudyapp/releases/latest/download/My-Study-App.apk');open(f,'w').write(s)
