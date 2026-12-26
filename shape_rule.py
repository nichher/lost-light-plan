"""shape_rule.py : WAY C. Does a spot look like one more star of its own plate? A program decides, no viewer. Frozen before the practice.
For every plate the search measures up to 250 ordinary stars, each against its 8 neighbour stars (likestar.py): how far do real stars of THIS plate differ from their neighbours? A spot is measured the same way.
  'no'       if one of its five numbers (always the upper side only) lies above the limit of the plate, or if its light is narrower than LOW x that of its neighbours (width only), or it cannot be measured.
             Limit for a number = its value at rank (1 - TOP) x (n + 1) among the n stars of the plate, smallest first, straight line between two ranks. So a new star is above it with a chance of TOP on average, whatever n is
  'abstain'  fewer than 4 measurable neighbours, or fewer than NCAL measured stars on the plate. Counts as not passed
  'yes'      else. A match passes if BOTH its spots get 'yes'.
Only real stars set the limits. The shape has an upper limit only: a short flash has no trail and may be rounder and narrower than a star. That is said here, not learned from planted flashes. LOW only removes grains of a pixel or two."""
import numpy as np,likestar
TOP,LOW,NCAL,NSTAR,NTEST=.015,.15,100,250,60
def ready(v): return [x for x in v if x is not None and np.isfinite(x[0]).all()]
def decide(z,cal):
    """z: likestar.against(spot, neighbours); cal: the same for the ordinary stars of the plate"""
    C=ready(cal)
    if z is None or len(C)<NCAL: return 'abstain'
    if not np.isfinite(z[0]).all() or not z[1]>=LOW: return 'no'
    S=np.sort(np.array([c[0] for c in C]),0); r=(1-TOP)*(len(S)+1)-1; k=int(r); lim=S[k]+(r-k)*(S[min(k+1,len(S)-1)]-S[k]); return 'yes' if (z[0]<=lim).all() else 'no'
def judge(spot,neighbours,cal): return decide(likestar.against(spot,neighbours),cal)
