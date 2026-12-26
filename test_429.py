"""test_429.py : no request leaves the machine. The archive is replaced by a list of answers; time does not really pass."""
import os,tempfile,io,urllib.error,email.message
d=tempfile.mkdtemp()+'/'; os.environ['HP_LOCK']=d+'l'; os.environ['HP_POLITE']=d+'p.json'; import polite
now=[1e9]; polite.time.time=lambda:now[0]; slept=[]; polite.time.sleep=lambda s:(slept.append(round(s)),now.__setitem__(0,now[0]+s)); sent=[]
def answer(L):
    it=iter(L)
    def f(q,timeout=0):
        x=next(it); sent.append(now[0])
        if isinstance(x,tuple): h=email.message.Message(); x[1] and h.__setitem__('Retry-After',str(x[1])); raise urllib.error.HTTPError('https://a/b?x',x[0],'',h,None)
        return io.BytesIO(x)
    polite.urllib.request.urlopen=f
Q='https://a/b?x=1'; answer([b'ok']); assert polite.get(Q,1)==b'ok' and not slept
answer([(429,None),(429,None),(429,600),b'ok']); assert polite.get(Q,1)==b'ok' and slept==[60,120,600]; print('three 429 (last one asks for 600 s): waits',slept,'then goes on')
slept.clear(); answer([(429,None),b'ok']); polite.get(Q,1); assert slept==[60]; print('after a good answer the count starts again: waits',slept)
slept.clear(); sent.clear(); answer([(429,None)]*20)
try: polite.get(Q,1); raise SystemExit('WRONG')
except polite.Busy: print('six in a row: stopped after',len(sent),'requests, waits',slept)
try: polite.get(Q,1); raise SystemExit('WRONG')
except polite.Busy: assert len(sent)==6; print('another worker asks right away: refused without a request')
now[0]+=86401; answer([b'ok']); assert polite.get(Q,1)==b'ok'; print('a day later: works again')
answer([(404,None)])
try: polite.get(Q,1); raise SystemExit('WRONG')
except urllib.error.HTTPError as e: print('404 goes to the caller:',e.code)
print(open(d+'archive_429.log').read().strip().splitlines()[2]); print('ALL OK')
