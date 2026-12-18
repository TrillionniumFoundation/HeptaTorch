#!/usr/bin/env python3
"""Read complete fixed sources; freeze a new protocol closure without numeric execution."""
import hashlib,importlib.util,json,stat,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(r):return dict(bytes=len(r),sha256=hashlib.sha256(r).hexdigest())
def read(p,w=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary physical source')
 r=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')),'stable complete source')
 need(w is None or pin(r)==w,'entire fixed source '+str(p));return r
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def save(p,v):
 with Path(p).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source-only read')
 config_raw=read(HERE/'inspection-config.json');cfg=json.loads(config_raw);before={str(HERE/'inspection-config.json'):pin(config_raw),str(Path(__file__).resolve()):pin(read(__file__))};started=time.monotonic()
 for path,w in cfg['source_files'].items():before[path]=pin(read(path,w))
 previous=load('binary3368_original_complete3271_protocol',cfg['previous_bridge'])
 old=previous.source_spec();need(old['sources']==cfg['original_sources'],'whole original four actual parents')
 before.update({str(previous.HERE/r):pin(read(previous.HERE/r,w)) for r,w in old['complete_evidence_files'].items()})
 raws={name:read(item['path'],item['identity']) for name,item in cfg['sources'].items()}
 for name,item in cfg['sources'].items():before[item['path']]=pin(raws[name])
 tables={name:previous.parsed(raws[name],item['functions']) for name,item in cfg['sources'].items()}
 old_graft=load('binary3368_original_complete3271_graft',str(previous.HERE/'basis-root-graft.py'))
 old_source,old_proof=old_graft.generate(raws['base3112'],raws['training3168'],raws['rankn3227'])
 need(old_source==raws['current3271'],'entire old3271 source reconstructed through both original whole inverses')
 graft=load('binary3368_actual_complete_current_graft',cfg['current_graft'])
 current,current_proof=graft.generate(raws['rankn3227'],raws['current3271'],raws['joint3324'])
 need(current==raws['current3368'],'entire new3368 source reconstructed through both complete parent inverses')
 prior=json.loads(read(previous.HERE/'complete-closure-pins.json'))
 roots=set(old['original_four_contract']);closures={};external={}
 for label in ('training3168','rankn3227','current3271','joint3324','current3368'):
  selected=set(roots)
  if label in ('current3271','joint3324','current3368'):selected.add('ranknmmad3128_previous_gradient_get_public')
  closures[label],external[label]=previous.closure(tables[label],selected)
  need(external[label]==['rng_next64','rng_unit64'],'complete external support boundary')
  if label in prior:need(closures[label]==prior[label],'all original protocol dependency bodies remain independently fixed')
 four={}
 for n in sorted(roots):
  need(tables['current3368'][n]==tables['current3271'][n],'complete public protocol body unchanged after union '+n)
  four[n]=dict(training3168=pin(tables['training3168'][n]),current3271=pin(tables['current3271'][n]),current3368=pin(tables['current3368'][n]),current_public_body_equal=True)
 old_current=closures['current3271'];new_current=closures['current3368']
 need(set(old_current)<=set(new_current),'no original3271 protocol dependency disappears')
 changed=sorted(n for n in old_current if old_current[n]!=new_current[n]);added=sorted(set(new_current)-set(old_current))
 need(all(tables['current3368'][n]==tables['joint3324'][n] for n in changed+added),'every new protocol dependency is the complete actual high-parent body')
 bodies={n:{k:tables[k][n].decode() for k in ('current3271','joint3324','current3368') if n in tables[k]} for n in changed+added}
 after={path:pin(read(path)) for path in before};need(before==after,'all complete original inputs unchanged')
 save(HERE/'closure-pins.json',closures);save(HERE/'complete-changed-functions.json',bodies)
 result=dict(schema='heptatorch.training-joint3368.binary-protocol-inspection.v1',status='PASS_COMPLETE_SOURCE_ONLY_PROTOCOL_INSPECTION',inputs=before,source=pin(current),functions=3368,original_four_protocols=four,closure_counts={k:len(v) for k,v in closures.items()},external_symbols=external,changed_inherited_closure=changed,added_inherited_closure=added,complete_old3271_graft=old_proof,complete_current3368_graft=current_proof,closure_file=pin(read(HERE/'closure-pins.json')),complete_bodies_file=pin(read(HERE/'complete-changed-functions.json')),all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification=False,elapsed_seconds=time.monotonic()-started)
 save(HERE/'report.json',result)
 print(json.dumps(dict(status=result['status'],report=pin(read(HERE/'report.json')),closures=result['closure_counts'],changed=changed,added=len(added),bodies=result['complete_bodies_file'],closure_file=result['closure_file'],elapsed_seconds=result['elapsed_seconds'])),flush=True)
if __name__=='__main__':main()
