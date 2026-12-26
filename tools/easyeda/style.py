# -*- coding: utf-8 -*-
"""회로도 모양 검사. run.py 가 부른다(결과는 STYLE 로 시작). 규칙은 rules/schematic.md.
1) 전원 심볼은 레일 끝 세로 부품(커패시터·저항) 바로 위  2) 한 블록 안의 GND 심볼은 같은 높이
3) 글자가 글자·포트·부품·선과 겹치지 않게  4) 같은 줄로 보이는데 조금 어긋난 부품"""
def bb_text(t): x,y,s,z=t; return x,y-z*.2,x+sum(z*(1 if ord(c)>0x1100 else .52) for c in s),y+z*.9
def bb_port(p): n,x,y,sd=p; w=45+5*len(n); return (x-w,y-4.5,x,y+4.5) if sd=='L' else (x,y-4.5,x+w,y+4.5)   # 포트 높이와 핀 간격이 같은 10
def bb_comp(c):
    v=list(c.pins.values()); xs=[q[0] for q in v]; ys=[q[1] for q in v]; m=0 if len(v)>2 else 6; return min(xs)+(10 if m==0 else -m),min(ys)+(0 if m==0 else -m),max(xs)-(10 if m==0 else -m),max(ys)-(0 if m==0 else -m)
hit=lambda a,b,m=0:min(a[2],b[2])-max(a[0],b[0])>m and min(a[3],b[3])-max(a[1],b[1])>m
def check(pages):
    o=[]
    for pg in pages:
        S=[(a,b) for P,_ in pg.w for a,b in zip(P,P[1:])]; two={v[:2]:c for c in pg.c if len(c.pins)==2 for v in c.pins.values()}; allp={v[:2] for c in pg.c for v in c.pins.values()}
        vert=lambda c:len({v[0] for v in c.pins.values()})==1
        for t,net,x,y,r in pg.f:
            if t!='Power' or r: continue
            q=(x,y); e=[b if a==q else a for a,b in S if q in(a,b)]; seen={q}
            while e and e[0][0]==x and q not in allp:
                q=e[0]; seen.add(q); e=[b if a==q else a for a,b in S if q in(a,b) and (b if a==q else a) not in seen]
                e.sort(key=lambda z:z[0]!=x)
            if q in allp or not e: continue      # 바로 아래가 핀이면 좋다
            todo=[q]; got={q}; ends=[]           # 옆으로 꺾였다면 그 레일에 세로 부품이 있는지 본다
            while todo:
                z=todo.pop()
                if z in two and vert(two[z]) and max(v[1] for v in two[z].pins.values())==z[1]: ends.append((two[z].ref,z[0]))
                for a,b in S:
                    for u,v in((a,b),(b,a)):
                        if u==z and v not in got and v[1]==z[1]: got.add(v); todo.append(v)
            if ends: o.append((pg.name,'전원 심볼이 부품과 열이 다름',net,(x,y),'맞출 곳',ends[:3]))
        G=[(x,y) for t,n,x,y,r in pg.f if t=='Ground' and not r]
        for i,(x,y) in enumerate(G):
            for x2,y2 in G[i+1:]:
                if abs(x-x2)<=160 and 0<abs(y-y2)<45: o.append((pg.name,'GND 높이가 다름',(x,y),(x2,y2)))
        for i,t in enumerate(pg.t):
            b=bb_text(t)
            for u in pg.t[i+1:]:
                if hit(b,bb_text(u)): o.append((pg.name,'글자-글자 겹침',t[2],u[2]))
            for p in pg.p:
                if hit(b,bb_port(p),1): o.append((pg.name,'글자-포트 겹침',t[2],p[0]))
            for c in pg.c:
                if hit(b,bb_comp(c),1): o.append((pg.name,'글자-부품 겹침',t[2],c.ref))
            for a,e in S:
                if hit(b,(min(a[0],e[0])-.5,min(a[1],e[1])-.5,max(a[0],e[0])+.5,max(a[1],e[1])+.5)): o.append((pg.name,'글자-선 겹침',t[2],a,e)); break
        for i,p in enumerate(pg.p):
            for u in pg.p[i+1:]:
                if hit(bb_port(p),bb_port(u)): o.append((pg.name,'포트-포트 겹침',p[0],u[0],p[1:3]))
        C=[c for c in pg.c if len(c.pins)==2 and vert(c)]
        for i,c in enumerate(C):
            for d in C[i+1:]:
                p,q=([v[1] for v in z.pins.values()] for z in(c,d)); e=abs(max(p)-max(q)),abs(sum(p)-sum(q))/2   # 위쪽 핀이나 가운데 중 하나는 맞아야 한다(심볼 길이는 부품마다 다르다)
                if 0<min(e)<10 and abs(c.x-d.x)<200: o.append((pg.name,'부품 줄이 조금 어긋남',c.ref,d.ref,e))
    return o
