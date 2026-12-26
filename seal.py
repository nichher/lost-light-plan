"""Results and secrets are stored encrypted (AES-256-GCM) so that nobody reads them by accident. Keys lie in closed folders (chmod 700)."""
import os,io,json,pickle,zlib,hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
def key(folder,name):
    os.makedirs(folder,mode=0o700,exist_ok=True); os.chmod(folder,0o700); f=os.path.join(folder,name)
    if not os.path.exists(f):          # written whole under a name of its own first; the link never replaces a key and nobody can see a half-written one
        t=f+f'.{os.getpid()}.{os.urandom(4).hex()}'
        with os.fdopen(os.open(t,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as h: h.write(os.urandom(32)); h.flush(); os.fsync(h.fileno())
        try: os.link(t,f)
        except FileExistsError: pass
        os.remove(t)
    k=open(f,'rb').read(); assert len(k)==32; return k
def put(obj,path,k):
    n=os.urandom(12); b=n+AESGCM(k).encrypt(n,zlib.compress(pickle.dumps(obj,4),6),None); t=path+f'.tmp{os.getpid()}'
    with open(t,'wb') as h: h.write(b)
    os.replace(t,path); return hashlib.sha256(b).hexdigest()
def get(path,k): b=open(path,'rb').read(); return pickle.loads(zlib.decompress(AESGCM(k).decrypt(b[:12],b[12:],None)))
