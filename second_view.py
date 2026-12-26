"""second_view.py : were the viewers kinder in the second viewing (hidden flashes) than in the first (real matches)? Fixed on 25 December, before any viewing.
The same spots of chance matches are judged twice: in the main viewing and, turned anew and under new names, in the second one. They are drawn without looking at any answer. For each viewer v, over the repeated spots that were shown once in each list:
   k(v) = (yes in the second viewing) / (yes in the main viewing);   KIND = max(1, k(one)) x max(1, k(two))
A flash or a match passes only if both say yes, so the two factors are multiplied. A viewer who was stricter the second time gives 1: nothing is corrected in our favour, and he does not make up for the other one.
   KIND = 1: nothing. KIND up to 1.5: X and X5 of all kinds are divided by it. KIND above 1.5: the second viewing cannot stand for the first one: NO LIMIT.
   Repeats: two spots for every matched spot of a copy, but at least 800 for each viewer if there are so many. Fewer than 400 in the comparison: the upper 95% end (one-sided) of each k(v) is used in its place. A viewer without any yes in the main viewing: no limit.
python3 second_view.py : how well 400 repeats measure it"""
import numpy as np
NEED,STOP,WANT=400,1.5,800
def one(a,b):
    """a, b: answers (True = yes) of one viewer to the same spots, main and second viewing -> k, error of ln k, number"""
    a,b=np.asarray(a,bool),np.asarray(b,bool); y1,y2=int(a.sum()),int(b.sum())
    if not y1: return np.inf,np.inf,len(a)
    e=float(np.sqrt((a!=b).sum()/(y1*max(y2,1)))); k=y2/y1
    return (float(k*np.exp(1.645*e)) if len(a)<NEED else float(k)),e,len(a)
def kind(first,second):
    """first, second: {spot: [(viewer, yes), ...]} -> KIND, details. KIND above STOP or infinite: no limit"""
    q={}
    for s in sorted(set(first)&set(second)):
        if len(first[s])==1 and len(second[s])==1: q.setdefault(first[s][0][0],([],[])); q[first[s][0][0]][0].append(first[s][0][1]); q[first[s][0][0]][1].append(second[s][0][1])
    d={v:one(*q.get(v,([],[]))) for v in 'fs'}; return float(np.prod([max(1.,d[v][0]) for v in 'fs'])),d
if __name__=='__main__':
    g=np.random.default_rng(25); P=(.27,.20); M=4000          # yes shares of the two rehearsal viewers (49 and 37 of 181 chance matches)
    for flip in(.05,.10,.20):
        for n in(100,200,400,800):
            o=[]
            for t in(1.,1.1,1.25,1.5,2.):          # true kindness, both viewers together
                K=[]
                for _ in range(M):
                    x=1.
                    for p in P:
                        a=g.random(n)<p; b=np.where(g.random(n)<min(flip/2/p,1),False,a); q=np.clip((p*t**.5-p*(1-min(flip/2/p,1)))/(1-p),0,1); b=b|(~a&(g.random(n)<q)); x*=max(1.,one(a,b)[0])
                    K.append(x)
                K=np.array(K); o.append(f'{t}: {np.median(K):.2f} ({np.percentile(K,5):.2f} to {np.percentile(K,95):.2f}), no limit {100*(K>STOP).mean():.0f}%')
            print(f'{flip:.0%} change their answer without a reason, {n} repeats a viewer | true kindness -> KIND: '+' | '.join(o),flush=True)
