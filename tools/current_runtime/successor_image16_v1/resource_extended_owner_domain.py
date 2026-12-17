"""Append two complete observed domains to the unchanged original Owner audit.

The original resource Owner verifier and its original additional domain execute
first.  Every returned field is retained; the complete wrapper is independently
executed again by the existing full raw-Owner readback.
"""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
BASE='11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4'
PINS={
 'resource_r4_lookup_domain.py':'80e521a1e3656f7d1e7407d0ea294b8f9bf504dda277371d33aeb3c4a731fede',
 'resource_record_domain.py':'8a9906819d0396c29efd54615ca859cf683fe9e197c00588b710bac7d0de56da',
 'bounded_guard.py':'573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6',
 'fe_partition.py':'d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b',
}

def need(value,message):
    if not value:
        raise ValueError('complete additional original7 Owner domains: '+message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def source_paths():
    return [Path(__file__).resolve(),HERE/'resource_owner_domain.py',*[HERE/name for name in PINS]]

def configure(original, bind):
    base=bind(HERE/'resource_owner_domain.py',BASE)
    need(sha(base)==BASE and original.__file__==str(HERE/'resource_owner_domain.py'),
         'the whole separately loaded original source-domain implementation')
    checked=types.ModuleType('independent_original_resource_domain_fingerprint')
    checked.__file__=str(HERE/'resource_owner_domain.py')
    exec(compile(base,checked.__file__,'exec',dont_inherit=True,optimize=0),checked.__dict__)
    need(original.certify_owner_domain.__code__==checked.certify_owner_domain.__code__,
         'the actual loaded original certificate function remains the exact whole-source function')
    modules={};identities={}
    for path in source_paths():
        raw=bind(path)
        if path.name in PINS:
            need(sha(raw)==PINS[path.name],'whole fixed added source producer: '+path.name)
        identities[str(path)]=dict(bytes=len(raw),sha256=sha(raw))
        if path.name in ('resource_r4_lookup_domain.py','resource_record_domain.py'):
            mod=types.ModuleType('complete_observed_'+path.stem)
            mod.__file__=str(path);sys.modules[mod.__name__]=mod
            exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),mod.__dict__)
            need(bind(path)==raw,'entire added producer stable through loading')
            modules[path.name]=mod
    class Extended:
        def certify_owner_domain(self,snapshot):
            before=encoded(snapshot)
            cert=original.certify_owner_domain(snapshot)
            lookup=modules['resource_r4_lookup_domain.py'].certify_observed_owner_certificate(cert)
            records=modules['resource_record_domain.py'].certify_snapshot(snapshot)
            need(lookup['original_owner_full_sha256']==cert['original_owner_full_sha256']
                 and records['original_owner_full_sha256']==cert['original_owner_full_sha256']
                 and lookup['original_owner_bytes']==records['original_owner_bytes']==cert['original_owner_bytes'],
                 'both complete added domains name exactly the original raw Owner')
            need(encoded(snapshot)==before,'every complete original decoded field remains unchanged')
            need('actual_r4_lookup_domain' not in cert and 'actual_complete_hold_domain' not in cert,
                 'new explicitly named fields never overwrite an original certificate field')
            return dict(cert,actual_r4_lookup_domain=lookup,actual_complete_hold_domain=records)
    return Extended(),identities
