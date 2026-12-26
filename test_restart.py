"""test_restart.py : a killed search leaves half-written files; the next start must not read them. An invented pair, no network: half-written star tables and a half-written result lie in the folder; the search is started with an invented one(r) that fails if any of them is still there or readable"""
import os,sys,tempfile,shutil,subprocess
D=tempfile.mkdtemp(dir='/dev/shm')+'/'
try:
    for d in('res','plates','src','refit','k'): os.makedirs(D+d)
    shutil.copy('saved_llw3/ngc_s.csv',D); os.chmod(D+'k',0o700); open(D+'l.csv','w').write('name,A,B,obs\nI1,zz00001,zz00002,801\n')
    for f in('src/zz00001.npz','src/zz00001_p.npz','src/zz00002.npz','res/I1.bin.tmp77'): open(D+f,'wb').write(b'PK\x03\x04 half')
    s=open('search.py').read(); i=s.index("if __name__=='__main__':"); s=s[:i]+"def one(r):\n    assert not os.listdir(H+'src'),'a half-written star table is still there'\n    assert not os.path.exists(H+'res/I1.bin'); seal.put('done',H+'res/I1.bin',KR)\n"+s[i:]; open(D+'s.py','w').write(s)
    r=subprocess.run([sys.executable,'-B','-c',"import sys; sys.path.insert(0,'.'); sys.argv=['search.py',sys.argv[1],'0','1']; exec(compile(open(sys.argv[1][:-5]+'s.py').read(),'search','exec'),dict(__name__='__main__',__file__='search.py'))",D+'l.csv'],capture_output=True,text=True,env={**os.environ,'HP_HOME':D,'HP_KEYS':D+'k','HP_KEEP':'1'})
    print(r.stdout.strip(),r.stderr[-300:]); assert os.path.exists(D+'res/I1.bin') and not os.path.exists(D+'failed.txt'); print('half-written files were thrown away before the pair started. ALL OK')
finally: shutil.rmtree(D)
