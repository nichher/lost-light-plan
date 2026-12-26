"""twins.py : one real object on several pairs counts once"""
import numpy as np
def same_object(S,day=3.,arc=30.):
    """S: [(pair, jd, pixel factor, places of its Never matches)] in search order. Survivors of different pairs at one place (30 arcsec x the larger factor) and at most 3 days apart are one object: on nights further apart each pair already asks the other one ('seen on another night'). Returns the pairs that hold nothing but objects counted before; they do not count for 'found', but stay in the limit"""
    kept,out=[],set()
    for n,jd,q,U in S:
        new=[u for u in U if not any(abs(jd-j)<=day and np.linalg.norm(np.asarray(u)-v)*206264.806<=arc*max(q,p) for j,p,v in kept)]; kept+=[(jd,q,np.asarray(u)) for u in new]
        if U and not new: out.add(n)
    return out
