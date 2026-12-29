"""Provar sidan och skripten mot en låtsasminer på 127.0.0.1. Kontaktar aldrig en riktig miner.
Kräver Python 3, playwright med Chromium, Node, bash och curl. Kör: python3 test/test_bg02.py"""
import concurrent.futures,http.server,json,os,pathlib,re,subprocess,sys,tempfile,threading,time,urllib.request
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parent.parent;fel=0;antal=0
def ok(t,v,x=''):
    global fel,antal
    antal+=1;fel+=not v;print(('OK   ' if v else 'FEL  ')+t,'' if v else x)
BAS=dict(frequency=490,coreVoltage=1200,coreVoltageActual=1190,hashRate=4000,avgHashRate=3900,chipTemp=55.5,vrTemp=60,temp=40,power=90,fanspeed=50,fanrpm=3000,sharesAccepted=10,sharesRejected=1,asicDetected=9,asicCount=9,ASICModel='BM1368',uptimeSeconds=600,version='v1',stratumUser='hemligadress.w1',stratumURL='x',stratumPort=1)
# Fem påhittade minrar i stället för exempellistorna i sidan och samlaren
FEM='[\n'+',\n'.join('  { name: "M%d", ip: "192.168.0.%d" }'%(i,x) for i,x in enumerate((5,4,54,122,252)))+'\n]'
def femma(f):
    s,n=re.subn(r'(const MINERS = )\[.*?\n\]',lambda m:m[1]+FEM,(R/f).read_text(),count=1,flags=re.S);assert n==1;return s
class L:upp=200;ota=200;svar={};logg=[];ny=None;dod=False
class M(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def ut(s,k,b=b'',t='application/json'):
        s.send_response(k);s.send_header('content-type',t);s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s):
        p=s.path.split('?')[0]
        if p=='/':return s.ut(200,femma('ui/neon-ui.html').encode(),'text/html; charset=utf-8')
        if p=='/api/system/info':
            if L.dod:return s.ut(503)
            return s.ut(200,json.dumps({**BAS,**L.svar}).encode())
        if p=='/api/system/up':L.logg.append('upp');return s.ut(L.upp)
        s.ut(404)
    def do_POST(s):
        n=int(s.headers.get('content-length') or 0);p=s.path
        if p=='/api/system/restart':
            L.logg.append('omstart')
            if L.ny=='dod':L.dod=True
            elif L.ny:L.svar={**L.svar,'version':L.ny}
            return s.ut(200)
        L.logg.append(p.split('/')[-1])
        if L.ota=='bryt':s.rfile.read(min(n,65536));s.connection.close();return
        while n>0:n-=len(s.rfile.read(min(n,1<<20)))
        s.ut(L.ota,b'svar fran minern')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),M);srv.handle_error=lambda *a:None
threading.Thread(target=srv.serve_forever,daemon=True).start();IP='127.0.0.1:%d'%srv.server_port
def ny(**k):
    L.upp=L.ota=200;L.svar={};L.logg=[];L.ny=None;L.dod=False
    for a,b in k.items():setattr(L,a,b)
def sh(f,*a,inp='',cwd=None):
    r=subprocess.run(['bash',str(R/f),*map(str,a)],input=inp,capture_output=True,text=True,cwd=cwd,env={**os.environ,'BG02_WAIT':'0.1','no_proxy':'127.0.0.1','NO_PROXY':'127.0.0.1'},timeout=120);return r.returncode,r.stdout+r.stderr
with tempfile.TemporaryDirectory() as T:
    T=pathlib.Path(T);www=T/'www.bin';www.write_bytes(b'\0'*3145728);kort=T/'kort.bin';kort.write_bytes(b'\0'*1000);app=T/'app.bin';app.write_bytes(b'\xe9'+b'\0'*5000)
    # skripten
    ny();k,u=sh('tools/flash-ui.sh',IP,www);ok('flash-ui lyckas',k==0 and L.logg==['upp','OTAWWW'] and 'accepted' in u,(k,u,L.logg))
    ny(upp=403);k,u=sh('tools/flash-ui.sh',IP,www);ok('flash-ui: nekad upplåsning stoppar före uppladdning',k==1 and L.logg==['upp'],(k,u,L.logg))
    ny(ota=500);k,u=sh('tools/flash-ui.sh',IP,www);ok('flash-ui: nekad fil visas som fel',k==1 and 'FAILED' in u and 'accepted' not in u,(k,u))
    ny(ota='bryt');k,u=sh('tools/flash-ui.sh',IP,www);ok('flash-ui: avbrott visas som okänt',k==2 and 'UNKNOWN' in u and 'accepted' not in u,(k,u))
    ny();k,u=sh('tools/flash-ui.sh',IP,kort);ok('flash-ui: fel storlek skickas aldrig',k==1 and L.logg==[],(k,u,L.logg))
    ny(ny='v2');k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware lyckas och visar ny version',k==0 and L.logg==['upp','OTA','omstart'] and 'now: v2' in u,(k,u,L.logg))
    ny();k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware: samma version sägs ut',k==0 and 'same version' in u,(k,u))
    ny(upp=403);k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware: nekad upplåsning stoppar',k==1 and L.logg==['upp'],(k,u,L.logg))
    ny(ota=500);k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware: nekad fil ger ingen omstart',k==1 and 'omstart' not in L.logg and 'FAILED' in u,(k,u,L.logg))
    ny(ota='bryt');k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware: avbrott ger okänt och ingen omstart',k==2 and 'omstart' not in L.logg and 'UNKNOWN' in u,(k,u,L.logg))
    ny(ny='dod');k,u=sh('tools/flash-firmware.sh',IP,app,inp='YES\n');ok('flash-firmware: minern kommer inte tillbaka',k==2 and 'not come back' in u,(k,u))
    ny();k,u=sh('tools/flash-firmware.sh',IP,app,inp='nej\n');ok('flash-firmware: utan YES händer inget',k==1 and L.logg==[],(k,u,L.logg))
    ny();k,u=sh('tools/status.sh',IP,cwd=T);ok('status visar värden och skriver ingen fil',k==0 and '55.5 C' in u and 'hemligadress' not in u and not (T/'status-raw.json').exists(),(k,u))
    ny(svar={'chipTemp':0,'vrTemp':None});k,u=sh('tools/status.sh',IP,cwd=T);ok('status: saknad givare är okänd',k==0 and u.count('unknown')==2,(k,u))
    ny(dod=True);k,u=sh('tools/status.sh',IP,cwd=T);ok('status: inget svar ger fel',k==1,(k,u))
    # bygget, med ett låtsasverktyg i stället för esp-idf
    gen=T/'gen.py';gen.write_text("import sys,os\nn=int(sys.argv[1],16)\nassert os.listdir(sys.argv[2])==['index.html.gz']\nopen(sys.argv[3],'wb').write(b'0'*(n-int(os.environ.get('KORT','0'))))\n")
    (T/'wwwroot').mkdir();(T/'wwwroot/eget').write_text('x')
    k,u=sh('build/build-www.sh',R/'ui/neon-ui.html',T/'ut.bin',gen,cwd=T);ok('bygget rör inte en befintlig mapp wwwroot',k==0 and (T/'wwwroot/eget').exists(),(k,u))
    os.environ['KORT']='1';k,u=sh('build/build-www.sh',R/'ui/neon-ui.html',T/'ut.bin',gen,cwd=T);ok('bygget: fel storlek ger felkod',k!=0,(k,u))
    # samlaren: alla minrar byts mot en låtsasminer på 127.0.0.1, så att inget annat kontaktas
    LAGE={'typ':0,'n':0}
    class S(http.server.BaseHTTPRequestHandler):
        def log_message(s,*a):pass
        def do_GET(s):
            LAGE['n']+=1
            if LAGE['typ']:
                try:
                    s.send_response(200);s.end_headers()
                    if s.headers['x-miner'].endswith('.4'):s.wfile.write(b' '*(600*1024)+b'{}')
                    elif s.headers['x-miner'].endswith('.54'):s.wfile.write(b'[1]')
                    else:
                        for _ in range(40):s.wfile.write(b' ');s.wfile.flush();time.sleep(.3)
                except OSError:pass
                s.close_connection=True;return
            v=json.dumps({**BAS,'hostname':'axe','ssid':'hemmanat','fallbackStratumUser':'reservadress','vrTemp':None}).encode();h=s.headers['x-miner']
            if h.endswith('.122'):return s.send_error(503)
            s.send_response(200);s.send_header('content-length',str(len(v)));s.end_headers();s.wfile.write(v[:20] if h.endswith('.54') else b'null' if h.endswith('.252') else v);s.close_connection=True
    lm=http.server.ThreadingHTTPServer(('127.0.0.1',0),S);threading.Thread(target=lm.serve_forever,daemon=True).start()
    hook=T/'hook.js';hook.write_text("const h=require('http'),g=h.get;h.get=(o,c)=>g({...o,headers:{'x-miner':o.host},host:'127.0.0.1',port:%d},c);const l=h.Server.prototype.listen;h.Server.prototype.listen=function(p,c){return l.call(this,0,'127.0.0.1',()=>console.log('PORT '+this.address().port))}"%lm.server_port)
    saml=T/'aggregator.js';saml.write_text(femma('tools/aggregator.js'))
    n=subprocess.Popen(['node','-r',str(hook),str(saml)],stdout=subprocess.PIPE,text=True)
    try:
        port=n.stdout.readline().split()[1]
        try:u=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://127.0.0.1:{port}/all',timeout=8).read().decode();d=json.loads(u)
        except Exception as e:u=repr(e);d=[]
        ok('samlaren: ingen plånbok, pool eller nätverksnamn',bool(d) and not any(x in u for x in('hemligadress','reservadress','hemmanat','stratum')),u)
        ok('samlaren: allt som sidan visar är med',bool(d) and d[0]['ok'] and d[0]['info']==dict(hostname='axe',hashRate=4000,temp=40,chipTemp=55.5,vrTemp=None,sharesAccepted=10,sharesRejected=1),u)
        ok('samlaren: avbrutet svar, felkod och tomt svar blir offline',[x['ok'] for x in d]==[True,True,False,False,False],u)
        def hamta(_=0):
            try:return json.loads(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f'http://127.0.0.1:{port}/all',timeout=12).read())
            except Exception as e:return repr(e)
        LAGE['n']=0
        with concurrent.futures.ThreadPoolExecutor(6) as ex:LAGE['typ']=1;t0=time.time();v=list(ex.map(hamta,range(6)));t0=time.time()-t0
        ok('samlaren: droppande, för stort eller felformat svar stoppas inom 5 s',t0<5 and all(isinstance(x,list) and not any(y['ok'] for y in x) for x in v),(t0,v[0]))
        ok('samlaren: sex samtidiga frågor ger en hämtning per miner',LAGE['n']==5,LAGE);LAGE['typ']=0
        ok('samlaren: återhämtar sig',hamta()[0]['ok'])
    finally:n.kill();n.wait();n.stdout.close();lm.shutdown();lm.server_close()
    # sidan
    with sync_playwright() as p:
        b=p.chromium.launch();js=[];FARM={};SAM=[]
        # Sidan har hemmanätets adresser inskrivna. Allt utom låtsasminern stoppas här, så att provet aldrig når en riktig miner.
        def vag(r):
            u=r.request.url
            if u.startswith((f'http://{IP}/',*SAM)):return r.continue_()
            k=u.split('/')[2];v=FARM.get(k)
            r.abort() if k not in FARM else r.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps(v))
        def sida(sprak='sv',**k):
            ny(**k);g=b.new_page();g.add_init_script("localStorage.setItem('neonos.lang','%s')"%sprak);g.route('**/*',vag);g.on('pageerror',lambda e:js.append(str(e)));g.on('dialog',lambda d:d.accept());g.goto(f'http://{IP}/');g.wait_for_function("document.getElementById('conn').className.includes('ok')");return g
        g=sida();ok('normala temperaturer är gröna',g.inner_text('#chipT').startswith('55.5') and 'ok' in g.get_attribute('#chipT','class'));g.close()
        for v in (0,None,'',-1,-127,True,999,'fel'):
            g=sida(svar={'chipTemp':v,'vrTemp':v,'temp':v});r=[(g.inner_text('#'+i),g.get_attribute('#'+i,'class')) for i in('chipT','vrT','boardT')];ok(f'temperatur {v!r} visas som okänd, inte grön',all(a=='okänd' and 'ok' not in c.split() for a,c in r),r);g.close()
        g=sida(svar={'chipTemp':95});ok('hög temperatur är fortfarande röd','hot' in g.get_attribute('#chipT','class'));g.close()
        g=sida(svar={'asicCount':10**7,'asicDetected':-5});ok('orimligt antal kretsar begränsas',g.locator('#chips span').count()==64);g.close()
        # översikten över alla minrar
        def oversikt(**m):
            FARM.clear();FARM.update({'192.168.0.5':{**BAS,**m.get('bg',{})},'192.168.0.4':{'hashRate':1000,'temp':61,'vrTemp':50,'sharesAccepted':5,'sharesRejected':0,**m.get('ax',{})}})
            g=sida();g.wait_for_function("document.querySelectorAll('#minersBody tr').length==5");r=[(t.locator('td').nth(3).inner_text(),t.locator('td').nth(3).inner_html(),t.inner_text()) for t in g.locator('#minersBody tr').all()];s=g.text_content('#farmTotal');g.close();FARM.clear();return r,s
        r,s=oversikt();ok('översikt: BG02 visar kretsens temperatur, Bitaxe sin egen',r[0][0].startswith('56 °C') and r[1][0].startswith('61 °C'),r)
        ok('översikt: summa och tysta minrar',s=='5.00 TH/s' and sum('offline' in x[2] for x in r)==3,(s,r))
        r,s=oversikt(bg={'chipTemp':95,'temp':40});ok('översikt: het krets är röd fast kortet är svalt','class="hot"' in r[0][1],r[0])
        r,s=oversikt(bg={'vrTemp':90});ok('översikt: het VR är röd','class="hot"' in r[0][1],r[0])
        for v in (0,None,-1,999,'fel'):
            r,s=oversikt(bg={'chipTemp':v,'vrTemp':v},ax={'temp':v,'vrTemp':v});ok(f'översikt: temperatur {v!r} är okänd, inte grön',all(x[0].count('okänd')==2 and 'class="ok"' not in x[1] for x in r[:2]),r[:2])
        g=sida(svar={'sharesAccepted':0,'sharesRejected':0});ok('pool utan andelar kallas inte frisk','frisk' not in g.inner_text('#poolInfo') and 'okänd' in g.inner_text('#poolInfo'));g.close()
        g=sida(svar={'sharesAccepted':1000,'sharesRejected':1});ok('pool med låg avvisning är frisk','frisk' in g.inner_text('#poolInfo'));g.close()
        for v in (None,'text',5,True,[1]):
            FARM.clear();FARM.update({'192.168.0.5':v,'192.168.0.4':BAS});g=sida();g.wait_for_function("document.querySelectorAll('#minersBody tr').length==5");r=g.inner_text('#minersBody');g.close();FARM.clear();ok(f'översikt: svaret {v!r} blir offline och stoppar inte de andra',r.count('offline')==4 and r.count('online')==1,r)
        class H(http.server.BaseHTTPRequestHandler):
            n=0
            def log_message(s,*a):pass
            def do_GET(s):
                H.n+=1;v=json.dumps(BAS).encode()
                try:
                    s.send_response(200);s.send_header('access-control-allow-origin','*');s.send_header('content-length',str(len(v)));s.end_headers()
                    if H.n==1:s.wfile.write(v[:9]);s.wfile.flush();time.sleep(8)
                    else:s.wfile.write(v)
                except OSError:pass
        hs=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=hs.serve_forever,daemon=True).start();hp='127.0.0.1:%d'%hs.server_port;SAM.append('http://'+hp)
        g=sida();g.evaluate("clearInterval(timer)");g.wait_for_function("!minersBusy");g.evaluate("h=>{MINERS[0].ip=h;pollMiners()}",hp)
        try:g.wait_for_function("!minersBusy",timeout=6000);g.evaluate("pollMiners()");r=g.inner_text('#minersBody')
        except Exception as e:r='låst'
        ok('översikt: halvt svar låser inte, nästa hämtning fungerar',H.n==2 and r.count('online')==1,(H.n,r));g.close();hs.shutdown();hs.server_close()
        # samlaren svarar först efter drygt 3 s när en miner är tyst
        class A(http.server.BaseHTTPRequestHandler):
            def log_message(s,*a):pass
            def do_GET(s):
                time.sleep(3.3);v=json.dumps([{'name':'Via samlaren','ip':'10.0.0.1','ok':True,'info':BAS},{'name':'Tom','ip':'10.0.0.2','ok':True,'info':None},{'name':'Tyst','ip':'10.0.0.3','ok':False}]).encode()
                try:s.send_response(200);s.send_header('access-control-allow-origin','*');s.send_header('content-length',str(len(v)));s.end_headers();s.wfile.write(v)
                except OSError:pass
        sam=http.server.ThreadingHTTPServer(('127.0.0.1',0),A);threading.Thread(target=sam.serve_forever,daemon=True).start();SAM.append('http://127.0.0.1:%d'%sam.server_port)
        g=sida();g.evaluate("u=>{document.getElementById('aggUrl').value=u;store.set('agg',u);clearInterval(timer)}",SAM[-1]);g.wait_for_function("!minersBusy");g.evaluate("pollMiners()");r=g.inner_text('#minersBody')
        ok('samlaren: långsamt svar används, tom rad blir offline','Via samlaren' in r and r.count('offline')==2,r);g.close();sam.shutdown();sam.server_close()
        def ladda(fil,falt='wwwFile',knapp='btnWww2',ut='wwwMsg',**k):
            g=sida(**k);L.logg=[];g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");g.set_input_files('#'+falt,str(fil));g.evaluate(f"document.getElementById('{knapp}').click()");g.wait_for_function(f"(t=>t&&!/…$/.test(t))(document.getElementById('{ut}').textContent)");t=g.text_content('#'+ut);g.close();return t,L.logg
        t,l=ladda(www);ok('sidan: lyckad uppladdning',t.startswith('Klart.') and l==['upp','OTAWWW'],(t,l))
        t,l=ladda(www,upp=403);ok('sidan: nekad upplåsning stoppar',l==['upp'] and 'Inget är skickat' in t,(t,l))
        t,l=ladda(www,ota=500);ok('sidan: nekad fil visas som fel',t.startswith('Fel'),(t,l))
        t,l=ladda(www,ota='bryt');ok('sidan: avbrott visas som okänt, inte uppladdat',t.startswith('Okänt'),(t,l))
        t,l=ladda(kort);ok('sidan: fel storlek skickas aldrig',l==[] and 'Fel storlek' in t,(t,l))
        t,l=ladda(app,'fwFile','btnFw','fwMsg',ota='bryt');ok('sidan: avbruten firmware visas som okänd',t.startswith('Okänt'),(t,l))
        t,l=ladda(app,'fwFile','btnFw','fwMsg');ok('sidan: firmware tas emot',t.startswith('Klart.') and l==['upp','OTA'],(t,l))
        for namn,b1,b2 in(('samma fil','btnWww2','btnWww2'),('olika filer','btnWww2','btnFw')):
            g=sida();L.logg=[];g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)");g.set_input_files('#wwwFile',str(www));g.set_input_files('#fwFile',str(app))
            r=g.evaluate("([a,b])=>{const A=document.getElementById(a),B=document.getElementById(b);A.onclick();B.onclick();return ['btnFw','btnWww2','btnRestart'].map(i=>document.getElementById(i).disabled)}",[b1,b2]);g.wait_for_function("document.getElementById('wwwMsg').textContent.startsWith('Klart.')");g.wait_for_timeout(300)
            e=g.evaluate("['btnFw','btnWww2','btnRestart'].map(i=>document.getElementById(i).disabled)");ok(f'sidan: två samtidiga tryck, {namn}, ger en uppladdning',L.logg==['upp','OTAWWW'] and all(r) and not any(e),(L.logg,r,e));g.close()
        g=sida();L.logg=[];g.evaluate("window.confirm=()=>false");g.set_input_files('#wwwFile',str(www));g.evaluate("document.getElementById('btnWww2').onclick()");g.wait_for_timeout(300);ok('sidan: nej i frågan skickar inget och låser upp knapparna',L.logg==[] and not g.evaluate("uploading||document.getElementById('btnWww2').disabled"),L.logg);g.close()
        # allt som är nytt i main sedan rättningarna: språk, effektlägen, varningar
        for sp,ok_,okand in(('en','unknown','Unknown result'),('sv','okänd','Okänt resultat'),('zh','未知','结果未知')):
            g=sida(sprak=sp,svar={'chipTemp':0});r=g.inner_text('#chipT');g.close();t,l=ladda(www,sprak=sp,ota='bryt');ok(f'språk {sp}: saknad givare och avbruten uppladdning',r==ok_ and t.startswith(okand),(r,t))
        g=sida();n=g.evaluate("Object.values(L).map(o=>Object.keys(o).sort().join())");ok('språken har samma texter',len(n)==3 and len(set(n))==1);g.close()
        g=sida(svar={'chipTemp':None,'vrTemp':0,'sharesAccepted':1000});a=g.get_attribute('#alertBar','class');g.close();g=sida(svar={'chipTemp':91,'sharesAccepted':1000});c=g.get_attribute('#alertBar','class');g.close();ok('varning: het krets larmar, saknad givare ger inget påhittat värde',a=='alertbar' and 'crit' in c,(a,c))
        g=sida();L.logg=[];r=g.evaluate("async()=>{uploading=true;const a=await doRestart();await applyPreset(600,1250);uploading=false;return [a,document.getElementById('tuneHint').textContent]}");ok('ingen omstart och inget effektläge under en uppladdning',L.logg==[] and all(x.startswith('En uppladdning') for x in r),(L.logg,r))
        r=g.evaluate("doRestart()");ok('omstart: går fram när inget laddas upp',L.logg==['omstart'] and r.startswith('Startar om'),(L.logg,r));g.route('**/api/system/restart',lambda q:q.fulfill(status=500));r=g.evaluate("doRestart()");ok('omstart: nekad omstart sägs ut',r.startswith('Minern nekade'),r);g.close()
        ok('inga JS-fel',not js,js);b.close()
srv.shutdown();print(f'{antal-fel} av {antal} godkända');sys.exit(bool(fel))
