# Јавне продаје за апликацију „Намирење“: еАукција (јавни извршитељи) и АЛСУ (стечај).
# Покретање: python3 osvezi.py ФАСЦИКЛА. Претходни подаци из исте фасцикле служе да се детаљи
# траже само за нове огласе. Извор који не одговори не мења своју датотеку.
import json,re,html,time,sys,os,subprocess,datetime,zoneinfo
import concurrent.futures as cf
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True);T0=time.time()
E='https://eaukcija.sud.rs/WebApi.Proxy/api/EAukcija/';S='https://alsu.gov.rs/ci/stecajni-postupak/oglasi-prodaje/'
now=datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Belgrade')).isoformat()[:16]
def get(url,body=None):
    c=['curl','-sSL','-m','40','--compressed',url]+(['-H','Content-Type: application/json','-d',json.dumps(body)] if body is not None else [])
    for k in range(3):
        r=subprocess.run(c,capture_output=True)
        if r.returncode==0 and len(r.stdout)>50: return r.stdout.decode('utf8','replace')
        time.sleep(5+10*k)
    raise RuntimeError(url+' '+r.stderr.decode()[:120])
def lst(ep,cat=0,pg=1,n=350):
    return json.loads(get(E+ep,dict(ItemCount=n,PageCount=pg,SearchTerm='',CategoryId=cat,TagId=0,CategoryIds=[],TagIds=[],PlaceId=0,MunicipalityId=0,ExecutorId=0)))['Data']
def det(z):
    m=z['PropertyType'][0]=='M'
    for k in range(3):
        try:
            d=json.loads(get(E+('GetMovablePropertyDetails' if m else 'GetImmovablePropertyDetails'),{'AuctionId':z['Id']}))['Data']
            if d['Id']==z['Id']: return d
        except Exception: time.sleep(2)
cl=lambda s:re.sub(r'^[\s–-]+(?=\S)','',re.sub(r'\s+',' ',s or '')).strip()
# Имена физичких лица уз реч дужник, власник и сл. и ЈМБГ не објављују се
R1=re.compile(r'((?:[Дд]ужни|ДУЖНИ|[Вв]ласни|ВЛАСНИ|[Сс]увласни|[Dd]užni|[Vv]lasni|[Ss]uvlasni)\w*[\s:,–-]+)((?:[А-ЯЂЈЉЊЋЏA-ZČĆŽŠĐ][\w-]+)(?:\s+[А-ЯЂЈЉЊЋЏA-ZČĆŽŠĐ][\w-]+){1,3})')
def bez(s): return re.sub(r'(?<!\w)(?:0[1-9]|[12]\d|3[01])(?:0[1-9]|1[0-2])[09]\d{8}(?!\w)','[изостављено]',R1.sub(r'\1[име изостављено]',s))
def staro(name):
    try: return {r['i']:r for r in json.load(open(os.path.join(OUT,name),encoding='utf8'))[1:]}
    except Exception: return {}
def put(name,rows):
    rows=[{k:v for k,v in r.items() if v not in('',None)} for r in rows];rows.sort(key=lambda r:(r['d'],r['b']))
    open(os.path.join(OUT,name),'w',encoding='utf8').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in [{'t':now}]+rows)+'\n]\n')
def eaukcija():
    f=lst('GetAuctionsInPrediction');n=f['TotalCount'];A={z['Id']:z for z in f['Auctions']}
    for p in range(2,(n+349)//350+1): A.update((z['Id'],z) for z in lst('GetAuctionsInPrediction',pg=p)['Auctions'])
    if not n or len(A)<n*.99: raise RuntimeError(f'nepotpun spisak {len(A)} od {n}')
    A.update((z['Id'],z) for z in lst('GetAuctionsInProgress')['Auctions'])
    K={}
    for c in(4,26,91,92,93,94,95,96,97,98,47,48,49,121,124,135):
        for z in lst('GetAuctionsInPrediction',cat=c,n=1000)['Auctions']: K[z['Id']]=c
    P={i:r for i,r in staro('licitacije.json').items() if i in A and r.get('x') and r.get('m')};N=[z for i,z in A.items() if i not in P]
    with cf.ThreadPoolExecutor(3) as x: D=dict(zip([z['Id'] for z in N],x.map(det,N)))
    bad=sum(d is None for d in D.values())
    if bad>len(A)*.03: raise RuntimeError(f'bez detalja {bad} od {len(A)}')
    o=[]
    for i,z in A.items():
        r=P.get(i);d=dict(Place=dict(Name=r.get('m'),Municipality=r.get('g')),EstimatedPrice=r.get('e'),ExecutorName=r.get('x')) if r else D[i] or {};p=d.get('Place') or {};m=z['PropertyType'][0]=='M'
        o.append(dict(i=i,v='p' if m else 'n',b=z['AuctionNumber'],o=bez(cl(z['ShortDescription'])),k=K.get(i,0 if m else 1),m=cl(p.get('Name')),g=re.sub('-град$','',cl(p.get('Municipality'))),c=z['StartingPrice'],e=d.get('EstimatedPrice') or None,d=z['StartDate'][:16],z=z['EndDate'][:16],p=int(z['IsFirstSale']),x=cl(d.get('ExecutorName'))))
    put('licitacije.json',o);return f'licitacije.json: {len(o)} aukcija, novih {len(N)}, bez detalja {bad}'
def alsu():
    o={};n=0
    for tip in(1,2,0):
        pg=1
        while True:
            t=get(f'{S}?statusOglasa=1&tip={tip}&paged={pg}');c=re.search(r'Број резултата претраге: ([\d.]+)',t)
            if not c: raise RuntimeError('ALSU: neočekivana strana')
            if pg==1: n+=int(c[1].replace('.',''))
            for a in re.findall(r'<article class="oglas-card.*?</article>',t,re.S):
                g=lambda k:(lambda m:html.unescape(m[1]).strip() if m else '')(re.search(k+r':</span>(?:&nbsp;|\s)*([^<]*)',a))
                i=re.search(r'page/(\d+)',a)[1];q=re.search(r'sale-date">([^<]*)',a)[1].strip();c=g('Почетна цена')
                o[i]=dict(i=int(i),v='s',b='С'+i,o=cl(html.unescape(re.search(r'<h4>(.*?)</h4>',a)[1])),k=['s1','s0','s2'][tip],m=cl(g('Место')),c=float(c.replace('.','').replace(',','.')) if c else None,d='-'.join(reversed(q.split('.')))+'T00:00',mb=g('Матични број'))
            mx=re.search(r'name="paged"[^>]*max="(\d+)"',t);time.sleep(3)
            if pg>=(int(mx[1]) if mx else 1): break
            pg+=1
    if len(o)!=n: raise RuntimeError(f'ALSU: {len(o)} od {n}')
    put('stecaj.json',list(o.values()));return f'stecaj.json: {len(o)} oglasa'
LOSE=[]
with cf.ThreadPoolExecutor(2) as x:
    for f in[x.submit(eaukcija),x.submit(alsu)]:
        try: print('OK',f.result())
        except Exception as e: print('GRESKA',e);LOSE.append(e)
print('trajanje',round(time.time()-T0),'s, stanje',now)
sys.exit(len(LOSE)==2)
