#!/usr/bin/env python3
"""Execute the appended relation and mandatory original134/132/130/70 chain."""
import ast,copy,hashlib,json,re,resource,signal,sys,time,types,zlib
from pathlib import Path

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ver(s):return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def main(output):
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 cpu=time.process_time();start=time.monotonic();r=Path('/tmp/heptatorch-source32-ci-recovery-v2');here=Path(__file__).resolve().parent;reads=[]
 def rd(p):
  a=p.stat();raw=p.read_bytes();b=p.stat();assert ver(a)==ver(b);reads.append(dict(path=str(p),**pin(raw),version=ver(a)));return raw
 source=rd(here/'OWNER147_CHAIN_RELATION.py');oldmodule=rd(here/'original/OWNER134_CHAIN_RELATION.py');assert len(oldmodule)==24110 and source[:len(oldmodule)]==oldmodule
 ast.parse(source);m=types.ModuleType('owner_chain');exec(compile(source,'OWNER147_CHAIN_RELATION.py','exec'),m.__dict__)
 o=r/'owner-chain-originals';p=r/'owner-chain-recovered-v1';s=r/'semantic147-actual-v2'
 current_raw=rd(r/'owner147-actual-v2/result/COMPLETE_OWNER147_RETURNED.json');current=json.loads(current_raw)
 prior134_raw=rd(r/'original-owner-inputs-v2/OWNER134_RETURNED.json');union134=rd(r/'owner134-recovered-v1/union.json');semantic134=rd(r/'original-owner-inputs-v2/OLD_SEMANTIC_d696.hepta');semantic130=rd(p/'SEMANTIC130.original.hepta');semantic70=rd(p/'SEMANTIC70.original.hepta');semantic147=rd(s/'CURRENT_SEMANTIC_VIEW.hepta')
 rx=rb'^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n'
 defs=lambda b:{x[1].decode('ascii'):x[0]for x in re.finditer(rx,b,re.M|re.S)}
 d134,d130,d70,d147=[defs(x)for x in(semantic134,semantic130,semantic70,semantic147)];assert [len(x)for x in(d134,d130,d70,d147)]==[4470,4470,4461,4470]
 prior134_bridge=dict(original_relation_raw=rd(o/'relation130.original.py'),prior130_current_raw=rd(p/'OWNER130_RETURNED.original.json'),prior130_difference_raw=rd(p/'OWNER130_DIFFERENCE.original.json'),prior130_union_raw=rd(p/'OWNER130_UNION.original.json'),prior130_semantic_raw=semantic130,current_semantic_raw=semantic134,prior130_definitions=d130,relation134_raw=rd(o/'relation134.json'),relation132_raw=rd(o/'relation132.json'))
 bridge=dict(prior134_bridge=prior134_bridge,prior134_current_raw=prior134_raw,prior134_difference_raw=rd(o/'difference134.actual.json'),prior134_union_raw=union134,prior134_semantic_raw=semantic134,prior134_definitions=d134,current_semantic_raw=semantic147,current_source_relation_raw=rd(s/'COMPLETE_SOURCE_RELATION.json'),original_owner134_relation_raw=oldmodule)
 args=[current,current_raw,rd(p/'OWNER70_RETURNED.original.json'),rd(r/'owner147-completed-record-v4/COMPLETE_OWNER134_TO147_DIFFERENCE.json'),rd(s/'OWNER147_UNION_SPEC.json'),rd(p/'OWNER70_UNION.original.json'),d70,d147,bridge]
 c=time.process_time();t=time.monotonic();old,proof=m.verify(*args);positive=dict(cpu_seconds=time.process_time()-c,elapsed_seconds=time.monotonic()-t)
 assert enc(old)==args[2] and proof['current147_to134']['counts']==dict(source=37,calls=10,steps=5)
 assert proof['complete_original134_to70']['original130_to70']['counts']==dict(source=134,calls=474,steps=25)
 assert proof['complete_original134_to70']['current134_to132_to130']['all_call_step_error_memory_lifetime_fields_unchanged'] is True
 controls=[]
 def reject(name,changed):
  try:m.verify(*changed)
  except(AssertionError,KeyError,TypeError,ValueError)as e:controls.append(dict(name=name,status='PASS_REJECTED',error=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted negative: '+name)
 q=list(args);q[8]=dict(bridge,unbound_shortcut=True);reject('no unknown current bridge role',q)
 q=list(args);q[8]=dict(bridge);q[8].pop('prior134_bridge');reject('original chain cannot be omitted',q)
 q=list(args);q[8]=dict(bridge);q[8]['original_owner134_relation_raw']=oldmodule+b'\n';reject('entire original24110 source required',q)
 for key in('relation134_raw','relation132_raw','prior130_current_raw','prior130_difference_raw'):
  q=list(args);q[8]=dict(bridge);q[8]['prior134_bridge']=dict(prior134_bridge)
  if key=='prior130_difference_raw':
   altered=json.loads(prior134_bridge[key]);altered['all_fields_recursively_compared']=False;altered=enc(altered)
  else:altered=prior134_bridge[key]+b' '
  q[8]['prior134_bridge'][key]=altered;reject('changed original '+key,q)
 q=list(args);q[6]=dict(d70);q[6]['dptr']=q[6]['dptr']+b'\n';reject('original4461 semantic body changed',q)
 q=list(args);wrong=json.loads(args[2]);wrong['graph_lifecycles'][0]['steps']+=1;q[2]=enc(wrong);reject('prior70 complete observed counter changed',q)
 assert len(controls)==9
 proof_raw=enc(proof);packed=zlib.compress(proof_raw,9);decoder=zlib.decompressobj();back=decoder.decompress(packed)+decoder.flush();assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and back==proof_raw
 for row in reads:
  f=Path(row['path']);assert ver(f.stat())==row['version'] and pin(f.read_bytes())=={k:row[k]for k in('bytes','sha256')}
 report=dict(schema='heptatorch.current110.complete-owner147-chain-local-checks.v1',status='PASS_COMPLETE_147_134_132_130_70_RELATION_ONLY',source=pin(source),original24110=pin(oldmodule),original24110_complete_prefix_unchanged=True,original10812_prefix_unchanged=oldmodule[:10812]==prior134_bridge['original_relation_raw'],inputs=reads,whole_reads=len(reads)*2,complete_original_relation_executed=True,current_counts=proof['current147_to134']['counts'],original633_counts=proof['complete_original134_to70']['original130_to70']['counts'],all_original_counter_and_observational_fields_retained=proof['all_original_counter_and_observational_fields_retained'],positive_execution=positive,refusals=controls,complete_relation=dict(decoded=pin(proof_raw),compressed=pin(packed)),complete_result_after_original_chain=pin(enc(old)),all_input_versions_and_bytes_reread_equal=True,original_model_reexecuted_in_this_check=False,full_SOURCE_admission=None,original32_admission=None,native_executed=False,budget=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start)
 out=Path(output);assert not out.exists();out.mkdir()
 for n,b in [('COMPLETE_OWNER147_CHAIN_RELATION.json',proof_raw),('COMPLETE_OWNER147_CHAIN_RELATION.json.zlib',packed),('REPORT.json',enc(report))]:
  with(out/n).open('xb')as f:f.write(b)
 print(json.dumps(dict(status=report['status'],report=pin(enc(report)),complete_relation=report['complete_relation'],positive=positive,refusals=len(controls),cpu_seconds=report['cpu_seconds'],elapsed_seconds=report['elapsed_seconds'])))
if __name__=='__main__':main(sys.argv[1])
