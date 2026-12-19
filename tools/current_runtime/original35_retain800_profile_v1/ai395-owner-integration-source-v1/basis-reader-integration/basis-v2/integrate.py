"""Carry the already admitted full original readers into an isolated206 candidate."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
REL='tools/current_runtime/successor_admission'
NAMESPACE='tools/current_runtime/original35_retain800_profile_v1'
CONFIG='a8ace4d57f3277b681e05341b220428632bde8f355b6ff2ffb1fd3bb7f19ac4a'
READERS_LOCK='3d955de63f489aa740786665e4b504209736d75dcf9fc7f48f6a0560a38c52b0'
RUNTIME='9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a'
QUALIFICATION='d43bbcbd0064fb1fd0e76f0d56f6c59686949088b1392d798f01e88f53566dab'
BUILD='9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'

def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:stream.write(raw)
 path.chmod(0o644)
def module(path,raw,role):
 obj=types.ModuleType(role);obj.__file__=str(path);sys.modules[role]=obj
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),obj.__dict__)
 return obj
def facts(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),'whole regular source file')
 raw=path.read_bytes();t=path.lstat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable whole source bytes')
 return dict(**pin(raw),mode=stat.S_IMODE(s.st_mode))
def definitions(raw):
 return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def derive(raw,edits):
 original=raw;records=[]
 for label,before,after in edits:
  before=before.encode();after=after.encode();need(raw.count(before)==1,'one exact full forward edit: '+label)
  raw=raw.replace(before,after,1);records.append(dict(label=label,before=before.decode(),after=after.decode(),count=1))
 inverse=raw
 for edit in reversed(records):
  after=edit['after'].encode();need(inverse.count(after)==1,'one exact full inverse edit')
  inverse=inverse.replace(after,edit['before'].encode(),1)
 need(inverse==original,'every basis source byte restored in original order')
 return raw,dict(original_sha256=sha(original),derived_sha256=sha(raw),replacements=records)

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument('--basis-candidate',type=Path,required=True)
 ap.add_argument('--readers',type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True)
 args=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original unoptimized isolated source execution')
 basis=args.basis_candidate.resolve(strict=True);readers=args.readers.resolve(strict=True);out=args.output.absolute()
 need(not out.exists()and basis!=out,'new independent candidate only')
 basis_config=(basis/REL/'run-config.json').read_bytes();need(sha(basis_config)==CONFIG,'entire actual original206 configuration')
 oldcfg=json.loads(basis_config);need(oldcfg['derived_qualification_sha256']==QUALIFICATION and oldcfg['runtime_implementation_sha256']==RUNTIME,'unchanged original206 runtime and prior qualifier')
 need((basis/REL/'runtime.py').read_bytes()==(HERE/'basis-runtime.py').read_bytes()and sha((basis/REL/'runtime.py').read_bytes())==RUNTIME,'complete unchanged original runtime')
 reader_raw=(readers/'read_originals.py').read_bytes();need(sha(reader_raw)=='b518aede3d9c6027973664d609c619a8b56beca99f88fdb06320d01ecf03d59e','whole original13 source gate')
 reader=module(readers/'read_originals.py',reader_raw,'original35_reader_integration_original_source_gate')
 sources=reader.source_gate(READERS_LOCK)
 need(len(sources)==13,'all13 complete already admitted original reader sources')
 policy=json.loads(sources['reader-policy.json']);profile=policy['profile']
 need(profile['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'and profile['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'and profile['functions']==3632 and profile['units']==31,'same complete actual retained800 source and b689 image')
 original_files={p.relative_to(basis).as_posix():facts(p)for p in sorted(basis.rglob('*'))if p.is_file()}
 need(not any(p.is_symlink()for p in basis.rglob('*')),'no symlink aliases in basis')
 out.mkdir(parents=True)
 candidate=out/'candidate';shutil.copytree(basis,candidate,copy_function=shutil.copy2)
 for rel,want in original_files.items():
  need(facts(candidate/rel)==want,'complete independent candidate copy')
  left=(basis/rel).stat();right=(candidate/rel).stat();need((left.st_dev,left.st_ino)!=(right.st_dev,right.st_ino),'no hardlinked mutable source copies')
 oldderraw=(candidate/REL/'derivations.json').read_bytes();need(sha(oldderraw)==oldcfg['derivations_sha256'],'entire original206 derivations ledger')
 derivations=json.loads(oldderraw);oldledger=json.loads(oldderraw)
 inv=json.loads((candidate/REL/'original-inputs.json').read_bytes())
 registered={**inv['original_files'],**oldcfg['additional_original_inputs']}
 need(len(inv['original_files'])==205 and len(registered)==206 and len(derivations['files'])==51,'complete original206 source domain and all51 existing derivation records')
 bridge_path=readers/NAMESPACE/'builder_bridge.py'
 bridge=module(bridge_path,sources[NAMESPACE+'/builder_bridge.py'],'original35_reader_integration_complete_bridge')
 build_path='tools/current_runtime/build.py';qpath='tools/current_runtime/qualification.py'
 build0=(candidate/build_path).read_bytes();q0=(candidate/qpath).read_bytes()
 need(build0==(HERE/'basis-build.py').read_bytes()and sha(build0)==BUILD,'entire basis original builder')
 need(q0==(HERE/'basis-qualification.py').read_bytes()and sha(q0)==QUALIFICATION,'entire prior successor qualifier')
 build1,build_stage=derive(build0,bridge.BUILD_EDITS)
 full_inverse=json.loads(sources['whole-file-inverses.json'])
 q_edits=[(e['label'],e['before'],e['after'])for e in full_inverse['qualification_recipe']['replacements'][-2:]]
 need(len(q_edits)==2 and q_edits[0][0]=='actual image16 linker identity'and q_edits[1][0]=='whole actual image16 producer proof replaces obsolete basename identity only','only two previously omitted original reader integration edits')
 q1,q_stage=derive(q0,q_edits)
 need(build1==sources[build_path]and q1==sources[qpath],'byte-exact complete admitted original readers, no reader redesign')
 for rel,before,after,stage,changed in [(build_path,build0,build1,build_stage,{'main'}),(qpath,q0,q1,q_stage,{'admit_build'})]:
  ad,bd=definitions(before),definitions(after);need(set(ad)==set(bd)and{n for n in ad if ad[n]!=bd[n]}==changed,'all other original function ASTs are identical')
  if rel not in derivations['files']:
   need(rel==build_path and sha(before)==registered[rel],'only the previously unchanged complete builder gains a new inverse')
   derivations['files'][rel]=dict(original_sha256=registered[rel],derived_sha256=sha(before),stages=[])
  row=derivations['files'][rel];need(row['derived_sha256']==sha(before),'prior full source derivation output')
  row['stages'].append(stage);row['derived_sha256']=sha(after)
  (candidate/rel).write_bytes(after)
 cfg=json.loads(basis_config);cfg['derived_qualification_sha256']=sha(q1)
 additional={}
 for rel,raw in sources.items():
  dest='tools/current_runtime/original35_reader_source13_v1/'+rel
  put(candidate/dest,raw);additional[dest]=sha(raw)
 for name in ['builder_bridge.py','basis-build.py','basis-qualification.py','basis-common3700-builder_bridge.py']:
  rel=NAMESPACE+'/'+name;raw=sources[rel]
  if(candidate/rel).exists():need((candidate/rel).read_bytes()==raw,'preexisting helper must already have identical complete source')
  else:put(candidate/rel,raw)
  additional[rel]=sha(raw)
 newderraw=enc(derivations);cfg['derivations_sha256']=sha(newderraw)
 cfg['helper_inputs']={**cfg['helper_inputs'],**additional}
 newconfig=enc(cfg)
 (candidate/REL/'derivations.json').write_bytes(newderraw)
 (candidate/REL/'run-config.json').write_bytes(newconfig)
 put(out/'basis-run-config.json',basis_config);put(out/'basis-derivations.json',oldderraw)
 inversecfg=json.loads(newconfig);inversecfg['derived_qualification_sha256']=oldcfg['derived_qualification_sha256'];inversecfg['derivations_sha256']=oldcfg['derivations_sha256']
 for rel in additional:del inversecfg['helper_inputs'][rel]
 need(inversecfg==oldcfg,'all original206 configuration entries and component inputs preserved')
 inverseder=json.loads(newderraw)
 for rel in(build_path,qpath):
  if rel not in oldledger['files']:del inverseder['files'][rel]
  else:
   inverseder['files'][rel]['stages'].pop();inverseder['files'][rel]['derived_sha256']=oldledger['files'][rel]['derived_sha256']
 need(inverseder==oldledger,'all51 original derivation records and all original stages preserved')
 common=module(readers/'basis-common3700-profile.py',sources['basis-common3700-profile.py'],'original35_reader_integration_whole_physical_reader')
 inputs=common.Inputs()
 rtpath=candidate/REL/'runtime.py';rt=module(rtpath,inputs.bind(rtpath,RUNTIME),'original35_reader_integration_unchanged_runtime')
 config,inventory=rt.configuration(inputs.bind);proofs={}
 for rel,expected in registered.items():
  current=inputs.bind(candidate/rel)
  if rel in derivations['files']:
   restored,proof=rt.restore_observer(rel,current,inputs.bind)
   need(sha(restored)==expected and proof['whole_file_inverse_exact'],'execute unchanged full original inverse for every derived source')
  else:
   original=inputs.bind(rt.original_path(rel,inputs.bind),expected)
   need(current==original and sha(current)==expected,'every unchanged original source remains byte exact')
   proof=dict(original_sha256=expected,derived_sha256=expected,whole_file_inverse_exact=True,stages=0,unchanged_original_bytes=True)
  proofs[rel]=proof
 inputs.recheck()
 mutable={build_path,qpath,REL+'/derivations.json',REL+'/run-config.json'}
 for rel,want in original_files.items():
  need(facts(basis/rel)==want,'complete prior failed candidate unchanged')
  if rel not in mutable:need(facts(candidate/rel)==want,'all other old candidate files byte/mode exact')
 actual={p.relative_to(candidate).as_posix():facts(p)for p in sorted(candidate.rglob('*'))if p.is_file()}
 need(set(actual)==set(original_files)|set(additional),'complete changed and added source inventory')
 need(reader.source_gate(READERS_LOCK)==sources,'all original reader source bytes remain exact')
 report=dict(schema='heptatorch.original35.ai395-full-reader-integration.v1',status='PASS_COMPLETE_SOURCE_INTEGRATION_ONLY',basis_candidate=str(basis),candidate=str(candidate),original_configuration=pin(basis_config),derived_configuration=pin(newconfig),original_derivations=pin(oldderraw),derived_derivations=pin(newderraw),source13_lock=pin(sources['source-lock.json']),whole_original_source_inverses=proofs,all206_original_files_verified=True,actual_original_runtime_inverses_executed=len(derivations['files']),unchanged_original_files=len(registered)-len(derivations['files']),added_source_helpers=additional,all_other_candidate_files_unchanged=True,entire_prior_failed_candidate_unchanged=True,basis_files=original_files,derived_files=actual,original_configuration_semantic_inverse_exact=True,original_derivation_ledger_semantic_inverse_exact=True,original_configuration_and_ledger_raw_bytes_preserved=True,source_sha256=profile['source_sha256'],native_sha256=profile['native_sha256'],native_build_receipts_modified=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,original35_qualified=False,same_image_F64_qualified=False,complete_PyTorch_rewrite=False)
 put(out/'report.json',enc(report));print(json.dumps(dict(status=report['status'],original_files=len(original_files),added_helpers=len(additional),original_inverse_count=len(proofs),report=pin((out/'report.json').read_bytes())),sort_keys=True),flush=True)

if __name__=='__main__':main()
