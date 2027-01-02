#!/usr/bin/env python3
"""Parse the complete candidate with the unchanged original parser, then type-check SSA/edges."""
import argparse,hashlib,json,os,re,time,types
from pathlib import Path
VM=Path('/workspace/library-files/heptatorch-execution-cp175/precision/rmsprop-public-f32-v1/numeric-component-v1/controls/ORIGINAL_SOURCE_VM.py')
VM_PIN=(7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c')
PATCH_PIN=(129601,'4096aab6f289e6b9d6a0dd12e687452f58072508591ddd153c3e296d54c9868f')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def need(x,s):
 if not x:raise AssertionError(s)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole readback')
def check(alltext,original,M):
 fs=[M.parse(t)for t in alltext];sig={f['name']:([t for n,t in f['params']],f['returns'])for f in fs}
 sig.update({'dptr':(['mutbuf','u64'],['u64']),'r43_local_getw_scan3920v1_19':(['mutbuf','u64'],['u64']),'tget':(['mutbuf','u64','u64'],['u64']),'native_softmax_exact_add':(['u64','u64'],['u64'])})
 oldcalls=set(re.findall(r'"function":"([^"]+)"',original));reports=[]
 for f,raw in zip(fs,alltext):
  need(len(f['params'])<=16 and f['blocks'][f['entry']]['params']==f['params'],'exact fn entry header')
  names=set();edges={};calls=[];ops=0
  for label,b in f['blocks'].items():
   need(len(b['params'])<=16,'original16 block parameters');scope={}
   def define(n,t):
    need(n not in names,'global SSA duplicate '+f['name']+'/'+n);names.add(n);scope[n]=t
   def types(ns):
    need(all(n in scope for n in ns),'block local scope '+f['name']+'/'+label);return[scope[n]for n in ns]
   for n,t in b['params']:define(n,t)
   need(b['code'] and b['code'][-1][0]in('ret','jump','branch'),'terminator')
   for i,ins in enumerate(b['code']):
    if ins[0]!='op':
     need(i==len(b['code'])-1,'no midblock terminator')
     if ins[0]=='ret':need(types(ins[1])==f['returns'],'return types');ee=[]
     elif ins[0]=='jump':ee=[(ins[1],ins[2])]
     else:need(types([ins[1]])==['bool'],'branch type');ee=[(ins[2],ins[3]),(ins[4],ins[5])]
     for target,args in ee:need(target in f['blocks'] and types(args)==[t for n,t in f['blocks'][target]['params']],'edge '+f['name']+'/'+label+' -> '+target)
     edges[label]=[n for n,a in ee];continue
    _,outputs,op,args,attr=ins;ops+=1;tt=types(args);out=[t for n,t in outputs]
    if op=='call':
     need(list(attr)==['function'],'call attributes');callee=attr['function'];calls.append(callee)
     if callee in sig:need((tt,out)==sig[callee],'callee signature '+callee)
     else:need(f['name']=='reduce'and callee in oldcalls,'new external call '+callee)
    elif op=='const':need(not args and out==['u64']and type(attr['value'])is int and 0<=attr['value']<2**64,'literal')
    elif op.startswith('int.'):need(op in('int.add.wrap','int.sub.wrap','int.mul.wrap','int.div.checked','int.rem.checked')and tt==['u64','u64']and out==['u64'],'integer types')
    elif op.startswith('compare.'):need(len(tt)==2 and tt[0]==tt[1]and out==['bool'],'comparison')
    elif op in('bool.and','bool.or'):need(tt==['bool','bool']and out==['bool'],'boolean')
    elif op=='select':need(len(tt)==3 and tt[0]=='bool'and tt[1:]==out*2,'select')
    else:raise AssertionError('unexpected opcode '+op)
    for n,t in outputs:define(n,t)
   need(label in edges,'tail recorded')
  reached=set();todo=[f['entry']]
  while todo:
   label=todo.pop()
   if label not in reached:reached.add(label);todo+=edges[label]
  need(reached==set(f['blocks'])and len(reached)<=256 and ops<=8192,'all blocks reachable and original per-fn caps')
  reports.append(dict(name=f['name'],content=pin(raw.encode()),blocks=len(f['blocks']),instructions=ops,max_block_parameters=max(len(b['params'])for b in f['blocks'].values()),calls=calls,all_global_SSA_unique=True,all_block_scope_types_checked=True,entry_header_exact=True,all_blocks_reachable=True))
 return reports
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--patch',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();start=time.monotonic();cpu=time.process_time()
 need(os.nice(0)==19,'original nice19');need(not a.output.exists(),'new output');a.output.mkdir(parents=True)
 pb=a.patch.read_bytes();vb=VM.read_bytes();need((len(pb),hashlib.sha256(pb).hexdigest())==PATCH_PIN,'complete patch pin');need((len(vb),hashlib.sha256(vb).hexdigest())==VM_PIN,'unchanged original parser source')
 M=types.ModuleType('_repeat_static_original');exec(compile(vb,str(VM),'exec'),M.__dict__);p=json.loads(pb);ch=p['changed_functions'][0];v=ch['before']
 for e in ch['exact_branch_edits']:need(v.count(e['before'])==1,'unique branch');v=v.replace(e['before'],e['after'])
 need(v[:-4]+ch['appended_blocks']+'end\n'==ch['after'],'whole reduce forward')
 v=ch['after'].replace(ch['appended_blocks'],'')
 for e in reversed(ch['exact_branch_edits']):v=v.replace(e['after'],e['before'])
 need(v==ch['before'],'whole reduce inverse')
 for c in p['private_clones']:
  need(''.join(x['before']for x in c['line_relation'])==c['before']and ''.join(x['after']for x in c['line_relation'])==c['after'],'complete template relation')
  floats=lambda s:[x for x in s.splitlines()if '"function":"native_softmax_exact_add"'in x]
  need(floats(c['before'])==floats(c['after']),'every FP call and operand order unchanged')
 texts=[ch['after']]+p['new_geometry_functions']+[c['after']for c in p['private_clones']]
 reports=check(texts,ch['before'],M);old=M.parse(ch['before']);oldops=sum(i[0]=='op'for b in old['blocks'].values()for i in b['code'])
 counts=dict(functions=4671+len(texts)-1,blocks=45335+sum(x['blocks']for x in reports)-len(old['blocks']),instructions=215204+sum(x['instructions']for x in reports)-oldops,units_planned=64)
 need(counts==p['expected_counts'],'whole predicted population');need(a.patch.read_bytes()==pb and VM.read_bytes()==vb,'inputs after equal')
 report=dict(schema='heptatorch.repeat-rank34.original-parser-typed-source.v1',status='PASS_ORIGINAL_PARSE_TYPED_SSA_AND_TEMPLATE_INVERSE_ONLY',patch=pin(pb),original_VM=pin(vb),functions=reports,expected_full_source_counts=counts,original_HIA_VM_executed=False,native_executed=False,complete113_source_gate_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original source resources');put(a.output/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],functions=len(reports),counts=counts,report=pin(enc(report)),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
if __name__=='__main__':main()
