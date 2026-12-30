"""twins.py : one real object on several pairs counts once"""
import numpy as np
def _places(u):
    """the match's places on its two plates, as unit vectors; both, or refuse"""
    a=np.asarray(u,dtype=float)
    if a.ndim!=2 or len(a)!=2: raise ValueError('a match gives its place on each plate')
    return list(a)
def _times(jd):
    """the pair's two plate dates; both, or refuse"""
    if np.isscalar(jd) or len(jd)!=2: raise ValueError('a pair gives both plate dates')
    return list(jd)
def repeats(S,day=3.,arc=30.):
    """S: [(pair, jd, pixel factor, places of its Never matches)] in search order. jd is the mid-exposure Julian dates of the pair's two plates; each match gives its place on each plate. One date or one place alone is refused, so what runs is what the rules say. A match is a repeat if any one of its places lies within 30 arcsec x the larger pixel factor of the two pairs of any one place of any Never match of an earlier pair, repeats included, so repeats chain (A day 0, B day 2 a repeat of A, C day 4 near B but more than 3 days from A: C is a repeat of B), and some plate of this pair is at most 3 days from some plate of that earlier pair. Both bounds count their edge: exactly 30 arcsec scaled, and exactly 3.0 days, still join. On nights further apart each pair already asks the other one ('seen on another night'). Matches of one pair never join each other. -> {(pair, number of the match in its list)} : every match that only repeats an object of an EARLIER pair. This is worked out once, before the step 'all nights', and never again: a repeat stays a repeat for good, also if the first pair leaves later"""
    earlier,out=[],set()
    for n,jd,q,U in S:
        _times(jd); [_places(u) for u in U]
        for i,u in enumerate(U):
            if any(min(abs(a-b) for a in _times(jd) for b in _times(j))<=day and min(np.linalg.norm(x-y)*206264.806 for x in _places(u) for y in _places(v))<=arc*max(q,p) for j,p,v in earlier): out.add((n,i))
        earlier+=[(jd,q,u) for u in U]
    return out
def same_object(S,day=3.,arc=30.):
    """the pairs that hold nothing but repeats; they do not count for 'found', but stay in the limit"""
    r=repeats(S,day,arc); return {n for n,_,_,U in S if len(U) and all((n,i) in r for i in range(len(U)))}
