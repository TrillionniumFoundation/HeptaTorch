"""Preserve the whole completed read-only source/ABI bootstrap for the new image."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
OLD=Path('/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151/family-proof/repository/tools/current_runtime/resource_frame_domain_sub3398_r153_v1/evidence/H-source-coverage-v1/bootstrap.py')
OUT=REPO/'tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/evidence/H-source-coverage-v1'
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    old_raw=OLD.read_bytes();need(pin(old_raw)==dict(bytes=71425,sha256='d1e255d4193fcf69f1ed0a8289858ae059ca4dded6f0d7581341e72a1a6b419b'),'entire completed original read-only bootstrap')
    old=old_raw.decode();tree=ast.parse(old)
    specnode=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SPECS' for t in n.targets))
    specs=[]
    for name,wanted in [
      ('tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source_static_basis.py',dict(bytes=19365,sha256='8e0a063b5de07c427a537d920da4d96eea034ec40de550d5872757b7fb688eda')),
      ('tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source.py',dict(bytes=13023,sha256='7936e26ee2976bb5471a885536a93916bc4273db1e5c207ab9553ffe03a42aa4')),
      ('tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/abi_binding.py',dict(bytes=7736,sha256='aaeb4f5e1e9343268c9f7915f70dcb623cf05880e21bdc3dfe5d1906f82d5be1')),
      ('tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/inspect_actual_abi.py',dict(bytes=18900,sha256='b5b7cbf7b1a2fbf936ac3f91454e379a0d0fd47101e30825b1e94982d29bf730'))]:
        raw=(REPO/name).read_bytes();need(pin(raw)==wanted,'whole actual new source module');specs.append(dict(path=name,content=raw.decode(),pin=wanted))
    spec_before=ast.get_source_segment(old,specnode)
    spec_after='SPECS=json.loads('+repr(json.dumps(specs,separators=(',',':')))+')'
    edits=[(spec_before,spec_after),
      ('/data/heptatorch-family-source-sub3398-r153-v1','/data/heptatorch-family-source-sub3398-shared-r153-v1'),
      ('/data/heptatorch-ng6-sub3398-h-cold-r152-v1/paired/native-first','/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2/paired/native-first'),
      ('path=REPO/"tools/current_runtime/resource_frame_domain_sub3398_r153_v1/family_source.py"','path=REPO/"tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source.py"'),
      ('"actual_sub3398_family_coverage"','"actual_sub3398_shared_family_coverage"'),
      ('coverage["source_sha256"]=="4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc"','coverage["source_sha256"]=="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"'),
      ('coverage["native_sha256"]=="49e451ca168e5ef12661eafbf95735f7925fb349ca7d13b77fb0bf6150e0a0f6"','coverage["native_sha256"]=="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"'),
      ('heptatorch.sub3398-family-source-coverage-actual.r153.v1','heptatorch.shared-sub3398-family-source-coverage-actual.r153.v1'),
      ('PASS_ACTUAL_SUB3398_CONDITIONAL_FAMILY_SOURCE_AND_ABI','PASS_ACTUAL_SHARED_SUB3398_CONDITIONAL_FAMILY_SOURCE_AND_ABI')]
    current=old;rows=[]
    for before,after in edits:
        need(before!=after and current.count(before)==1,'unique bootstrap substitution '+before[:60]);current=current.replace(before,after,1);rows.append(dict(before=before,after=after,count=1))
    restored=current
    for row in reversed(rows):
        need(restored.count(row['after'])==1,'unique full bootstrap inverse');restored=restored.replace(row['after'],row['before'],1)
    need(restored==old,'every original read-only bootstrap byte restored');compile(current,'actual-source-bootstrap','exec')
    request=dict(host='desktop',executable='/usr/bin/python3.12',args=['-I','-S','-B','-c',current],cwd='/data',cols=200,rows=30,idempotency_key='heptatorch-sub3398-shared-family-source-coverage-readonly-r153-v1')
    values={'bootstrap.py':current.encode(),'request.json':encoded(request),'whole-bootstrap-inverse.json':encoded(dict(schema='heptatorch.shared-sub3398-readonly-bootstrap-inverse.r153.v1',original=pin(old_raw),effective=pin(current.encode()),original_text=old,edits=rows,whole_inverse_exact=True,all_original_source_checks_and_scope_guards_unchanged=True))}
    OUT.mkdir(parents=True,exist_ok=False)
    for name,raw in values.items():
        with (OUT/name).open('xb') as f:f.write(raw)
        need((OUT/name).read_bytes()==raw,'whole frozen request readback')
    print(json.dumps(dict(status='PASS_COMPLETE_READONLY_BOOTSTRAP_AND_REQUEST_INVERSE',files={k:pin(v) for k,v in values.items()})))
if __name__=='__main__':main()
