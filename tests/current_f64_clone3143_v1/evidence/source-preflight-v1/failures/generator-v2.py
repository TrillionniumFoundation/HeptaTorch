import ast,hashlib,json,pathlib
BASE=pathlib.Path('/tmp/HeptaTorch-current-clone3143-gate-source-v1')
ROOT=BASE/'repository'
HERE=ROOT/'tests/current_f64_clone3143_v1'
HERE.mkdir(parents=True,exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def raw(path):return (ROOT/path).read_bytes()
def save(path,data):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(data)
def apply(data,edits):
 text=data.decode()
 for a,b,n in edits:
  assert text.count(a)==n and b not in text,(a,text.count(a),n)
  text=text.replace(a,b)
 back=text
 for a,b,n in reversed(edits):
  assert back.count(b)==n,(b,back.count(b),n)
  back=back.replace(b,a)
 assert back.encode()==data
 return text,dict(original=pin(data),effective=pin(text.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def wrapper(path,basis,edits,label):
 data=raw(basis);text,proof=apply(data,edits)
 pre='''"""%s"""
import hashlib as _hashlib
import json as _json
from pathlib import Path as _Path
import derive as _derive
_ROOT=_Path(__file__).resolve().parents[2]
_ORIGINAL=_ROOT/%r
_raw=_ORIGINAL.read_bytes()
if _derive.pin(_raw)!=%r:raise ValueError("entire frozen original source")
_edits=_json.loads(%r)
_effective,_proof=_derive.apply(_raw,_edits,%r)
if _derive.pin(_effective.encode())!=%r or _ORIGINAL.read_bytes()!=_raw:raise ValueError("whole source before/after and full inverse")
%s=_proof
exec(compile(_effective,str(_ORIGINAL)+":current3143-whole-inverse","exec",dont_inherit=True,optimize=0),globals())
'''%(label,basis,pin(data),json.dumps(edits,separators=(',',':')),label,pin(text.encode()),'BINDING_DERIVATION' if path=='binding.py' else 'SOURCE_DERIVATION')
 save('tests/current_f64_clone3143_v1/'+path,pre.encode())
 return proof,text

# Restore every Git byte, including exact final LF, in the isolated source tree.
for row in json.loads((BASE/'composition-originals.json').read_bytes()):
 data=row['content'].encode();assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==row['blob']
 p=ROOT/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==data
 else:p.write_bytes(data)

SOURCE='7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c'
PARENT='bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d'
OLDP='16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5'
COMP='tools/current_runtime/current_f64_clone_chain_v1/'
OWN=['binding.py','paired_readback.py','derive.py','observe_build.py','adapter.py','single.py','chain.py','source-lock.json','execution-lock.json','derivations.json','check.py']
proofs={}
edits=[
 ('Explicit whole3131 five-source composition','Explicit whole3143 six-source composition',1),
 ('SOURCE="'+PARENT+'"','SOURCE="'+SOURCE+'"',1),
 ('PARENT="'+OLDP+'"','PARENT="'+PARENT+'"',1),
 ('tools/current_runtime/unified3131_saved_sgd_v1/compose.py',COMP+'compose.py',1),
 ('"parent-source","chain-parent"','"parent-source","parent3125","chain-parent"',1),
 ('heptatorch.unified3131.sgd-saved.source-lock.v1','heptatorch.current3143.complete-clone.source-lock.v1',1),
 ('bytes=10248806','bytes=10291637',2),
 ('all153 original whole composition sources','every fixed complete composition producer',1),
 ('% (i,path.name):path','% (i,path.name):str(path)',0),
]
edits=edits[:-1]+[
 ('%(i,path.name):path','%(i,path.name):str(path)',1),
 ('report["functions"]==3131','report["functions"]==3143',1),
 ('functions=3131','functions=3143',1),
 ('sgd_saved_whole3131_composition','clone_current_whole3143_composition',1),
 ('composer.compose(parent_source,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)','composer.compose(parent_source,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)',1),
 ('ACTUAL_AGGREGATE=args.aggregate,CHAIN_PARENT=args.chain_parent','ACTUAL_AGGREGATE=args.aggregate,PARENT3125=args.parent3125,CHAIN_PARENT=args.chain_parent',1),
 ('explicit-five-complete-sources','explicit-six-complete-sources',1),
 ('heptatorch.unified3131.sgd-saved.observed-paired-cold.v1','heptatorch.current3143.complete-clone.observed-paired-cold.v1',1),
 ('first["functions"]==3131','first["functions"]==3143',1),
 ('complete_unified3131_paired_cold_admission','complete_current3143_paired_cold_admission',1),
 ('first["whole_original_cold_reader_inverse"]=inverse','first["whole_original_cold_reader_inverse"]=inverse\n first["whole_original_3131_binding_inverse"]=BINDING_DERIVATION',1),
 ('Actual3131 full five-input composition','Actual3143 full six-input composition',1),
]
proofs['binding'],_=wrapper('binding.py','tests/unified3131_sgd_saved_v1/binding.py',edits,'Entire3131 paired admission adapted to the actual3143 six-source image')
save('tests/current_f64_clone3143_v1/derive.py',raw('tests/unified3131_sgd_saved_v1/derive.py'))

# First execute the intact old wrapper as a non-main module; it proves its own
# full3125-reader inverse. Then derive the complete effective3131 reader.
paired_basis='tests/unified3131_sgd_saved_v1/paired_readback.py'
scope=dict(__name__='clone3143_original3131_pair_basis',__file__=str(HERE/'paired_readback.py'))
exec(compile(raw(paired_basis),str(ROOT/paired_basis),'exec'),scope)
before=scope['source'].encode()
assert pin(before)['sha256']=='ac0a06382385a74ab1d50024f315a074e50961419c34ab5aafbdfb7ff346cde7'
pair_edits=[
 ('"tools/current_runtime/unified3131_saved_sgd_v1/','"'+COMP,3),
 (PARENT,SOURCE,2),(OLDP,PARENT,2),
 ('"chain-parent", "saved-donor"','"parent3125", "chain-parent", "saved-donor"',1),
 ('args.seed_parent, args.chain_parent, args.base3112','args.seed_parent, args.parent3125, args.chain_parent, args.base3112',1),
 ('    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))\n    recovered = original_raw',
  '    middle = json.loads(binding.read(folder / "basis3131-inverse.json"))\n    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))\n    recovered = original_raw',1),
 ('        (proof, "basis-paired3125.py", "paired-build-derived.py")):',
  '        (middle, "basis-paired3125.py", "basis-paired3131.py"),\n        (proof, "basis-paired3131.py", "paired-build-derived.py")):',1),
 ('entire2806-to3125-to3131 paired builder bytes','entire2806-to3125-to3131-to3143 paired builder bytes',1),
 ('complete_pair_derivations = dict(original2806_to3125=prior, complete3125_to3131=proof)',
  'complete_pair_derivations = dict(original2806_to3125=prior, complete3125_to3131=middle, complete3131_to3143=proof)',1),
 ('heptatorch.unified3131.saved-sgd.paired-build.v1','heptatorch.current-f64-clone3143.paired-build.v1',1),
 ('PASS_UNIFIED3131_SAVED_SGD_PAIRED_COLD_BUILD_ONLY','PASS_CURRENT_F64_CLONE3143_PAIRED_COLD_BUILD_ONLY',1),
 ('report["functions"] == 3131','report["functions"] == 3143',1),
 ('heptatorch.current3125.ad48.complete-paired-cold-readback.v1','heptatorch.current3143.clone.complete-paired-cold-readback.v1',1),
]
after,pair_proof=apply(before,pair_edits);proofs['paired_reader']=pair_proof
pair_source='''"""Whole original paired reader and all three complete builder derivations."""
from pathlib import Path
import json
import derive
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/%r
raw=ORIGINAL.read_bytes()
derive.need(derive.pin(raw)==%r,"fixed entire3131 pair-reader wrapper")
prior=dict(__name__="current3143_complete_prior_pair_wrapper",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
original_effective=prior["source"].encode()
derive.need(derive.pin(original_effective)==%r,"complete actual3131 effective reader")
edits=json.loads(%r)
source,proof=derive.apply(original_effective,edits,"whole3131-to3143 paired reader and complete three-builder inverse")
derive.need(derive.pin(source.encode())==%r and ORIGINAL.read_bytes()==raw,"whole effective source and unchanged original")
DERIVATION=dict(complete_prior_wrapper=derive.pin(raw),complete_prior_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)
scope=dict(__name__="current3143_whole_pair_reader",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(HERE/"effective-pair-reader.py"),"exec",dont_inherit=True,optimize=0),scope)
source_paths=scope["source_paths"]
paired_readback=scope["paired_readback"]
'''%(paired_basis,pin(raw(paired_basis)),pin(before),json.dumps(pair_edits,separators=(',',':')),pin(after.encode()))
save('tests/current_f64_clone3143_v1/paired_readback.py',pair_source.encode())
proofs['observe'],_=wrapper('observe_build.py','tests/unified3131_sgd_saved_v1/observe_build.py',[
 ('heptatorch.unified3131.sgd-saved.observed-paired-cold.v1','heptatorch.current3143.complete-clone.observed-paired-cold.v1',1)
],'Only freeze a profile after both entire actual3143 cold trees pass')
adapter_edits=[
 ('tests/common2778_native_v1/binding.py','tests/current_f64_clone3143_v1/binding.py',1),
 ('OWN = ("adapter.py", "single.py", "chain.py", "source-lock.json")','OWN = '+repr(tuple(OWN)),1),
 ('    value = importlib.util.module_from_spec(spec)\n    spec.loader.exec_module(value)',
  '    value = importlib.util.module_from_spec(spec)\n    sys.modules[name] = value\n    spec.loader.exec_module(value)',1),
 ('heptatorch.common2778.complete-clone-populations.binding-lock.v1','heptatorch.current3143.complete-clone.source-lock.v1',1),
 ('common2778','current3143',5),
]
proofs['adapter'],_=wrapper('adapter.py','tests/common2778_f64_clone_v1/adapter.py',adapter_edits,'Whole original2+12 clone gate with only complete3143 admission and source capture adaptation')
for name in ['single.py','chain.py']:save('tests/current_f64_clone3143_v1/'+name,raw('tests/common2778_f64_clone_v1/'+name))
old=json.loads(raw('tests/common2778_f64_clone_v1/source-lock.json'))
bases=['tests/unified3131_sgd_saved_v1/'+name for name in ['binding.py','paired_readback.py','derive.py','observe_build.py','source-lock.json','execution-lock.json']]
bases += ['tests/current_saved3125_ad48_v1/binding_patch.py']
bases += ['tests/common2778_f64_clone_v1/'+name for name in ['adapter.py','single.py','chain.py','source-lock.json']]
bases += list(old['complete_shared_binding_sources'])
basis_pins={path:pin(raw(path)) for path in sorted(set(bases))}
original=dict(old['complete_original_sources']);original.update(basis_pins)
composition={row['path']:pin(row['content'].encode()) for row in json.loads((BASE/'composition-originals.json').read_bytes()) if row['path'].startswith(COMP)}
lock=dict(schema='heptatorch.current3143.complete-clone.source-lock.v1',source=dict(bytes=10291637,sha256=SOURCE),
 parent=dict(bytes=10248806,sha256=PARENT),original_sources=original,complete_original_sources=old['complete_original_sources'],
 complete_shared_binding_sources=basis_pins,complete_composition_producers=composition,own_sources=OWN,
 original_single_cases=2,original_chain_cases=12,original_total_backward=42,original_total_allocated_prefix_rollbacks=150,
 full_build_observation_required=True,no_ELF_predicted=True,numerical_qualification_transferred=False)
save('tests/current_f64_clone3143_v1/source-lock.json',(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode())
save('tests/current_f64_clone3143_v1/execution-lock.json',(json.dumps(dict(schema='heptatorch.current3143.complete-clone.observed-paired-cold.v1',status='PENDING_COMPLETE_READER',source=dict(bytes=10291637,sha256=SOURCE),observed_by_complete_reader=False,numerical_qualification=False),sort_keys=True,indent=2)+'\n').encode())
save('tests/current_f64_clone3143_v1/derivations.json',(json.dumps(proofs,sort_keys=True,indent=2)+'\n').encode())
for p in HERE.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
print(json.dumps(dict(status='DRAFT_COMPLETE_WHOLE_SOURCE_TRANSFORMS_AND_COMPILE_PASS',sources=len(list(HERE.iterdir())),original_sources=len(original),complete_composition_producers=len(composition),no_native_or_Torch=True)))
