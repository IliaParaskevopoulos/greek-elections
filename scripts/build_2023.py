import json, csv, os, collections, subprocess, math
import geopandas as gpd
from shapely.geometry import Point
B='/home/claude/build/'; SRC='/home/claude/src/GrigorisLionis__Elektion-Data-Scraper/'
OUT='/home/claude/es/site/data/'
names=json.load(open(B+'names.json')); R=json.load(open(B+'results.json'))
dist_names={int(k):v for k,v in names['dist_names'].items()}
mun_dist={int(k):v for k,v in names['mun_dist'].items()}
mun_names={int(k):v for k,v in names['mun_names'].items()}
EN_OF={v:k for k,v in json.load(open('en_names.json'))['EN'].items()}
PRETTY={'Athens B1':'Athens B1 (North)','Athens B2':'Athens B2 (West)','Athens B3':'Athens B3 (South)','Attica A':'East Attica','Attica B':'West Attica'}
REG=[('Eastern Macedonia and Thrace','Δράμας Έβρου Καβάλας Ξάνθης Ροδόπης'),
('Central Macedonia',"Α'_Θεσσαλονίκης Β'_Θεσσαλονίκης Ημαθίας Κιλκίς Πέλλας Πιερίας Σερρών Χαλκιδικής"),
('Western Macedonia','Γρεβενών Καστοριάς Κοζάνης Φλώρινας'),('Epirus','Αρτας Θεσπρωτίας Ιωαννίνων Πρέβεζας'),
('Thessaly','Καρδίτσας Λάρισας Μαγνησίας Τρικάλων'),('Ionian Islands','Ζακύνθου Κέρκυρας Κεφαλληνίας Λευκάδας'),
('Western Greece','Αιτωλοακαρνανίας Αχαΐας Ηλείας'),('Central Greece','Βοιωτίας Ευβοιας Ευρυτανίας Φθιώτιδας Φωκίδας'),
('Attica',"Α'_Αθηνών Β1'_Βόρειου_Τομέα_Αθηνών Β2'_Δυτικού_Τομέα_Αθηνών Β3'_Νότιου_Τομέα_Αθηνών Α'_Πειραιώς Β'_Πειραιώς Α'_Ανατολικής_Αττικής Β'_Δυτικής_Αττικής"),
('Peloponnese','Αργολίδος Αρκαδίας Κορινθίας Λακωνίας Μεσσηνίας'),('North Aegean','Λέσβου Σάμου Χίου'),
('South Aegean','Δωδεκανήσου Κυκλάδων'),('Crete','Ηρακλείου Λασιθίου Ρεθύμνης Χανίων')]
gk2id={v:k for k,v in dist_names.items()}
DCODE={};RCODE={};DREG={};order=[]
for ri,(rn,ds) in enumerate(REG,1):
    rc=f'{ri:02d}'; RCODE[rc]=rn
    for d in ds.split():
        g=d.replace('_',' '); order.append(gk2id[g]); DREG[gk2id[g]]=rc
assert len(order)==59
for i,d in enumerate(order,1): DCODE[d]=f'{i:02d}'
DEN={d:PRETTY.get(EN_OF[dist_names[d]],EN_OF[dist_names[d]]) for d in order}
# municipality codes
MCODE={}
for d in order:
    ms=sorted([m for m,dd in mun_dist.items() if dd==d],key=lambda m:mun_names[m])
    for j,m in enumerate(ms,1): MCODE[m]=DCODE[d]+f'{j:03d}'
# ---------- geometry
g=gpd.read_file(B+'mun_s.geojson'); g['code']=g['code'].astype(int)
g['id']=g.code.map(MCODE); g['name']=g.code.map(mun_names)
g['prov']=g.code.map(lambda c:DCODE[mun_dist[c]]); g['reg']=g.code.map(lambda c:DREG[mun_dist[c]])
ath=gpd.read_file(B+'athos_s.geojson'); ath['id']='99'; ath['name']='Mount Athos (no vote)'
os.makedirs('tmp',exist_ok=True)
g[['id','name','geometry']].to_file('tmp/municipalities.geojson',driver='GeoJSON')
p=g.dissolve('prov').reset_index(); p['id']=p['prov']; p['name']=p['prov'].map({v:DEN[k] for k,v in DCODE.items()})
p=gpd.GeoDataFrame(list(p[['id','name','geometry']].itertuples(index=False))+list(ath[['id','name','geometry']].itertuples(index=False)),columns=['id','name','geometry'],crs=4326)
p.to_file('tmp/provinces.geojson',driver='GeoJSON')
r=g.dissolve('reg').reset_index(); r['id']=r['reg']; r['name']=r['reg'].map(RCODE)
r=gpd.GeoDataFrame(list(r[['id','name','geometry']].itertuples(index=False))+list(ath[['id','name','geometry']].itertuples(index=False)),columns=['id','name','geometry'],crs=4326)
r.to_file('tmp/autonomous_regions.geojson',driver='GeoJSON')
bd=gpd.GeoDataFrame(geometry=[p.union_all()],crs=4326); bd.to_file('tmp/border.geojson',driver='GeoJSON')
os.makedirs(OUT+'geometry',exist_ok=True)
subprocess.run(['mapshaper','-i','tmp/municipalities.geojson','tmp/provinces.geojson','tmp/autonomous_regions.geojson','tmp/border.geojson','combine-files','snap','-o','format=topojson','id-field=id','quantization=1e5','tmp/greece.topojson'],check=True,capture_output=True)
t=json.load(open('tmp/greece.topojson'))
for k,v in t['objects'].items():
    for gg in v['geometries']:
        if k=='border': gg.pop('id',None); gg['properties']={}; continue
        gg['id']=str(gg['properties']['id']).zfill(5 if k=='municipalities' else 2); gg['properties']={'name':gg['properties']['name']}
json.dump(t,open(OUT+'geometry/greece.topojson','w'),ensure_ascii=False,separators=(',',':'))
json.dump({},open(OUT+'geometry/cities.json','w'))
# dots: evenly spread points inside each municipality (no population grid available)
pts={}
gm=g.to_crs(2100)
for _,row in gm.iterrows():
    geom=row.geometry; area=geom.area/1e6; step=max(700,min(2500,math.sqrt(area/40)*1000))
    x0,y0,x1,y1=geom.bounds; L=[]
    yy=y0+step/2
    while yy<y1:
        xx=x0+step/2
        while xx<x1:
            if geom.contains(Point(xx,yy)): L.append((xx,yy))
            xx+=step
        yy+=step
    if not L: L=[(geom.representative_point().x,geom.representative_point().y)]
    ll=gpd.GeoSeries([Point(a) for a in L],crs=2100).to_crs(4326)
    flat=[]
    for q in ll: flat+= [round(q.x*1000),round(q.y*1000),1]
    pts[row.id]=flat
json.dump(pts,open(OUT+'geometry/population.json','w'),separators=(',',':'))
# ---------- results
P=['nd','syriza','pasok','kke','spartiates','el','niki','plefsi','mera25']
SRCID={'el':'ellinikiLysi','plefsi':'pleusi'}
PARTIES=[('kke','KKE','#d0201b'),('plefsi','Plefsi Eleftherias','#7b3fb4'),('mera25','MeRA25','#ee6b2c'),('syriza','SYRIZA','#c2187b'),('pasok','PASOK–KINAL','#1d9a4b'),('nd','New Democracy','#1660c9'),('niki','Niki','#e0a21b'),('el','Greek Solution','#32a9d8'),('spartiates','Spartiates','#7a5230')]
# seats
SEATSRC={'ND':'nd','SYRIZA':'syriza','PASOK':'pasok','KKE':'kke','Spartans':'spartiates','EL':'el','Niki':'niki','PE':'plefsi'}
EN2G={k:v for k,v in json.load(open('en_names.json'))['EN'].items()}
jun=collections.defaultdict(collections.Counter)
for l in open('mps.txt'):
    l=l.strip()
    if not l: continue
    a,b=l.split(',',1); n=1
    if '*' in b: b,n=b.split('*'); n=int(n)
    jun[b][SEATSRC[a]]+=n
for party,c,n in [('niki','Athens A',-1),('niki','Euboea',-1),('el','Drama',-1),('pasok','Kilkis',-1),('el','Evros',1),('niki','Larissa',1),('niki','Pieria',1),('nd','Nationwide',-1),('nd','Attica A',1)]: jun[c][party]+=n
JUN={gk2id[EN2G[c]]:dict(v) for c,v in jun.items() if c!='Nationwide'}; JUNSTATE=dict(jun['Nationwide'])
PIDMAP={2:'nd',4:'syriza',106:'pasok',3:'kke',108:'el'}
pj=json.load(open(SRC+'PSIFOI_p.json')); MAY={}
for k,v in pj.items():
    MAY[int(k)]={PIDMAP[q['PARTY_ID']]:q['Edres'] for q in json.loads(v)['party'] if q.get('Edres')}
MAYSTATE={'nd':7,'syriza':4,'pasok':2,'kke':1,'el':1}
def tot(x):
    c=collections.Counter()
    for d in x.values(): c.update(d)
    return c
assert sum(tot(JUN).values())==285 and sum(tot(MAY).values())==285
print('jun',dict(tot(JUN)+collections.Counter(JUNSTATE)));print('may',dict(tot(MAY)+collections.Counter(MAYSTATE)))
def row(code,name,r,seats=None,parties=P):
    v={p:r.get(SRCID.get(p,p),0) for p in parties}
    oth=r['valid']-sum(v.values())
    voters=r['valid']+r.get('blank',0)+r.get('invalid',0)
    rk=sorted(v.items(),key=lambda x:-x[1])
    o={'code':code,'name':name,'census':r['reg'],'voters':voters,'valid_votes':r['valid'],'blank':r.get('blank',0),'null_votes':r.get('invalid',0),
       'winner':rk[0][0],'winner_share':round(100*rk[0][1]/r['valid'],2),'margin':round(100*(rk[0][1]-rk[1][1])/r['valid'],2)}
    o.update(v); o['other']=oth
    if seats is not None:
        for p in parties: o['seats_'+p]=seats.get(p,0)
        o['seats_other']=0
    return o
def agg(rs):
    o=collections.Counter()
    for r in rs: o.update(r)
    return o
for tag,el,title,seats,state,date in [('2023-05','may','Parliamentary election, 21 May 2023',MAY,MAYSTATE,'21 May 2023'),('2023-06','jun','Parliamentary election, 25 June 2023',JUN,JUNSTATE,'25 June 2023')]:
    os.makedirs(OUT+'results/'+tag,exist_ok=True)
    parties=[p for p in PARTIES if any(r.get(SRCID.get(p[0],p[0]),0) for r in R[el]['dis'].values())]
    pids=[p[0] for p in parties]
    def write(fn,rows):
        with open(OUT+f'results/{tag}/{fn}.csv','w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    write('municipalities',sorted([row(MCODE[int(m)],mun_names[int(m)],r,None,pids) for m,r in R[el]['mun'].items()],key=lambda x:x['code']))
    prov=sorted([row(DCODE[int(d)],DEN[int(d)],r,seats[int(d)],pids) for d,r in R[el]['dis'].items()],key=lambda x:x['code'])
    write('provinces',prov)
    ccaa=[]
    for rc,rn in RCODE.items():
        ds=[d for d in order if DREG[d]==rc]
        a=agg([R[el]['dis'][str(d)] for d in ds]); s=agg([seats[d] for d in ds])
        ccaa.append(row(rc,rn,a,s,pids))
    write('ccaa',ccaa)
    meta={'election':tag,'title':title,'titleEs':title,'status':'final','source':'Hellenic Ministry of Interior','asOf':date,'generated':'2026-12-13T16:00+01:00',
      'levels':['municipalities','provinces','ccaa'],'seats':True,'stateSeats':state,
      'areas':{'municipalities':332,'provinces':59,'ccaa':13},'parties':[{'id':i,'label':l,'color':c} for i,l,c in parties],'otherColor':'#9aa0ad'}
    json.dump(meta,open(OUT+f'results/{tag}/meta.json','w'),indent=1,ensure_ascii=False)
json.dump(['2023-05','2023-06'],open(OUT+'results/index.json','w'))
json.dump({'dcode':DCODE,'den':DEN,'rcode':RCODE,'dreg':DREG,'order':order},open('codes.json','w'),ensure_ascii=False)
# community mapping for search.js
print('COMMUNITIES', {rc:' '.join(DCODE[d] for d in order if DREG[d]==rc) for rc in RCODE})
print('PROVINCES', [DEN[d] for d in order])
