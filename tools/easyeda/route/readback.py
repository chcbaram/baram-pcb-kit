"""EasyEDA 에서 내보낸 build/route_board.json 의 선·비아를 build/routes_board.json(mm)으로. check.py, poured.py 의 입력"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
d=json.load(open(rt.B+'route_board.json')); X,Y=rt.X,rt.Y
def size(h,d): h,d=h*.0254,d*.0254; return next(([a,b] for a,b in((.2,.45),(.3,.6)) if abs(h-a)<.006 and abs(d-b)<.006),[round(h,3),round(d,3)])   # API 는 0.1 mil 로 반올림해 준다(0.2 -> 0.198). 그대로 다시 만들면 구멍 규칙에 걸린다
json.dump(dict(segs=[[t['net'],t['layer'],X(t['x1']),Y(t['y1']),X(t['x2']),Y(t['y2']),round(t['w']*.0254,4)] for t in d['tracks']],vias=[[v['net'],X(v['x']),Y(v['y']),*size(v['h'],v['d'])] for v in d['vias']]),open(rt.B+'routes_board.json','w'))
