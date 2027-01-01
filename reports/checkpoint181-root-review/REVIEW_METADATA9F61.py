#!/usr/bin/env python3
"""Read the complete parent/candidate packages and invert the address-only edit."""
import hashlib,json,re,time
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
OLD=ROOT/'precision/final96-on-c9a-complete113-v1/package'
NEW=ROOT/'precision/metadata-address-cache-v1/actual-package-v2/source/package'
E=NEW.parent/'evidence'
OUT=ROOT/'root-review-cp181'
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
UNIT='source82/tools/current_runtime/source/units/scan3920v1_24.hepta'
checks=[]
def need(value,label):
    if not value:raise AssertionError(label)
    checks.append(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
    s=p.stat();b=p.read_bytes();t=p.stat()
    need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole '+str(p.relative_to(ROOT)))
    return b
start=time.monotonic()
names=lambda p:{x.relative_to(p).as_posix() for x in p.rglob('*') if x.is_file()}
need(names(OLD)==names(NEW) and len(names(NEW))==113,'exact original and candidate 113-file inventories')
a={n:read(OLD/n) for n in sorted(names(OLD))}
b={n:read(NEW/n) for n in sorted(names(NEW))}
inv=json.loads(read(E/'COMPLETE_SOURCE_PROFILE_INVERSES.json'))
rel=inv['source_relation'];old_profile=json.loads(a['PROFILE.json']);new_profile=json.loads(b['PROFILE.json'])
manifest=old_profile['source_manifest']
need({n for n in a if a[n]!=b[n]}=={'PROFILE.json',manifest,RUNTIME,UNIT},'exact four changed files, other 109 byte-identical')
for label,name in [('unit',UNIT),('profile','PROFILE.json'),('manifest',manifest)]:
    need(inv[label]['full_before'].encode()==a[name],label+' complete inverse old endpoint')
    need(inv[label]['full_after'].encode()==b[name],label+' complete inverse new endpoint')
need(pin(a[RUNTIME])==rel['parent_runtime'],'whole af72 runtime identity')
need(pin(b[RUNTIME])==rel['new_runtime'],'whole 9f61 runtime identity')
before=rel['before_function'].encode();after=rel['after_function'].encode();helper=rel['new_helper'].encode()
need(a[RUNTIME].count(before)==1 and b[RUNTIME].count(after)==1,'unique complete edited function')
need(a[RUNTIME].replace(before,after)+helper==b[RUNTIME],'complete runtime forward relation')
need(b[RUNTIME][:-len(helper)].replace(after,before)==a[RUNTIME],'complete runtime inverse')
need(before.replace(rel['snapshot_before'].encode(),rel['snapshot_after'].encode())==after,'only existing snapshot block changed')
pattern=rb'^fn ([^(\n]+)\([^\n]*\n.*?^end\n'
def bodies(s):
    matches=list(re.finditer(pattern,s,re.M|re.S));result={m.group(1).decode():m.group(0) for m in matches}
    need(len(result)==len(matches),'unique complete runtime functions')
    return result
fa,fb=bodies(a[RUNTIME]),bodies(b[RUNTIME]);name='r56_sgd_rankn_shared_cached_permutation_v4';added='r56_sgd_rankn_guarded_metadata_address_v5'
need(len(fa)==4524 and len(fb)==4525,'complete function populations')
need(set(fb)-set(fa)=={added} and not set(fa)-set(fb),'one added function and no removed function')
need({n for n in fa if fa[n]!=fb[n]}=={name},'other 4523 complete function bodies unchanged')
need(all(fa[n].split(b'\n',1)[0]==fb[n].split(b'\n',1)[0] for n in fa),'all 4524 original function ABIs unchanged')
need(new_profile['original14_limits']==old_profile['original14_limits'] and len(new_profile['original14_limits'])==14,'all original 14 caps unchanged')
need(new_profile['source_counts']==dict(functions=4525,blocks=44599,instructions=210366,units_planned=64),'candidate original source counts')
need(not new_profile['runtime_qualified'] and not new_profile['full_pytorch_rewrite_complete'],'no inherited global qualification')
report=dict(schema='heptatorch.root.whole-metadata-address-cache-review.v1',status='PASS_COMPLETE113_AND_EXACT_SOURCE_INVERSE',checks=len(checks),check_names=checks,original_runtime=pin(a[RUNTIME]),candidate_runtime=pin(b[RUNTIME]),complete_files=113,unchanged_files=109,original_ABIs_preserved=4524,original_whole_bodies_preserved=4523,added_helpers=1,complete_source_profile_inverse=pin(read(E/'COMPLETE_SOURCE_PROFILE_INVERSES.json')),original14_limits=new_profile['original14_limits'],source_or_native_model_rerun=False,global_qualification_changed=False,elapsed_seconds=time.monotonic()-start,files=[dict(path=n,before=pin(a[n]),after=pin(b[n]),unchanged=a[n]==b[n]) for n in sorted(a)])
OUT.mkdir(exist_ok=True)
raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
with (OUT/'METADATA9F61_WHOLE_REVIEW.json').open('xb') as f:f.write(raw)
need((OUT/'METADATA9F61_WHOLE_REVIEW.json').read_bytes()==raw,'whole saved root review')
print(json.dumps(dict(status=report['status'],checks=report['checks'],report=pin(raw))))
