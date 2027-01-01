"""Builds the list in ../ from raw.json (the year lists of reports 1-7) and the verdicts of reports 9 and 10.

Run: python3 variants/research/merge.py
Writes variants.csv, years.md and chart/variants.json.
"""
import collections,csv,json,os,re
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.dirname(HERE)
R=json.load(open(os.path.join(HERE,'raw.json')))
# verdicts: works / change / check / auto / unknown / no
B={'93':'1989-93','95':'1994-95','97':'1996-97','00':'1999-2000','05':'2001-05','-':'none'}
IMM="Choose the button by voltage: ECU unplugged, key on, 12 V on 4AF means \"2001-02\", 0 V means \"2003-05\"."
JOIN="Join 2O to 2M so the fuel pump runs."
GB="Gearbox behaviour is untested."
P={
'us93':('93','works','Fits as it is.','High'),
'ca93':('93','change','Fit R238 and R239 (injectors 3 and 4 have their own wires on 2Y and 2Z) and set one output per injector.','High'),
'us93a':('93','auto','Take R239 and R228 off before plugging in: 2Z is a gearbox computer wire. '+GB,'Medium'),
'ca93a':('93','auto','Fit R238 and R239, take R228 off; the gearbox wire is on 1I. '+GB,'Low'),
'us95':('95','works','Fits as it is.','High'),
'us955':('95','change','Three-wire coils: close JP205 and set a tachometer output. If the needle stays dead, its wire may be on 1F.','Medium'),
'us95x':('95','check','Look at the coil plugs. Four wires: fits as it is. Three wires (from about 30 January 1995): close JP205 and set a tachometer output.','Medium'),
'us95a':('95','auto','No wiring conflict found; keep 5 V off 1N (R228 off). '+GB,'Low'),
'us955a':('95','auto','Three-wire coils: close JP205 and set a tachometer output. Keep R228 off. '+GB,'Low'),
'us97':('97','works','Fits as it is.','High'),
'us97a':('97','auto','No driver conflict found; the gearbox computer shares the crank signal wire. '+GB,'Low'),
'us00':('00','works','Fits as it is.','High'),
'us00a':('00','auto','Engine side fits. '+GB,'Medium'),
'us01':('05','works','Fits as it is, "2001-02" button.','High'),
'us01n':('05','change',JOIN+' "2001-02" button. The pump wire on 2O is inferred for these cars.','Medium'),
'us01a':('05','auto','Engine side as the manual, "2001-02" button. '+GB,'Medium'),
'us03':('05','works','With the factory immobiliser: fits as it is, "2003-05" button. Without it, see the no-immobiliser row.','High'),
'us03c':('05','works','Fits as it is, "2003-05" button.','High'),
'us03n':('05','change',JOIN+' "2003-05" button.','High'),
'us03x':('05','check','With the factory immobiliser: fits as it is. Without: join 2O to 2M. "2003-05" button.','High'),
'us02x':('05','check','With the factory immobiliser: fits as it is. Without (built from 12/2001): join 2O to 2M. "2001-02" button.','Medium'),
'us03a':('05','auto','Engine side as the manual, "2003-05" button. '+GB,'Medium'),
'msm':('05','no','Do not plug in: our board holds the wastegate valve (4D) open whenever it has power, so boost most likely rises.','High'),
'jt':('05','no','Do not plug in: same turbo parts as the Mazdaspeed, so 4D is the wastegate valve. The plug itself was not seen.','Medium'),
'ja':('93','works','Fits as it is. No engine light wire; leave the speed input off (1M is a 180 km/h switch).','High'),
'jb':('93','auto','Take R239 and R228 off before plugging in. '+GB,'Medium'),
'jm2a':('93','unknown','Wiring looks like the normal 1.6, but the engine is tuned: it needs its own map.','Low'),
'jc':('95','works','Fits as it is.','High'),
'jca':('95','auto',GB,'Low'),
'jcd':('95','check','ECU ending -881 or four-wire coils: fits as it is. ECU ending -881B or three-wire coils: run a wire from the tachometer output to 1F, or the needle stays dead.','Medium-high'),
'jcda':('95','auto','With a three-wire coil the tachometer is on 1F. '+GB,'Low'),
'jm2c':('95','unknown','Wiring looks like the normal 1.8, but the engine is tuned: it needs its own map.','Low'),
'je':('97','works','Fits as it is.','High'),
'jea':('97','auto',GB,'Low'),
'n16':('00','change','Needs a 1.6 tune. 64-pin plug; its ECU page was not seen.','Medium'),
'n16a':('00','auto','Needs a 1.6 tune. '+GB,'Low'),
'n18':('00','works','Fits. There is no clutch input; check the fuel pressure.','High'),
'n18a':('00','auto','Engine side fits. '+GB,'Medium'),
'n18v':('05','change',JOIN+' '+IMM,'Medium'),
'n18va':('05','auto',JOIN+' '+IMM+' '+GB,'Low'),
'n16v':('05','unknown','72-pin plug, wiring not seen. Check 4D, 4R and the pump wire on one car first.','Low'),
'nmix1':('-','check','1.8: 2001-05 board with 2O joined to 2M. 1.6: still the 64-pin plug, 1999-2000 board with a 1.6 tune.','Medium'),
'nmix2':('05','check','1.8: join 2O to 2M. 1.6: unknown, wiring not seen.','Low'),
'nmix3':('05','check','1.8: join 2O to 2M. 1.6: unknown, wiring not seen. Turbo: must not be used.','Low'),
'nmix12':('-','check','Goes by plug. 64-pin: 1999-2000 board with a 1.6 tune. 72-pin 1.8: join 2O to 2M. 72-pin 1.6: unknown.','Low'),
'e115':('93','works','Fits. First check that the crank signal is on 2E.','Medium'),
'egp':('93','change','Fit R238 and R239 and set one output per injector.','Medium-high'),
'eha':('93','no','Do not plug in as it is: the crank signal is on 2F, which our board grounds, so it will not start. Would work with the signal taken from 2F, 2F not grounded, and R238 and R239 fitted.','High'),
'e16x':('93','check','Read the ECU label. B6GP (no immobiliser): fit R238 and R239. B6HA (immobiliser): must not be used as it is.','Medium'),
'e18':('95','works','Fits. From about February 1995, check the coil plugs and whether the tachometer is on 2I or 1F.','Medium'),
'ebps':('97','change','Move the fuel pump output to 1V and leave 1U open.','Medium-high'),
'ebpsa':('97','unknown','Probably fits. Measure the pump wire first: 1U expected.','Low'),
'e18y':('-','check','Two ECU plugs (built before 1 September 1995): 1994-95 board fits. Three plugs: 1996-97 board, pump output moved to 1V.','Medium'),
'emix':('-','check','1.6: read the ECU label (B6GP can work, B6HA must not be used as it is). 1.8: 1996-97 board, pump output moved to 1V.','Medium'),
'eaut':('-','unknown','No proof that this car was sold.','Low'),
'bbr':('93','no','Do not plug in as it is: an add-on turbo computer is spliced into the harness. It needs its own map.','Medium'),
'e1':('00','change','Join 3N to 3P so the fuel pump runs. Needs a 1.6 tune.','Medium-high'),
'e2':('00','change','Join 3N to 3P so the fuel pump runs.','High'),
'e12':('00','change','Join 3N to 3P so the fuel pump runs. The 1.6 also needs its own tune.','Medium-high'),
'f1':('05','change','Variable valve timing off and a 1.6 tune; look at 4D first. '+IMM,'Medium'),
'f2':('05','works','Fits. '+IMM+' Expect "2001-02".','Medium-high'),
'f12':('05','change','1.8 fits; the 1.6 needs variable valve timing off and its own tune. '+IMM,'Medium'),
'f2a':('05','auto','Engine side probably as the manual. '+IMM+' '+GB,'Low'),
'fx':('05','check','Engine not stated. The 1.8 fits; the 1.6 needs variable valve timing off and its own tune. '+IMM,'Low'),
'komp':('05','no','Do not use with our tune: it is supercharged, and its extra wiring is unknown.','Low'),
'a1':('93','works','Fits as it is. No engine light wire.','Medium'),
'a2':('95','works','Fits. The tachometer may be on 2I or 1F; on 1F the needle stays dead.','Medium'),
'a2a':('95','auto',GB,'Low'),
'a23':('-','check','Two ECU plugs: 1994-95 board. Three plugs: 1996-97 board, pump output moved to 1V.','Medium'),
'a23a':('-','auto','Two ECU plugs: 1994-95 board. Three plugs: 1996-97 board, pump output moved to 1V. '+GB,'Low'),
'a3':('97','change','Move the fuel pump output to 1V.','Medium'),
'a3a':('97','auto','Move the fuel pump output to 1V. '+GB,'Low'),
'a4':('00','change','Join 3N to 3P so the fuel pump runs.','Medium'),
'a4a':('00','auto','Join 3N to 3P so the fuel pump runs. '+GB,'Low'),
'a5':('05','works','Fits. '+IMM,'Medium'),
'a5a':('05','auto',IMM+' '+GB,'Low'),
'sp':('05','no','Do not use with our tune: a dealer turbo that needs its own map.','Medium'),
'nz':('-','unknown','No New Zealand wiring source. Expected to match the Australian car of the year.','Low'),
'nz4':('00','change','Join 3N to 3P so the fuel pump runs. Judged from the Australian list.','Low'),
'nzj':('05','change','Ordered from Japan, so treat as Japanese: join 2O to 2M. '+IMM,'Low'),
'g95':('95','works','Expected to fit, as the European 1.8. Check the coil plugs and the tachometer wire.','Low'),
'g5':('05','works','Fits. '+IMM,'Medium-low'),
'g5n':('05','change',JOIN+' '+IMM,'Medium-low'),
'g1':('05','change','As the European 1.6: variable valve timing off and a 1.6 tune; look at 4D first. '+IMM,'Low-medium'),
'unk':('-','unknown','No wiring source found.','Low'),
}
MAN={'USA':'5-speed'}
out=[]
def add(d,p,**k):
    y=dict(d);y.update(k);b,v,a,c=P[p]
    out.append(dict(year=int(y['Year']),market=y['Market'],variant=y['Variant / edition'],chassis=y['Chassis'],engine=y['Engine'],gearbox=y['Gearbox'],dates=y['Built / sold (dates)'],number=y['Number'],ecu=y['ECU no.'],board=B[b],verdict=v,action=a,conf=c,source=y['Source + tag'],profile=p,_r=d['_r']))
AT='4-speed automatic'
def ma(d,m,a,mg=None,**k):
    """split a combined row in a manual and an automatic one"""
    add(d,m,Gearbox=mg or '5-speed manual',**k.get('M',{})); add(d,a,Gearbox=AT,**k.get('A',{}))
IFA=' If it is an automatic: engine side only, gearbox untested.'
done=collections.Counter()
for i,d in enumerate(R):
    r=d['_r'];c=d['Electrics as'].replace('*','');g=d['Gearbox'];y=int(d['Year']);v=d['Variant / edition'];n=len(out)
    d['Market']={'US':'USA'}.get(d['Market'],d['Market'])
    if r==1:
        m={'1':'us93','2':'ca93','3':'us93a','4':'ca93a','5':'us93','6':'us93a','7':'us95','8':'us955','9':'us95a','10':'us955a','11':'us97','12':'us97','13':'us97a'}
        if c in m: add(d,m[c])
        elif i==21:
            add(d,'us93',**{'Variant / edition':v+' (not California)'}); add(d,'ca93',**{'Variant / edition':v+' (California)'})
        elif c=='7 or 8' or c.startswith('7 or 9, 8'): add(d,'us95x')
        elif c=='9 or 10': add(d,'us95a')
        else:
            a,b=c.split(' or ')
            if g=='unknown': add(d,m[a])
            else: ma(d,m[a],m[b])
    elif r==2:
        ca=d['Market']=='Canada'; six='6MT' in g; mg='5- or 6-speed manual' if '5MT, 6MT' in g else '6-speed manual' if six else '5-speed manual'
        e=lambda a,b:{'M':{'ECU no.':a},'A':{'ECU no.':b}}
        if 'MSM' in c: add(d,'msm',**{'ECU no.':'BP8P' if ca else 'BP8J (California), BP8P (other states)'})
        elif c.startswith(('MT99','MT01','MT03')):
            yr=c[2:4].replace('99','00'); has='AT' in c and g!='unknown'
            if has:
                ecu={1999:('BP4W','BP4X'),2000:('BP4W, BP5T','BP4X'),2001:('BP6F','BP6H'),2002:('BP6F','BP6H'),2003:('BP7F','BP7G'),2004:('BP7V, BP8R','BP7W, BP8S'),2005:('BP7V, BP8R','BP7W, BP8S')}[y]
                ma(d,'us'+yr,'us'+yr+'a',mg,**e(*ecu))
            else:
                ed='standard' not in v
                p='us'+yr
                if yr=='03': p='us03x' if ed else 'us03c'
                if y==2002 and ed: p='us02x'
                add(d,p)
        else: raise Exception(c)
    elif r==3:
        if c.startswith('A for'): add(d,'jm2a')
        elif c.startswith('C for'): add(d,'jm2c')
        else:
            p={'A: NA6CE manual':'ja','B: NA6CE automatic':'jb','C: NA8C Series 1':'jc','C: NA8C Series 1, automatic':'jca','E: NA8C Series 2':'je','E: NA8C Series 2, automatic':'jea'}.get(c) or ('jcda' if 'automatic' in c else 'jcd')
            add(d,p)
    elif r==4:
        k={'A':('n16','n16a'),'B':('n18','n18a'),'C':('n16','n16a'),'D':('n18v','n18va'),'E':('n16v','n16v'),'F':('n18v','n18va')}
        if c in k:
            mg='6-speed manual' if '6MT' in g else '5-speed manual'
            if '4AT' in g and 'MT,' in g: ma(d,*k[c],mg)
            else: add(d,k[c][1 if g=='4AT' else 0])
        elif c=='G': add(d,'jt')
        else: add(d,{'C or D':'nmix1','E or F':'nmix2','C or D, then E or F':'nmix12'}.get(c,'nmix3'))
    elif r==5:
        L=lambda a:{'ECU no.':a}
        if c=='1': add(d,'e115',**({'ECU no.':'B64E'} if 'B66B' in d['ECU no.'] else {}))
        elif c=='8': add(d,'bbr')
        elif c=='7': add(d,'eaut')
        elif i==318: add(d,'egp',**{'ECU no.':'B6GP','Built / sold (dates)':'12/1994 at the earliest by Mazda\'s export catalogue; 01/1995 per German Wikipedia'})
        elif i==322:
            add(d,'egp',**{'ECU no.':'B6GP','Variant / edition':v+', no immobiliser','Built / sold (dates)':'from early 1995'})
            add(d,'eha',**{'ECU no.':'B6HA','Variant / edition':v+', factory immobiliser','Built / sold (dates)':'built from 1 September 1995'})
        elif i==323:
            add(d,'e18',**{'ECU no.':'BPR5, BPR6 (two plugs)','Variant / edition':v+', to August','Built / sold (dates)':'built before 1 September 1995'})
            add(d,'ebps',**{'ECU no.':'BPS9, BPU1 (three plugs)','Variant / edition':v+', from September','Built / sold (dates)':'built from 1 September 1995'})
        elif i in(325,326): add(d,'e18y')
        elif c=='4': add(d,'e18',**{'ECU no.':'BPF9, BPJ1 (seller label BPF8)'} if 'BPF' in d['ECU no.'] else {})
        elif i in(330,339):
            add(d,'eha',**{'ECU no.':'B6HA','Variant / edition':v+', factory immobiliser'}); add(d,'egp',**{'ECU no.':'B6GP','Variant / edition':v+', no immobiliser'})
        elif i in(332,341):
            add(d,'ebps',**{'ECU no.':'BPS9 or BPU1','Variant / edition':v+', factory immobiliser'}); add(d,'ebpsa',**{'ECU no.':'BPSA','Variant / edition':v+', no immobiliser'})
        elif c=='2 or 3': add(d,'e16x')
        elif c=='3': add(d,'eha',**({'ECU no.':'B6HA (case mark B6HB)'} if d['ECU no.']!='unknown' else {}))
        elif c=='6': add(d,'ebps',**({'ECU no.':'BPS9 (case mark BPU2)'} if 'BPU2' in d['ECU no.'] else {}))
        elif i==350:
            add(d,'e16x',**{'Variant / edition':'1.6, 90 PS, remaining stock','Engine':'1.6, 90 PS','ECU no.':'B6GP or B6HA'}); add(d,'ebps',**{'Variant / edition':'1.8, remaining stock','Engine':'1.8','ECU no.':'BPS9 or BPU1'})
        elif c=='3 or 6': add(d,'emix')
        else: raise Exception((i,c))
    elif r==6:
        d['Chassis']='NB'
        k={'NB1 1.6':'e1','NB1 1.8':'e2','NB1 1.6 or NB1 1.8':'e12','NB2 1.6':'f1','NB2 1.8':'f2','NB2 1.6 or NB2 1.8':'f12','NB2 1.8 automatic':'f2a','NB2 (engine unknown)':'fx','unknown; base car NB2 1.8':'komp'}
        x={}
        if i==364: x['Gearbox']='unknown'
        if 'Trilogy' in v: x['Number']=d['Number']+' (the same 333 is given for the UK, Germany and Italy)' if '333' in d['Number'] else d['Number']
        if 'Etna' in v: x['Number']='200 or 250, one batch over three years'
        add(d,k[c],**x)
    elif r==7:
        nz=d['Market']=='New Zealand'; auto='gearbox wires' in c or g=='4AT'
        if d['Market']=='General export':
            if 'turbo' in v: add(d,'msm')
            elif 'US type' in v:
                p='us00' if y<2000 else 'us01' if y<=2002 else 'us03'
                em={2000:('BP6F','BP6H'),2001:('BP6F; BP7C without immobiliser','BP6H; BP7B without immobiliser'),2002:('BP6F, BP7F; BP7C without immobiliser','BP6H, BP7G; BP7B without immobiliser'),2003:('BP7F; BP7J without immobiliser','BP7G'),2004:('BP7V, BP8R; BP7X without immobiliser','BP7W, BP8S'),2005:('BP7V, BP8R; BP7X without immobiliser','BP7W, BP8S')}[y]
                ma(d,'us01' if y==2000 else 'us02x' if y<=2002 else 'us03x',p+'a',M={'ECU no.':em[0]},A={'ECU no.':em[1]})
            elif v=='1.6' and y<1998:
                add(d,'egp',**{'Variant / edition':'1.6, no immobiliser','ECU no.':'B6GP'})
                if y==1995 or y>=1996: add(d,'eha',**{'Variant / edition':'1.6, factory immobiliser','ECU no.':'B6HA','Built / sold (dates)':'from 1 September 1995'})
            elif v=='1.6': add(d,'g1')
            elif 'to 1 Sept' in v: ma(d,'g95','us95a')
            elif 'from 1 Sept' in v:
                add(d,'ebps',Gearbox='manual',**{'Variant / edition':v+', factory immobiliser','ECU no.':'BPS9, BPU1'})
                add(d,'ebpsa',Gearbox='manual',**{'Variant / edition':v+', no immobiliser','ECU no.':'BPSA'})
                add(d,'a3a',Gearbox=AT)
            elif auto: add(d,'a5a')
            elif 'no immobiliser' in v: add(d,'g5n')
            else: add(d,'g5')
        elif c=='SP': add(d,'sp')
        elif c=='SE': add(d,'msm')
        elif d['Market']=='Singapore': add(d,'g1')
        elif i==540: add(d,'nzj')
        elif nz: add(d,'nz4' if c.startswith('A4') else 'nz')
        elif c.startswith('unknown'): add(d,'unk')
        elif c.startswith('A2; late'): add(d,'a23a' if auto else 'a23')
        else:
            b=c[:2].lower()
            if g=='6MT, 4AT': ma(d,b,b+'a','6-speed manual')
            else: add(d,b+('a' if auto else ''))
    assert len(out)>n,(i,c)
# cars without immobiliser, from Mazda's US parts catalogue
for y,g,e,p,dt in((2002,'5-speed manual','BP7C','us01n','built from 1 December 2001'),(2002,AT,'BP7B','us01a','built from 1 December 2001'),(2003,'5-speed manual','BP7J','us03n','2003 model year'),(2004,'5-speed manual','BP7X','us03n','2004 model year'),(2005,'5-speed manual','BP7X','us03n','2005 model year')):
    out.append(dict(year=y,market='USA',variant='Car without factory immobiliser (trim not stated)',chassis='JM1NB35',engine='BP-Z3 VVT',gearbox=g,dates=dt,number='unknown',ecu=e,board='2001-05',verdict=P[p][1],action=P[p][2]+(' Join 2O to 2M.' if p=='us01a' else ''),conf='Medium' if y==2002 else P[p][3],source="Mazda US parts catalogue (AUNA08, AUNA09) [FACTORY data, third-party site]",profile=p,_r=2))
GM={'5MT':'5-speed manual','5-speed':'5-speed manual','6MT':'6-speed manual','6-speed':'6-speed manual','4AT':AT,'4-speed auto':AT,'MT':'manual','either':'5-speed manual','5-speed; 6-speed on UK Sport':'5-speed manual; 6-speed on UK Sport','as the donor':'as the base car'}
last=None
for o in out:
    o['gearbox']=GM.get(o['gearbox'],o['gearbox'])
    txt=' '.join(o[k] for k in('variant','dates','number','ecu','source'))
    o['restricted']=bool(re.search(r'⚑|†|\\?\*|miata\.net|mx5passionroma',txt.replace('**','')))
    for k in('variant','chassis','engine','dates','number','ecu','source'):
        o[k]=re.sub(r'\s*(⚑|†|\\\*|\*+)','',o[k]).replace('\\','').strip()
    if re.match(r'(as above|same)$',o['dates']) and last: o['dates']=last['dates']
    if o['ecu'] in('as above','as gearbox','as date and gearbox','as gearbox and state','as 1997'): o['ecu']='as the base car'
    if o['source']=='same' and last: o['source']=last['source']
    if o['gearbox']=='unknown' and o['verdict'] in('works','change','check') and o['market'] not in('France',): o['action']+=IFA
    if o['gearbox'] in('unknown',) and o['profile'] in('e12','e1','e2'): o['action']=o['action'].replace(IFA,'')
    last=o
ORDER={'USA':0,'USA, California':1,'Canada':2,'Japan':3}
out.sort(key=lambda o:(o['year'],ORDER.get(o['market'],4)))
REG=lambda m:'USA' if m.startswith('USA') else m if m in('Canada','Japan','Australia','New Zealand','General export') else 'UK' if m=='UK' else 'UK, Europe' if m in('UK, Europe','Europe incl. UK') else 'Other' if m in('Taiwan','Hong Kong','Singapore','South Africa') else 'Europe'
K5={'W':'T W White','D':'German Wikipedia','E':'Wikipedia','F':'autoencyclopedie.com','H':'Hagerty UK','M':'mx5global.com','G':'search excerpt'}
K6={'TWW':'T W White','HH':'mx-5.hamburg','BD':'bavariadirekt.de','MT':'mecatechnic.com','AE':'autoencyclopedie.com','AS':'automobile-sportive.com','RC':'ruoteclassiche.it','MB':'motorbox.com','RB':'roadster.blog','AB':'autobild.de','CA':'caradisiac.com','AD':'ADAC','WP':'Wikipedia','ox.mx5oc':'mx5oc.co.uk','mx5oc 140160, 61372':'mx5oc.co.uk threads 140160, 61372'}
K1={'CEG':'Mitchell parts guide 1990-97','WM-Z':'Mazda 1990 US manual, section Z','M93 p. 11':'1993 wiring diagrams p. 11','M93':'1993 wiring diagrams','M95':'1995 wiring diagrams','M97':'1997 wiring diagrams','B92':'1992 US brochure','B93':'1993 US brochure','B94':'1994 US brochure','B96':'1996 US brochure','B97':'1997 US brochure'}
def ex(t,K):
    return re.sub(r'(?<![\w&.-])('+'|'.join(sorted(map(re.escape,K),key=len,reverse=True))+r')(?![\w&-])',lambda m:K[m[1]],t)
def tidy(t):
    t=re.sub(r'\[FACTORY press\] (\d)',r'Mazda Japan press release \1',t)
    t=re.sub(r'\[([A-Z]+)\]$',lambda m:{'SELLER':'[seller]'}.get(m[0],m[0].lower()),t)
    t=re.sub(r'\[[^\]]+\]',lambda m:m[0].lower(),t)
    if t in('[seller]',): t='dealer parts list [seller]'
    t=re.sub(r'^\[seller\](?=[;,] )','dealer parts list [seller]',t)
    t=re.sub(r'^\[seller\] trim','dealer parts list [seller], trim',t)
    t=re.sub(r'\[club\]','miata.net registry data [club]' if 'miata.net' not in t else '[club]',t)
    t=t.replace('EPC General','Mazda export parts catalogue').replace('mx5vic','MX-5 Club of Victoria').replace('repo ECU','ECU number from our notes').replace('[web] ','')
    return t[0].upper()+t[1:] if t[0]!='[' and not re.match(r'[a-z0-9-]+\.[a-z]',t) else t
for o in out:
    K={1:K1,5:K5,6:K6}.get(o['_r'])
    if K:
        o['source']=ex(o['source'],K)
        if o['_r']!=1: o['dates']=ex(o['dates'],K); o['number']=ex(o['number'],K)
    o['source']=tidy(o['source'])
    o['region']=REG(o['market']); o.pop('_r'); o.pop('profile')

print(len(out)); C=collections.Counter
print(C(o['verdict'] for o in out)); print(C(o['region'] for o in out)); print(C(o['gearbox'] for o in out)); print('restricted',sum(o['restricted'] for o in out))
print(sorted(C((o['year']) for o in out).items()))

# sanity
for o in out:
    if 'auto' in o['gearbox'] and o['verdict'] in('works','change','check'): print('AUTO?',o['year'],o['market'],o['variant'])
    if o['verdict']=='auto' and 'auto' not in o['gearbox']: print('MAN?',o['year'],o['market'],o['variant'],o['gearbox'])
    for k,x in o.items():
        if isinstance(x,str) and(not x or x.startswith('as above')): print('EMPTY',k,o['year'],o['market'],o['variant'],repr(x))

K=['year','region','market','variant','chassis','engine','gearbox','dates','number','ecu','board','verdict','action','conf','source','restricted']
open(os.path.join(OUT,'chart','variants.json'),'w').write('[\n'+',\n'.join(json.dumps({k:o[k] for k in K},ensure_ascii=False,separators=(',',':')) for o in out)+'\n]\n')

NAMES=dict(works='Fits',change='Fits after a change',check='Depends on the car',auto='Gearbox untested',unknown='Unknown',no='Must not be used')
H=['Year','Market','Version','Chassis','Engine','Gearbox','Dates','Number','ECU number','Board','Verdict','What to do','Confidence','Source','Restricted source']
CK=[k for k in K if k!='region']
def val(o,k): return NAMES[o[k]] if k=='verdict' else ('yes' if o[k] else '') if k=='restricted' else 'not decided' if k=='board' and o[k]=='none' else o[k]
with open(os.path.join(OUT,'variants.csv'),'w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(H)
    for o in out: w.writerow([val(o,k) for k in CK])
e=lambda t:str(t).replace('|','\\|')
L=['# Every MX-5, Miata and Eunos Roadster, 1989 to 2005, year by year','','How to read this list, and what the verdicts rest on: [README.md](README.md). The same rows as a file: [variants.csv](variants.csv).','','Years: '+' · '.join(f'[{y}](#{y})' for y in range(1989,2006)),'']
for y in range(1989,2006):
    Y=[o for o in out if o['year']==y];c=collections.Counter(o['verdict'] for o in Y)
    L+=[f'## {y}','',f'{len(Y)} entries: '+', '.join(f'{c[k]} {NAMES[k].lower()}' for k in NAMES if c[k])+'.','','| Market | Version | Chassis, engine, gearbox | Dates | Number | ECU number | Board | Verdict | What to do | Confidence | Source |','|'+'---|'*11]
    for o in Y:
        L.append('| '+' | '.join(e(x) for x in(o['market'],o['variant'],f"{o['chassis']}, {o['engine']}, {o['gearbox']}",o['dates'],o['number'],o['ecu'],val(o,'board'),NAMES[o['verdict']],o['action'],o['conf'],o['source']+(' (restricted source)' if o['restricted'] else '')))+' |')
    L.append('')
open(os.path.join(OUT,'years.md'),'w').write('\n'.join(L))
