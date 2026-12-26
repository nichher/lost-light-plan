"""halves_test.py LIST.csv : can the two pictures of one pair still be matched to each other? For every true match (any label) of the practice pairs: rank of the right partner among the second halves of all, by the best
correlation over the 8 turns and mirrors, for the whole cut-out and for the part the viewer sees."""
import sys; sys.argv=[sys.argv[0],sys.argv[1],'none']
exec(open('later.py').read().split("if step=='nights':")[0])
P=[]
for r in done:
    R=result(r.name)
    for a,b,l in R['real']: P.append((plate(r.A)['img'][a],plate(r.B)['img'][b]))
D=lambda a:[np.rot90(m,k) for m in(a,a[::-1]) for k in range(4)]
for lab,f in(('whole cut-out',lambda a:np.clip(a-np.median(a),0,np.percentile(a-np.median(a),99.5)).astype(float)),('shown part',lambda a:view_of(a))):
    A=[f(a) for a,_ in P]; B=[f(b) for _,b in P]; n=len(P); C=np.array([[max(np.corrcoef(a.ravel(),x.ravel())[0,1] for x in D(b)) for b in B] for a in A]); rk=np.array([(C[i]>C[i,i]).sum() for i in range(n)]); print(lab,n,'pairs; right partner ranked first:',(rk==0).sum(),'(by luck 1.0); middle rank share',round(float(np.median(rk)/(n-1)),2),'(0.5 = no information)')
