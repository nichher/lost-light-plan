"""twins.py : one real object on several pairs counts once"""
import numpy as np
def repeats(S,day=3.,arc=30.):
    """S: [(pair, jd, pixel factor, places of its Never matches)] in search order. Matches of different pairs at one place (30 arcsec x the larger factor) and at most 3 days apart are one object: on nights further apart each pair already asks the other one ('seen on another night'). -> {(pair, number of the match in its list)} : every match that only repeats an object of an EARLIER pair. This is worked out once, before the step 'all nights', and never again: a repeat stays a repeat for good, also if the first pair leaves later"""
    kept,out=[],set()
    for n,jd,q,U in S:
        new=[]
        for i,u in enumerate(U):
            if any(abs(jd-j)<=day and np.linalg.norm(np.asarray(u)-v)*206264.806<=arc*max(q,p) for j,p,v in kept): out.add((n,i))
            else: new.append((jd,q,np.asarray(u)))
        kept+=new
    return out
def same_object(S,day=3.,arc=30.):
    """the pairs that hold nothing but repeats; they do not count for 'found', but stay in the limit"""
    r=repeats(S,day,arc); return {n for n,_,_,U in S if len(U) and all((n,i) in r for i in range(len(U)))}
