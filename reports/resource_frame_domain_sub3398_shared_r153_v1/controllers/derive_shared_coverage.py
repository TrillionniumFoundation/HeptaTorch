"""Bind the unchanged conditional source obligations to the exact shared fix."""
import hashlib,json,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
OLD=Path('/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151/family-proof/repository/tools/current_runtime/resource_frame_domain_sub3398_r153_v1')
OUT=REPO/'tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1'
BUILD=Path('/dev/shm/heptatorch-ng6-sub3398-shared-r153-cold-v2/native-first')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(raw,edits):
    old=raw.decode();new=old;rows=[]
    for before,after in edits:
        need(before!=after and new.count(before)==1,'unique exact conditional source substitution')
        new=new.replace(before,after,1);rows.append(dict(before=before,after=after,count=1))
    restored=new
    for row in reversed(rows):
        need(restored.count(row['after'])==1,'unique exact module inverse');restored=restored.replace(row['after'],row['before'],1)
    need(restored==old,'every complete original source and trace condition retained');compile(new,'new-conditional-coverage','exec')
    return new.encode(),dict(original=pin(raw),effective=pin(new.encode()),original_text=old,edits=rows,whole_inverse_exact=True,all_other_bytes_unchanged=True)
def main():
    review_raw=(ROOT/'review-v1/report.json').read_bytes()
    need(pin(review_raw)==dict(bytes=1709242,sha256='55f91a507748616f587431d055a90224522683c637ad026af589e193f6f58811'),'complete independent source and recorded failure review')
    review=json.loads(review_raw)
    need(review['source_review']['all_original_alias_and_primitive_write_sites_identical'] is True and review['source_review']['unchanged_complete_functions']==3397,'complete exact source transition reviewed')
    old_basis=(OLD/'family_source_static_basis.py').read_bytes();old_cover=(OLD/'family_source.py').read_bytes()
    need(pin(old_basis)==dict(bytes=19350,sha256='76e881b21d28fd7dc7755fe684b00e4654b2ecca0f68afcb15676b782ed0e4ba'),'complete previous static checker')
    need(pin(old_cover)==dict(bytes=12988,sha256='f3f3916b7013d767a9ab5c4db8556e6892fd6cd330d131a0ff71f05e123997fa'),'complete previous conditional checker')
    source_old='SOURCE = dict(bytes=11133259, sha256="4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc")'
    source_new='SOURCE = dict(bytes=11133315, sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")'
    basis,basis_inverse=derive(old_basis,[(source_old,source_new),('actual sub3398 Owner family field.','actual sub3398 shared-Version Owner family field.')])
    bp=pin(basis)
    cover,cover_inverse=derive(old_cover,[
      ('BASIS = dict(bytes=19350, sha256="76e881b21d28fd7dc7755fe684b00e4654b2ecca0f68afcb15676b782ed0e4ba")','BASIS = dict(bytes='+str(bp['bytes'])+', sha256="'+bp['sha256']+'")'),
      ('ABI = dict(bytes=7685, sha256="af9b94e5e525379ce89008d5e9f66113031b32eb4b6da90ec6aefb260a1c74ec")','ABI = dict(bytes=7736, sha256="aaeb4f5e1e9343268c9f7915f70dcb623cf05880e21bdc3dfe5d1906f82d5be1")'),
      (source_old,source_new),
      ('tools/current_runtime/resource_frame_domain_sub3398_r153_v1/family_source_static_basis.py','tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source_static_basis.py'),
      ('tools/current_runtime/family_entry_abi_sub3398_r153_v1/abi_binding.py','tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/abi_binding.py'),
      ('"complete_actual_sub3398_abi"','"complete_actual_sub3398_shared_abi"'),
      ('"PASS_COMPLETE_ACTUAL_SUB3398_ENTRY_ABI"','"PASS_COMPLETE_ACTUAL_SUB3398_SHARED_ENTRY_ABI"'),
      ('"heptatorch.resource-family-trace-source-coverage.sub3398.r153.v1"','"heptatorch.resource-family-trace-source-coverage.sub3398.shared.r153.v1"')])
    OUT.mkdir(parents=True,exist_ok=False)
    values={'family_source_static_basis.py':basis,'family_source.py':cover,'whole-static-basis-inverse.json':encoded(dict(schema='heptatorch.shared-sub3398-conditional-source-inverse.r153.v1',independent_review=pin(review_raw),**basis_inverse)),'whole-coverage-inverse.json':encoded(dict(schema='heptatorch.shared-sub3398-conditional-source-inverse.r153.v1',independent_review=pin(review_raw),**cover_inverse))}
    for name,raw in values.items():
        with (OUT/name).open('xb') as f:f.write(raw)
        need((OUT/name).read_bytes()==raw,'whole new source module readback')
    module=types.ModuleType('actual_shared_source_coverage');module.__file__=str(OUT/'family_source.py');exec(compile(cover,module.__file__,'exec'),module.__dict__)
    bound={}
    def bind(path):
        path=Path(path);a=path.stat();raw=path.read_bytes();b=path.stat();need(a==b,'complete stable actual input')
        need(str(path) not in bound or bound[str(path)]==pin(raw),'complete repeated input identity');bound[str(path)]=pin(raw);return raw
    result=module.verify(REPO,BUILD,bind)
    need(result['status']=='PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE' and result['source_sha256']=='8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d' and result['native_sha256']=='feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819','exact actual successor source/image')
    need(result['original_static_review']['actual_source_inventory']==review['source_review']['complete_alias_inventory'],'entire fresh actual census equals independent full source review')
    need(result['clone_and_resize_preserve_family'] is None and result['runtime_family_trace_required'] is True and result['no_intermediate_new_family_for_original_frames'] is False and result['static_global_indirect_address_proof_complete'] is False,'retain every conditional runtime/global boundary')
    for path,wanted in list(bound.items()):need(pin(bind(Path(path)))==wanted,'all complete actual source and image inputs reread')
    raw=(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    with (ROOT/'actual-local/source-coverage.json').open('xb') as f:f.write(raw)
    provenance=dict(schema='heptatorch.shared-sub3398-actual-local-source-coverage.r153.v1',status='PASS_LOCAL_ACTUAL_SHARED_SUB3398_SOURCE_AND_ABI',execution_host='local executor',source_coverage=pin(raw),complete_inputs=bound,complete_inputs_reread_equal=True,native_or_Torch_executed=False,actual_runtime_trace_executed=False,actual_new_native_numerical_result_qualified=False,global_static_proof_complete=False)
    with (ROOT/'actual-local/source-invocation.json').open('xb') as f:f.write(encoded(provenance))
    print(json.dumps(dict(status=provenance['status'],source_coverage=pin(raw),files={n:pin(v) for n,v in values.items()},complete_inputs=len(bound),actual_runtime_trace_executed=False,global_static_proof_complete=False)))
if __name__=='__main__':main()
