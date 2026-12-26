"""sheet_b.py (DRAFT, way B) : one row = the spot and three ordinary stars of the same plate, all in the same view and stretch.
View: a square of +- 5 star radii (middle half-brightness radius of the 8 stars), at most the 61 pixels of the cut-out, drawn at 160 x 160: a coarse scan gets the same treatment as a fine one. Stretch: background and grain from the border of each picture; white = the middle peak of the stars or, if higher, its own.
Fewer than 3 neighbours: the places stay empty; the viewer still has to say yes or no. Turned and mirrored at random, the same way for all four pictures of a row (the trails of the stars then still point the same way)."""
import numpy as np; from PIL import Image; import likestar as K
def view(a,half,t,flip):
    a=np.asarray(a,float); b=np.r_[a[:4].ravel(),a[-4:].ravel()]; sky=np.median(b); pk=np.percentile(a[24:37,24:37],97)-sky; g=np.clip((a-sky+.15*pk)/(1.15*pk+1e-9)*255,0,255)[30-half:31+half,30-half:31+half]; g=np.rot90(g,t); g=g[::-1] if flip else g; return Image.fromarray(g.astype(np.uint8)).resize((160,160),Image.BICUBIC)
def row(spot,stars,rng):
    w=[K.radius(s) for s in stars]; w=np.nanmedian(w) if len(w) else 3.; half=int(np.clip(round(5*w),12,30)); t,f=int(rng.integers(4)),bool(rng.integers(2)); im=Image.new('L',(4*166+8,166),0); [im.paste(view(a,half,t,f),(k*166+(8 if k else 0),3)) for k,a in enumerate([spot,*stars[:3]])]; return im
