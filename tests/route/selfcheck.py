"""채점기 확인: 실제 배선(정답)을 넣으면 남는 신호가 0 이어야 한다. python3 tests/route/selfcheck.py <보드의 tools 폴더> <이름>"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); D,NAME=os.path.abspath(sys.argv[1]),sys.argv[2]; sys.path.insert(0,HERE); from judge import judge; K=os.path.dirname(os.path.dirname(HERE))
import subprocess,tempfile,shutil
c=json.load(open(f'{HERE}/cases/{NAME}.json')); W=tempfile.mkdtemp(); os.makedirs(W+'/build'); shutil.copytree(K+'/tools/easyeda/route',W+'/route'); shutil.copy(K+'/tools/easyeda/board.py',W)
json.dump(c['board'],open(W+'/board.json','w')); json.dump(c['route_board'],open(W+'/build/route_board.json','w')); sys.path[:0]=[W,W+'/route']; import rt
b=json.load(open(D+'/build/route_board.json')); X,Y=rt.X,rt.Y; n=set(c['nets'])
s=[[t['net'],t['layer'],X(t['x1']),Y(t['y1']),X(t['x2']),Y(t['y2']),t['w']*.0254] for t in b['tracks'] if t['net'] in n]; v=[[t['net'],X(t['x']),Y(t['y']),t['h']*.0254,t['d']*.0254] for t in b['vias'] if t['net'] in n]
o,q=judge(rt.load(),n,c['fixed']['segs']+s,c['fixed']['vias']+v); print(NAME,'신호',len(n),'끊김',sorted(o),'간격',sorted(q)); shutil.rmtree(W)
