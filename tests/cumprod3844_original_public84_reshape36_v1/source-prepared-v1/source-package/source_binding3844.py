"""Bind current3844 physical inputs, then execute every complete original3840 source inverse."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,importlib.util,json,stat
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')
PARENT=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
OLD_BINDING=dict(bytes=17843,sha256='6f8e5569fb5a91941cbbf3a0ffe01b30ffcce6d014e6f2927d88b72ad0f307c9')
OLD_HELPER=dict(bytes=5947,sha256='1c0258a7c9c410a69206177f63bde74c7d5a1efb851a11fd00e885a5a0c30703')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def module(path,name,want):
 raw=path.read_bytes();need(pin(raw)==want,'whole unchanged source bridge '+path.name)
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(path.read_bytes()==raw,'source bridge unchanged');return m
def header(binding,admitted):
 need(binding.get('ready')is True and binding['source']==SOURCE and binding['native']==NATIVE and binding['aggregate_relative']=='aggregate.hepta','actual3844 binding required')
 need(admitted['source']==SOURCE and admitted['native']==NATIVE and admitted['all_inputs_whole_bytes_and_identity_rechecked'],'same complete current3844 source/image')
 need(admitted['units']==31 and admitted['products_per_side']==66 and admitted['processes']==64 and admitted['external_call_sites']==30931 and admitted['original_global_patch_capacity']==32768,'all current real producer populations and original capacity')
 need(binding['previous_binding']==OLD_BINDING and admitted['whole_parent_admission']['source']==PARENT,'complete original3840 binding and actual parent')
def physical(path,read,admitted,want):
 path=Path(path);s=path.lstat();key=str(path.resolve(strict=True))
 need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary complete current physical input')
 need(key in admitted['inputs'],'current source/binding is an actual full J input')
 row=admitted['inputs'][key];need({k:row[k]for k in('bytes','sha256')}==want and row['mode']==0o644 and row['physical']==ident(s),'same whole source bytes/mode/identity as full J')
 raw=read(path,want);need(type(raw)is bytes and pin(raw)==want and ident(s)==ident(path.lstat()),'full exact physical input reread')
 return raw
def bind(args,read,admitted,binding):
 header(binding,admitted)
 raw=physical(Path(args.build_root).parent/'portable-admission-inputs.json',read,admitted,admitted['portable_input_binding'])
 record=json.loads(raw);need(record['schema']=='heptatorch.cumprod3844.complete-physical-binding.v1','actual current physical binding schema')
 roots=record['roots'];required={'source_root','source_package','build_root','basis','runtime_package','projection_package','canonical','previous_source_root','previous_build_root','previous_basis','previous_source_package','previous_admission_package','previous_admission_report'}
 need(set(roots)==required,'complete13 current physical roots')
 for n in('source_root','source_package','build_root','basis'):
  need(Path(roots[n]).resolve(strict=True)==getattr(args,n).resolve(strict=True),'current exact physical root '+n)
 need(binding['previous_source_root']==roots['previous_source_root'],'same original3840 physical source root')
 old_raw=(HERE/'basis-runtime-admission-inputs3840.json').read_bytes();need(pin(old_raw)==OLD_BINDING,'whole original completed3840 consumer binding')
 old=json.loads(old_raw);need(admitted['whole_parent_admission_original']==old['actual_complete_admission_report'],'entire original standalone3840 J identity')
 B=module(HERE/'basis-source-binding3840.py','cumprod3844_original3840_source_bridge',OLD_HELPER)
 previous,parent,historical,legacy_proof=B.bind(SimpleNamespace(source_root=Path(roots['previous_source_root'])),read,admitted['whole_parent_admission'],old)
 current=physical(Path(args.source_root)/'aggregate.hepta',read,admitted,SOURCE)
 projection_path=HERE/'projection.py';projection_raw=projection_path.read_bytes()
 spec=importlib.util.spec_from_file_location('cumprod3844_whole_component_projection',projection_path);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 proof=P.verify_projection(current,previous)
 need(projection_path.read_bytes()==projection_raw,'complete source projection reader unchanged')
 return current,parent,historical,dict(current3844_to3840=proof,complete_original3840_source_projections=legacy_proof,whole_current_physical_binding=pin(raw),whole_original_parent_admission=admitted['whole_parent_admission_original'],all_original_source_and_native_admission_predicates_reexecuted=True,reference_reexecuted=False,numerical_qualification_transferred=False)
