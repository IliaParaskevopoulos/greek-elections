import json, csv, os, collections
import pandas as pd
B='/home/claude/build/'; OUT='/home/claude/es/site/data/results/'
names=json.load(open(B+'names.json')); C=json.load(open('codes.json')); MC={int(k):v for k,v in json.load(open('mcode.json')).items()}
mun_dist={int(k):v for k,v in names['mun_dist'].items()}; mun_names={int(k):v for k,v in names['mun_names'].items()}
dist_names={int(k):v for k,v in names['dist_names'].items()}
DCODE={int(k):v for k,v in C['dcode'].items()}; DEN={int(k):v for k,v in C['den'].items()}; RCODE=C['rcode']; DREG={int(k):v for k,v in C['dreg'].items()}; order=C['order']
def row(code,name,r,pids):
    v={p:int(r.get(p,0)) for p in pids}; oth=int(r['valid'])-sum(v.values())
    rk=sorted(v.items(),key=lambda x:-x[1]); valid=int(r['valid'])
    o={'code':code,'name':name,'census':int(r['reg']),'voters':valid+int(r['blank'])+int(r['invalid']),'valid_votes':valid,'blank':int(r['blank']),'null_votes':int(r['invalid']),
       'winner':rk[0][0],'winner_share':round(100*rk[0][1]/valid,2),'margin':round(100*(rk[0][1]-rk[1][1])/valid,2)}
    o.update(v); o['other']=oth; return o
def write(tag,fn,rows):
    os.makedirs(OUT+tag,exist_ok=True)
    with open(OUT+f'{tag}/{fn}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def emit(tag,title,date,parties,MUN,DIS,seats,PSEATS=None,STATE=None,PNAMES=None):
    pids=[p[0] for p in parties]
    if not isinstance(next(iter(DIS)),str): DIS={DCODE[d]:r for d,r in DIS.items()}
    PNAMES=PNAMES or {}
    write(tag,'municipalities',sorted([row(MC[m],mun_names[m],r,pids) for m,r in MUN.items()],key=lambda x:x['code']))
    CODEDEN={DCODE[d]:DEN[d] for d in order}
    def addseats(o,st):
        if PSEATS is None: return o
        for p in pids: o['seats_'+p]=st.get(p,0)
        o['seats_other']=0; return o
    write(tag,'provinces',sorted([addseats(row(c,PNAMES.get(c,CODEDEN[c]),r,pids),(PSEATS or {}).get(c,{})) for c,r in DIS.items()],key=lambda x:x['code']))
    cc=[]
    for rc,rn in RCODE.items():
        a=collections.Counter(); st=collections.Counter()
        for c,r in DIS.items():
            if c[:2] and DREG[[d for d in order if DCODE[d]==c][0]]==rc: a.update(r); st.update((PSEATS or {}).get(c,{}))
        cc.append(addseats(row(rc,rn,a,pids),st))
    write(tag,'ccaa',cc)
    meta={'election':tag,'title':title,'titleEs':title,'status':'final','source':'Hellenic Ministry of Interior','asOf':date,'generated':'2026-12-13T17:00+01:00',
      'levels':['municipalities','provinces','ccaa'],'seats':PSEATS is not None,**({'stateSeats':STATE} if PSEATS is not None else {'nationalSeats':seats}),
      'areas':{'municipalities':len(MUN),'provinces':59,'ccaa':13},'parties':[{'id':i,'label':l,'color':c} for i,l,c in parties],'otherColor':'#9aa0ad'}
    json.dump(meta,open(OUT+f'{tag}/meta.json','w'),indent=1,ensure_ascii=False)
    tot=collections.Counter()
    for r in DIS.values(): tot.update(r)
    if PSEATS is not None:
        st=collections.Counter(STATE)
        for v in PSEATS.values(): st.update(v)
        assert dict(st)=={k:v for k,v in seats.items() if v}, (tag,dict(st),seats)
        print(tag,'seats ok',sum(st.values()), len(PSEATS),'constituencies')
    print(tag,len(MUN),'munis', {p:round(100*tot[p]/tot['valid'],2) for p in pids}, 'turnout',round(100*(tot['valid']+tot['blank']+tot['invalid'])/tot['reg'],2))
# ---- 2015 (Kallikratis municipalities, 56 old constituencies)
COLS={'ΣΥΝΑΣΠΙΣΜΟΣ ΡΙΖΟΣΠΑΣΤΙΚΗΣ ΑΡΙΣΤΕΡΑΣ-ΣΥΡΙΖΑ':'syriza','ΝΕΑ ΔΗΜΟΚΡΑΤΙΑ ':'nd','Λαικός Σύνδεσμος - Χρυσή Αυγή':'xa','Λαϊκός Σύνδεσμος - Χρυσή Αυγή':'xa','ΤΟ ΠΟΤΑΜΙ':'potami',
 'Κ.Κ.Ε. - ΚΟΜΜΟΥΝΙΣΤΙΚΟ ΚΟΜΜΑ ΕΛΛΑΔΑΣ':'kke','ΠΑ.ΣΟ.Κ':'pasok','ΔΗΜΟΚΡΑΤΙΚΗ ΣΥΜΠΑΡΑΤΑΞΗ (ΠΑ.ΣΟ.Κ. - ΔΗΜ.ΑΡ.)':'pasok','ΚΙΝΗΜΑ ΔΗΜΟΚΡΑΤΩΝ ΣΟΣΙΑΛΙΣΤΩΝ':'kidiso',
 'Ενωση Κεντρώων':'ek','ΛΑΪΚΗ ΕΝΟΤΗΤΑ':'lae'}
def anel(c): return c.startswith('Ανεξάρτητοι Ελληνες')
SRC='/home/claude/src/ppetoumenos__election_data_gr/'
def load2015(d):
    m=pd.read_csv(SRC+d+'_municipalities.csv',sep='\t')
    pc=list(m.columns[10:])
    def rec(r):
        o=collections.Counter({'reg':r['registered voters'],'valid':r['valid votes'],'blank':r['blank votes'],'invalid':r['invalid votes']})
        for c in pc:
            k='anel' if anel(c) else COLS.get(c)
            if k: o[k]+=int(r[c])
        return o
    MUN={}; DIS=collections.defaultdict(collections.Counter); special=collections.defaultdict(collections.Counter); old2new=collections.defaultdict(set)
    for _,r in m.iterrows():
        x=rec(r)
        if r['id']<=9325:
            MUN[int(r['id'])]=x; DIS[mun_dist[int(r['id'])]].update(x); old2new[r['district']].add(mun_dist[int(r['id'])])
        else: special[r['district']].update(x)
    # special polling stations: to their constituency, or shared by registered voters where the old one is now several
    for od,x in special.items():
        news=sorted(old2new[od]); w={n:DIS[n]['reg'] for n in news}; tw=sum(w.values())
        for k,v in x.items():
            left=v
            for i,n in enumerate(news):
                part=v-sum(round(v*w[q]/tw) for q in news[:-1]) if i==len(news)-1 else round(v*w[n]/tw)
                DIS[n][k]+=part
    return MUN,dict(DIS)
P15a=[('kke','KKE','#d0201b'),('syriza','SYRIZA','#c2187b'),('kidiso','KIDISO','#8fbf3f'),('pasok','PASOK','#1d9a4b'),('potami','To Potami','#f29a2e'),('nd','New Democracy','#1660c9'),('anel','Independent Greeks','#2f6f9f'),('xa','Golden Dawn','#2b2b2b')]
P15b=[('kke','KKE','#d0201b'),('lae','Popular Unity','#9e1f3b'),('syriza','SYRIZA','#c2187b'),('pasok','Democratic Coalition (PASOK–DIMAR)','#1d9a4b'),('potami','To Potami','#f29a2e'),('ek','Union of Centrists','#a39a2a'),('nd','New Democracy','#1660c9'),('anel','Independent Greeks','#2f6f9f'),('xa','Golden Dawn','#2b2b2b')]
EN2G=json.load(open('en_names.json'))['EN']; gk2id0={v:k for k,v in dist_names.items()}
def norm(x): return x.replace('Ε','Ε').strip()
import unicodedata
def key(x): return ''.join(c for c in unicodedata.normalize('NFD',x) if unicodedata.category(c)!='Mn').strip()
GKEY={key(v):k for k,v in dist_names.items()}
OLD={"Β' Αθηνών":'39','Αττικής':'44'}
def districts2015(d):
    t=pd.read_csv(SRC+d+'_districts.csv',sep='\t'); pc=list(t.columns[8:]); out={}
    for _,r in t.iterrows():
        o=collections.Counter({'reg':r['registered voters'],'valid':r['valid votes'],'blank':r['blank votes'],'invalid':r['invalid votes']})
        for c in pc:
            k='anel' if anel(c) else COLS.get(c)
            if k: o[k]+=int(r[c])
        nm=r['district'].strip()
        code=OLD.get(nm) or DCODE[GKEY[key(nm)]]
        out[code]=o
    assert len(out)==56,len(out)
    return out
PK={'SYRIZA':'syriza','ND':'nd','XA':'xa','Potami':'potami','KKE':'kke','ANEL':'anel','PASOK':'pasok','EK':'ek'}
def seats2015(f):
    S={};state={}
    for l in open(f):
        c,r=l.strip().split(': '); d={PK[x.rsplit(' ',1)[0]]:int(x.rsplit(' ',1)[1]) for x in r.split(', ')}
        if c=='State': state=d; continue
        code={'Athens B':'39','Attica':'44'}.get(c) or DCODE[gk2id0[EN2G[c]]]
        S[code]=d
    return S,state
OLDNAMES={'39':'Athens B','44':'Attica'}
MUN,_=load2015('20150125'); S,ST=seats2015('jan2015.txt'); emit('2015-01','Parliamentary election, 25 January 2015','25 January 2015',P15a,MUN,districts2015('20150125'),{'syriza':149,'nd':76,'xa':17,'potami':17,'kke':15,'anel':13,'pasok':13},S,ST,OLDNAMES)
MUN,_=load2015('20150920'); S,ST=seats2015('sep2015.txt'); emit('2015-09','Parliamentary election, 20 September 2015','20 September 2015',P15b,MUN,districts2015('20150920'),{'syriza':145,'nd':75,'xa':18,'pasok':17,'kke':15,'potami':11,'anel':10,'ek':9},S,ST,OLDNAMES)
if False:
    MUN,DIS=load2015('20150125'); emit('2015-01','Parliamentary election, 25 January 2015','25 January 2015',P15a,MUN,DIS,{'syriza':149,'nd':76,'xa':17,'potami':17,'kke':15,'anel':13,'pasok':13})
    MUN,DIS=load2015('20150920'); emit('2015-09','Parliamentary election, 20 September 2015','20 September 2015',P15b,MUN,DIS,{'syriza':145,'nd':75,'xa':18,'pasok':17,'kke':15,'potami':11,'anel':10,'ek':9})
# ---- 2019 (ministry figures already on today's municipalities and constituencies)
S2='/home/claude/src/GrigorisLionis__Elektion-Data-Scraper/'
codes={}
for r in csv.reader(open(S2+'kwdikoi.csv',encoding='utf-8')):
    if r[0].startswith('#'): continue
    codes[(r[3].strip(),r[1].strip())]=int(r[2])
gk2id={v:k for k,v in dist_names.items()}
K={'nd':'nd','syriza':'syriza','pasok':'pasok','kke':'kke','ellinikiLysi':'el','mera25':'mera25','NA41':'xa','GRMAMMENOI':'reg','EGYRA':'valid','AKYRA':'invalid','LEFKA':'blank'}
MUN=collections.defaultdict(collections.Counter); DIS=collections.defaultdict(collections.Counter); cur=None
for line in open(S2+'votes2019.csv',encoding='utf-8'):
    if line.count(',')!=6: continue
    _,kind,name,_,district,party,v=line.rstrip('\n').split(','); v=int(v); k=K.get(party)
    if kind=='DISTRICT': rec=DIS[gk2id[district]]
    else:
        if party!='EGYRA': cur=codes[(name,district)]
        rec=MUN[cur]
    if k: rec[k]+=v
P19=[('kke','KKE','#d0201b'),('mera25','MeRA25','#ee6b2c'),('syriza','SYRIZA','#c2187b'),('pasok','KINAL (PASOK)','#1d9a4b'),('nd','New Democracy','#1660c9'),('el','Greek Solution','#32a9d8'),('xa','Golden Dawn','#2b2b2b')]
s19=json.load(open('s2019.json')); m19=json.load(open('ep2019_map.json'))
S19={DCODE[m19[ep]]:{k:v for k,v in d.items() if v} for ep,d in s19['seats'].items()}
emit('2019-07','Parliamentary election, 7 July 2019','7 July 2019',P19,dict(MUN),dict(DIS),{'nd':158,'syriza':86,'pasok':22,'kke':15,'el':10,'mera25':9},S19,{'nd':5,'syriza':4,'pasok':1,'kke':1,'el':1})
json.dump(['2015-01','2015-09','2019-07','2023-05','2023-06'],open(OUT+'index.json','w'))
