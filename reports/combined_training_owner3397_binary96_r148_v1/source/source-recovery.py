#!/usr/bin/env python3
"""Recover whole admitted3397 parents and inspect every original binary protocol dependency."""
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
C=json.loads((HERE/'input-lock.json').read_bytes());R=HERE/'inspection';R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs={}
def read(path,w=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input')
 if w is not None:need(pin(b)==w,'entire expected input '+str(p))
 if str(p) in inputs:need(pin(b)==inputs[str(p)],'unchanged repeated input')
 inputs[str(p)]=pin(b);return b
def save(path,v):
 with Path(path).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def reduced(p):return {k:p[k] for k in ('bytes','sha256')}
raws={n:read(HERE/n,w) for n,w in C['files'].items()}
PH=json.loads(read(HERE/C['physical_paths_file'],C['physical_paths_pin']))
result=dict(schema='heptatorch.combined3397.binary96.complete-local-protocol-inspection.r148.v1',status='FAIL_RETAINED',
 native_executed=False,Torch_executed=False,numerical_qualification=False,current_physical_cold_admission_executed_here=False,
 unknown_remote_inspection_job=C['unknown_remote_inspection_job'],unknown_remote_output_consumed=False)
try:
 packet=json.loads(raws['source-packet.json']);entry=next(f for f in packet['files'] if f['path']=='aggregate.hepta')
 encoded=raws['aggregate.hepta.gz.b64'];need(encoded.endswith(b'\n') and encoded.count(b'\n')==1,'entire original canonical base64 archive')
 packed=base64.b64decode(encoded[:-1],validate=True);need(pin(packed)==reduced(entry['gzip']),'complete original gzip identity')
 at=0;parts=[]
 for row in entry['parts']:
  size=row['raw']['bytes'];part=packed[at:at+size];text=base64.b64encode(part)+b'\n'
  need(pin(part)==reduced(row['raw']) and pin(text)==reduced(row),'each complete original compressed part reconstructed from the whole archive')
  parts.append(dict(offset=at,raw=pin(part),text=pin(text)));at+=size
 need(at==len(packed) and len(parts)==40,'all40 original complete archive chunks')
 source=gzip.decompress(packed);need(pin(source)==reduced(entry['original'])==C['source']==packet['source'],'whole actual3397 source and gzip CRC/EOF')
 (R/'aggregate3397.hepta').write_bytes(source)
 sp=importlib.util.spec_from_file_location('whole_original3271_protocol_parser',HERE/'basis-protocol3271.py');old=importlib.util.module_from_spec(sp);sys.modules[sp.name]=old;sp.loader.exec_module(old)
 table=old.parsed(source,3397);inv=json.loads(raws['whole-parent-inverses.json'])
 need(inv['source']==C['source'] and inv['functions']==3397 and inv['semantic_checks_removed']==0 and inv['all_original_training_inverse_predicates_preserved'] and inv['all_original_parent_reports_unchanged'],'whole complete admitted inverse evidence')
 parents={};restored={}
 def restore(label,order,replacements,want):
  need(len(order)==len(set(order)) and all(n in table for n in order),'whole ordered parent function population '+label)
  bodies=[]
  for name in order:
   body=table[name]
   if name in replacements:
    row=replacements[name];need(pin(body)==row['replacement_identity'],'whole replacement source identity '+name)
    if 'replacement' in row:need(body==row['replacement'].encode(),'entire declared replacement body '+name)
    body=row['original'].encode();need(pin(body)==row['original_identity'],'entire original body identity '+name)
   bodies.append(body)
  raw=old.HEADER+b''.join(bodies);need(pin(raw)==want,'whole original parent restored '+label)
  parsed=old.parsed(raw,len(order));path=R/(label+'.hepta');path.write_bytes(raw)
  parents[label]=parsed;restored[label]=dict(path=str(path),pin=pin(raw),functions=len(parsed),entire_original_parent_reconstructed=True)
  return raw
 q=inv['qualified3353'];need(q['source']==C['source'] and q['whole_parent_inverse'] and len(q['append_order'])==44 and len(q['replacements'])==11,'whole qualified parent inverse population')
 need(list(table)[-44:]==q['append_order'] and pin(b''.join(table[n] for n in q['append_order']))==q['appended'],'all44 whole appended training bodies and order')
 restore('qualified3353',[n for n in table if n not in set(q['append_order'])],q['replacements'],q['parent'])
 for group in ('immediate_parent_projections','complete_ancestor_projections'):
  for label,p in inv[group].items():
   need(p['whole_parent_inverse'] and sorted(set(table)-set(p['parent_order']))==sorted(p['removed_functions']),'all and only complete parent deletions '+label)
   restore(label,p['parent_order'],p['replacements'],p['parent'])
 provenance=json.loads(raws['function-provenance.json']);need(provenance['source']==C['source'] and len(provenance['functions'])==3397,'entire current provenance')
 need({row['function']:row['identity'] for row in provenance['functions']}=={n:pin(b) for n,b in table.items()},'all3397 whole provenance bodies match restored current source')
 gates=json.loads(raws['source-gates.json']);need(gates['original_SSA_functions_checked']==3397 and gates['highest_SSA_slot']==1504 and gates['original_limit']==2047 and gates['strict_parser']['functions']==3397 and gates['current_merged_owner_reader_closure_exact'],'entire previously executed original source gates')
 observed=json.loads(raws['complete-cold-readback.json']);need(observed['status']=='PASS_COMPLETE_ACTUAL_PAIR_READBACK' and observed['all_original_source_products_modes_and_processes_read'] and observed['actual']['source']==C['source'] and observed['actual']['products_per_build']==94 and observed['actual']['units_per_build']==29,'complete already-executed actual current cold admission')
 spec=json.loads(raws['basis-protocol3368.json']);tables={'current3368':parents['training3368'],'current3397':table}
 for label in ('qualified3353','training3395','training_fma3395'):tables[label]=parents[label]
 need(restored['training3368']['pin']==spec['new_sources']['current3368']['identity'],'whole exact original3368 protocol source')
 for label in ('qualified3353','training3395','training_fma3395'):need(restored[label]['pin']==PH['parents'][label]['pin'],'same exact future physical protocol parent '+label)
 roots=set(spec['original_four_contract'])|{'ranknmmad3128_previous_gradient_get_public'}
 closures={};external={}
 for label,value in tables.items():closures[label],external[label]=old.closure(value,roots)
 need(all(x==['rng_next64','rng_unit64'] for x in external.values()),'entire original support import boundary')
 before,current=tables['current3368'],table;public={};aliases={}
 for name in spec['original_four_contract']:
  need(current[name]==before[name],'whole current public protocol unchanged '+name);public[name]=dict(previous=pin(before[name]),current=pin(current[name]))
 for public_name,alias in spec['complete_training_aliases'].items():
  need(current[alias]==before[alias],'whole original training entry alias unchanged '+alias);aliases[public_name]=dict(alias=alias,pin=pin(current[alias]))
 oc,cc=closures['current3368'],closures['current3397'];need(set(oc)<=set(cc),'no original complete dependency removed')
 changed=sorted(n for n in oc if oc[n]!=cc[n]);added=sorted(set(cc)-set(oc));complete={}
 for name in changed+added:
  equal=[label for label in ('qualified3353','training3395','training_fma3395') if name in tables[label] and tables[label][name]==current[name]]
  need(equal,'each whole changed or added dependency belongs to a complete admitted parent '+name)
  complete[name]=dict(current3397=current[name].decode(),current3368=before[name].decode() if name in before else None,complete_equal_parents=equal,
   parents={label:tables[label][name].decode() for label in ('qualified3353','training3395','training_fma3395') if name in tables[label]})
 save(R/'complete-closure-pins.json',closures);save(R/'complete-protocol-changes.json',complete)
 need(all(pin(read(path))==w for path,w in list(inputs.items())),'every complete recovered input remains unchanged')
 result.update(status='PASS_COMPLETE_LOCAL_PARENT_RECOVERY_AND_PROTOCOL_INSPECTION_ONLY',
 source=C['source'],native=observed['actual']['native'],all40_original_archive_parts=parts,whole_restored_parents=restored,
 whole_public_protocols=public,whole_training_aliases=aliases,closure_counts={k:len(v) for k,v in closures.items()},external_symbols=external,
 changed_inherited_closure=changed,added_inherited_closure=added,complete_closure_pins=pin(read(R/'complete-closure-pins.json')),
 complete_protocol_changes=pin(read(R/'complete-protocol-changes.json')),already_completed_actual_cold_admission=pin(raws['complete-cold-readback.json']),
 physical_sources_for_future_gate=dict(current3368=spec['new_sources']['current3368'],current3397=PH['current'],**{k:PH['parents'][k] for k in ('qualified3353','training3395','training_fma3395')}),
 inputs=dict(inputs),all_complete_inputs_unchanged=True,original_protocol_populations_and_corruption_controls_executed_here=False)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','closure_counts','changed_inherited_closure','added_inherited_closure','error')},indent=2),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_LOCAL_PARENT_RECOVERY_AND_PROTOCOL_INSPECTION_ONLY'))
