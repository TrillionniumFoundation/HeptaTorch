"""Reverse the new scalar stages before verifying the frozen float contract."""
import hashlib,pathlib
EXPECTED = {"TRANSFORM.py":{"bytes":1847,"sha256":"9d0e69bcd91b8afa936baed7b4365f1f469daa5ad7820e345c0245ecf81bb8c9"},"INDEPENDENT_VERIFIER.py":{"bytes":3700,"sha256":"306beb8051f547453b6bc7eb4952a8d6b264560b53105dba3071b014dbebb598"},"DEFERRED_TRANSFORM.py":{"bytes":6226,"sha256":"edf21e8b5fd822197198511e89c3d504e043ad065ab11d7e7d9cacdfade9c092"},"DEFERRED_VERIFIER.py":{"bytes":9932,"sha256":"2a52bdc3c8aa926541f30383fce6f7b2e5d743b498cfe887800d6cdf66dbcf31"}}
def legacy_float_source(raw,package):
    root=pathlib.Path(package)/"code";modules={}
    for name,e in EXPECTED.items():
        b=(root/name).read_bytes()
        if len(b)!=e["bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]:raise ValueError("fixed scalar transform/verifier "+name)
        ns={};exec(compile(b,str(root/name),"exec"),ns);modules[name]=ns
    old_complex=modules["DEFERRED_TRANSFORM.py"]["inverse"](raw)
    if modules["DEFERRED_TRANSFORM.py"]["transform"](old_complex)!=raw:raise ValueError("whole deferred forward")
    deferred=modules["DEFERRED_VERIFIER.py"]["verify"](old_complex,raw)
    old_float=modules["TRANSFORM.py"]["inverse"](old_complex)
    if modules["TRANSFORM.py"]["transform"](old_float)!=old_complex:raise ValueError("whole complex forward")
    complex_facts=modules["INDEPENDENT_VERIFIER.py"]["verify"](old_float,old_complex)
    return old_float,dict(deferred=deferred,complex=complex_facts,all_other_current_methods_retained=True)
