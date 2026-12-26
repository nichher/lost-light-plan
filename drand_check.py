"""drand_check.py ROUND FILE.json : is this copy of a drand quicknet round signed by the network? Needs py_ecc 8.0.0 (pip install --target FOLDER py_ecc==8.0.0; PYTHONPATH=FOLDER). Scheme bls-unchained-g1-rfc9380:
signature on G1 of SHA-256(round number, 8 bytes, big end first), checked with the public key of the network below. A wrong key, number or signature gives False."""
import sys,json,hashlib
CHAIN='52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971'
KEY='83cf0f2896adee7eb8b5f01fcad3912212c437e0073e911fb90022d3e760183c8c4b450b6a0a6c3ac6a5776a2d1064510d1fec758c921cc22b0e17e63aaf4bcb5ed66304de9cf809bd274ca73bab4af5a6e9c76a4bc09e76eae8991ef5ece45a'
DST=b'BLS_SIG_BLS12381G1_XMD:SHA-256_SSWU_RO_NUL_'
def signed(n,sig,key=KEY):
    from py_ecc.bls.hash_to_curve import hash_to_G1
    from py_ecc.bls.point_compression import decompress_G1,decompress_G2
    from py_ecc.optimized_bls12_381 import pairing,G2,is_inf,curve_order,multiply
    try:
        if len(bytes.fromhex(sig))!=48: return False
        s=decompress_G1(int(sig,16)); b=bytes.fromhex(key); pk=decompress_G2((int.from_bytes(b[:48],'big'),int.from_bytes(b[48:],'big')))
        if is_inf(s) or not is_inf(multiply(s,curve_order)): return False
        return pairing(G2,s)==pairing(pk,hash_to_G1(hashlib.sha256(int(n).to_bytes(8,'big')).digest(),DST,hashlib.sha256))
    except (ValueError,AssertionError): return False
def value(f,n,check=signed):
    """32 random bytes of round n from a saved copy, or None if the copy is not valid"""
    try: x=json.load(open(f)); ok=int(x['round'])==n and isinstance(x['signature'],str) and hashlib.sha256(bytes.fromhex(x['signature'])).hexdigest()==x['randomness'].lower()
    except Exception: return None
    return bytes.fromhex(x['randomness']) if ok and check(n,x['signature'].lower()) else None
if __name__=='__main__': v=value(sys.argv[2],int(sys.argv[1])); print('VALID '+v.hex() if v else 'NOT VALID'); sys.exit(v is None)
