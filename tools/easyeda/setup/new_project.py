# -*- coding: utf-8 -*-
"""board.json 을 보고 빈 .eprj3 프로젝트를 만든다(한 번만 실행). 도면 틀 BARAM_A3_2 는 setup/frame.json 에 있다.
PCB 문서는 EasyEDA 에서 setup/new_pcb.js 로 만들고, 돌려준 uuid 를 ids.json 의 "pcb" 에 적는다."""
import copy,json,os,secrets,sys,time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as K
P=f'{K.ROOT}/hardware/{K.NAME}'; F=json.load(open(K.H+'/setup/frame.json',encoding='utf-8')); SCH,BOARD,PAGES=K.SCH,K.BOARD,K.PAGES
if os.path.exists(f'{P}/{K.NAME}.eprj3'): sys.exit('이미 있음: '+P)
hx=lambda:secrets.token_hex(8); J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
now=int(time.time()*1000); day=time.strftime('%Y-%m-%d'); su,bu=hx(),hx(); sheets={}; line=lambda a,b:J(a)+'||'+(J(b) if b is not None else '')+'|'
os.makedirs(f'{P}/sch/{SCH}',exist_ok=True)
for z,name in enumerate(PAGES,1):
    u,cid,t=hx(),hx(),10; rows=[]
    v={'@Project Name':K.NAME,'@Page Count':str(len(PAGES)),'@Page No':str(z),'@Schematic Name':SCH,'@Page Name':name,'@Create Date':day,'@Update Date':day,'Version':K.REV}   # 틀의 리비전은 보드 실크와 같게
    for a,b in copy.deepcopy(F['rows']):
        t+=1; a['ticket']=t
        if a['type']=='COMPONENT': a['id']=cid
        else:
            a['id']=hx(); b['parentId']=cid
            if b['key'] in v: b['value']=v[b['key']]
        rows.append((a,b))
    head=copy.deepcopy(F['head']); head[0]['ticket']=t+2; head[1].update(uuid=u,updateTime=now,version=str(now))
    out=[x for d in F['lib'] for x in d]+[head,({"type":"META","ticket":t+1,"id":"META"},{"title":name,"schematic":su,"source":"","zIndex":z})]+rows
    open(f'{P}/sch/{SCH}/{name}.esch2','w',encoding='utf-8').write('\n'.join(line(a,b) for a,b in out)+'\n')
    sheets[u]=dict(uuid=u,title=name,schematic_uuid=su,zIndex=z,source='',version=str(now),updateTime=now)
ver=F['head'][1]['editVersion']
open(f'{P}/sch/{SCH}/{SCH}.ecfg','w',encoding='utf-8').write(line({"type":"DOCHEAD","ticket":2},{"docType":"SCH","uuid":su,"updateTime":now,"version":str(now),"editVersion":ver})+'\n'+line({"type":"META","ticket":1,"id":"META"},{"title":SCH,"source":"","board":bu,"zIndex":None})[:-1])   # 마지막 줄 끝에는 | 가 없어야 보드와 이어진다
e=F['project']; ts=time.strftime('%Y-%m-%d %H:%M:%S'); dev=next(d[0][1]['uuid'] for d in F['lib'] if d[0][1]['docType']=='DEVICE')
e.update(name=K.NAME,content=K.J.get('title',''),created_at=ts,updated_at=ts,default_sheet=dev); e['config']['defaultSheet']=dev
e['profile'].update(boards={bu:dict(uuid=bu,title=BOARD,zIndex=1)},schematics={su:dict(uuid=su,name=SCH,board=bu,source='',version=str(now),updateTime=now)},sheets=sheets,pcbs={})
json.dump(e,open(f'{P}/{K.NAME}.eprj3','w',encoding='utf-8'),indent=2,ensure_ascii=False)
json.dump({'pages':{s['title']:s['uuid'] for s in sheets.values()},'sch':su,'board':bu,'pcb':''},open(K.H+'/ids.json','w'),indent=1)
print(P); print(open(K.H+'/ids.json').read())
