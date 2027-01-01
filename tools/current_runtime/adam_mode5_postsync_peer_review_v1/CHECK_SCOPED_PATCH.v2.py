#!/usr/bin/env python3
"""Read-only whole-body inverse and scoped post-sync/release patch review."""
import argparse, hashlib, json, os, re, resource, signal, stat, time
from pathlib import Path
FIXED={
 'context':(249111,'6d070675ada298d9c84ab03bcfe49ae5ec2ec64fb64cf4ce0faddeadb2f43c2d'),
 'patch':(97042,'0286b15e041c0d5f3ac56405e1a0353f7016876c73c3b6c206ad3c0a7dcc09fb'),
 'helper':(1447,'4c379f2c90be9a09cc4939764ab08f56058f206813be4dc5ea7448efc0b910db'),
 'runtime':(16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')
}
OLD='rankn_adview_common_private_base'
NEW='adam_rankn_lowp_view_private_base_v1'
TARGETS=['to_view_base_node','to_view_base_release']
def need(v,m):
 if not v: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'ordinary input')
 return {k:str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,b):
 with p.open('xb') as f: need(f.write(b)==len(b),'whole exclusive write')
 need(p.read_bytes()==b,'whole output readback')
def calls(t):return re.findall(r'\bcall\([^\n]*\) \{"function":"([A-Za-z0-9_]+)"\}',t)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('context','patch','helper','runtime','output'):ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 wall,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False);inputs={};raw={}
 for k in ('context','patch','helper','runtime'):
  p=getattr(a,k);ph=physical(p);b=p.read_bytes();q=pin(b);size,sha=FIXED[k]
  need(len(b)==size and q['sha256']==sha,'fixed full input '+k);need(physical(p)==ph,'stable read '+k)
  raw[k]=b;inputs[k]=dict(path=str(p),content=q,physical_decimal_strings=ph)
 need(pin(raw['helper'])['git_blob_sha']=='18c61c0aa9f037590b9e2675008a7c439484f23f','complete helper identity')
 c=json.loads(raw['context']);p=json.loads(raw['patch']);helper=raw['helper'].decode()
 matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',raw['runtime'].decode(),re.M|re.S));defs={m.group(1):m.group(0) for m in matches}
 need(len(matches)==len(defs)==4633,'complete fixed runtime population')
 for n,q in c['bodies'].items():need(defs.get(n)==q['text'],'previous complete context matches full runtime '+n)
 need(c['source']['content']['sha256']=='d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395','exact complete parent context')
 need(p['parent_runtime']=={'bytes':16105630,'sha256':c['source']['content']['sha256']},'patch exact parent')
 need(p['schema']=='heptatorch.lowp-view-root.scoped-rebind-patch.v1' and p['native_VM_Torch_executed'] is False,'patch scope')
 need(sorted(p['changed'])==TARGETS and p['additions']=={NEW:helper},'only two callers and one new helper')
 need(p['clone_relations']==[] and p['placements']=={NEW:'scan3920v1_01.hepta'} and p['retired_unused_imports']=={'scan3920v1_04.hepta':[OLD]},'declared placement/import scope')
 context_pins={}
 for n,t in p['context_complete_bodies'].items():
  need(n in defs and defs[n]==t,'whole unchanged patch context '+n);context_pins[n]=pin(t.encode())
 need(sorted(p['context_complete_bodies'])==sorted(['adam_rankn_lowp_basic_v1','adam_rankn_lowp_counts_v1','adam_rankn_lowp_plain_v1','f64selection_low_state_word_r43_v1','owned_rankn_adam_geometry',OLD,'rankn_previous_private_tensor','scanad3845_view_state','to_view_sync_requires']),'complete expected context set')
 relation=[];oldlit='"function":"'+OLD+'"';newlit='"function":"'+NEW+'"'
 need(len(p['relations'])==2,'exact two whole body inverses')
 for r in p['relations']:
  n=r['source'];need(n in TARGETS and r['target']==n,'same public function')
  before,after=r['before'],r['after'];need(before==defs[n] and after==p['changed'][n],'original and candidate whole body')
  need(before.count(oldlit)==1 and after.count(newlit)==1,'unique exact callee replacement')
  need(before.replace(oldlit,newlit)==after and after.replace(newlit,oldlit)==before,'full forward/reverse; all downstream operations retained')
  need(r['edits']==[dict(before=oldlit,after=newlit,occurrences=1)],'precise declared inverse')
  need(before.splitlines()[0]==after.splitlines()[0],'original ABI and effects')
  relation.append(dict(function=n,before=pin(before.encode()),after=pin(after.encode()),only_changed_call=[OLD,NEW],all_other_bytes_equal=True))
 need(sorted(x['function'] for x in relation)==TARGETS,'complete caller population')
 need(NEW not in defs and OLD not in p['changed'] and 'scanad3845_view_state' not in p['changed'],'original common and third caller remain whole')
 signature='fn '+NEW+'(start_s:mutbuf,start_node:u64,start_generation:u64) -> (u64) effects(read,write,trap) entry(start)'
 need(helper.splitlines()[0]==signature and helper.endswith('end\n'),'complete helper signature')
 need(calls(helper)==[OLD,'f64selection_low_state_word_r43_v1','adam_rankn_lowp_plain_v1','rankn_previous_private_tensor'],'exact ordered four original complete callees')
 blocks={m.group(1):(m.group(2),m.group(3).splitlines()) for m in re.finditer(r'^block (\w+)\(([^\n]*)\)\n(.*?)(?=^block |^end\n)',helper,re.M|re.S)}
 need(list(blocks)==['start','status','plain','private','done','no'],'all six complete blocks')
 expected={
 'start':('start_s:mutbuf,start_node:u64,start_generation:u64',[
 '  inherited:u64 = call(start_s,start_node,start_generation) {"function":"'+OLD+'"}',
 '  start_zero:u64 = const() {"value":0}',
 '  inherited_ok:bool = compare.ne(inherited,start_zero)',
 '  branch inherited_ok done(inherited) status(start_s,start_node,start_generation)']),
 'status':('status_s:mutbuf,status_node:u64,status_generation:u64',[
 '  status_zero:u64 = const() {"value":0}',
 '  prior_status:u64 = call(status_s,status_zero) {"function":"f64selection_low_state_word_r43_v1"}',
 '  prior_ok:bool = compare.eq(prior_status,status_zero)',
 '  branch prior_ok plain(status_s,status_node,status_generation) no()']),
 'plain':('plain_s:mutbuf,plain_node:u64,plain_generation:u64',[
 '  plain_result:u64 = call(plain_s,plain_node) {"function":"adam_rankn_lowp_plain_v1"}',
 '  plain_one:u64 = const() {"value":1}',
 '  plain_ok:bool = compare.eq(plain_result,plain_one)',
 '  branch plain_ok private(plain_s,plain_node,plain_generation) no()']),
 'private':('private_s:mutbuf,private_node:u64,private_generation:u64',[
 '  private_result:u64 = call(private_s,private_node,private_generation) {"function":"rankn_previous_private_tensor"}',
 '  ret(private_result)']),
 'done':('done_value:u64',['  ret(done_value)']),
 'no':('', ['  no_zero:u64 = const() {"value":0}','  ret(no_zero)'])}
 need(blocks==expected,'complete scoped branch/value forwarding with no unreviewed operation')
 closure=set(c['lowp_plain_private_complete_closure']);need(len(closure)==27,'prior whole 27-body transitive closure')
 need(all(n in defs for n in closure),'all dependency text present')
 for n in closure:need(set(calls(defs[n])).issubset(closure),'complete transitive callee set '+n)
 need(not closure.intersection([OLD,NEW,'to_view_base_node','to_view_base_release','to_view_sync_requires']),'new fallback introduces no view/common cycle')
 # Both exact caller inverses above preserve every release write/call and each post-sync identity check.
 findings=[
  'Both justified callsites are included: post-sync base resolution and ng_legacy release. Original common and the third scanad view-state caller remain unchanged.',
  'Old nonzero success returns the exact original pointer before any newly added read. Old failure proceeds only after exact original status-word reading returns zero.',
  'The added successful domain requires the full unchanged typed plain predicate, then the unchanged generation/private tensor predicate with the original state/node/generation values.',
  'Full caller inverses retain all held/root/dtype/storage/version/incarnation checks and release clear/decrement/node_release order byte for byte.',
  'The complete 27-body typed-plain/private dependency closure has no edge back into the common/view helpers.',
  'Placement and retired-import declarations are checked as patch metadata; whole-unit propagation and actual compiler/source gates remain the producer responsibility.'
 ]
 report=dict(schema='heptatorch.d42.adam-postsync.scoped-patch.independent-review.v2',status='PASS_COMPLETE_STATIC_PATCH_REVIEW_NO_NEW_BLOCKER_FOUND',inputs=inputs,complete_relations=relation,unchanged_context=context_pins,helper=pin(raw['helper']),helper_blocks=6,helper_calls=calls(helper),plain_private_closure=sorted(closure),findings=findings,native_executed=False,HIA_VM_executed=False,Torch_executed=False,damaged_Owner_tests=False,malformed_wire_tests=False,whole_Owner_qualification=False,universal_first_trap_proved=False,application_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 for k,row in inputs.items():
  q=getattr(a,k);need(physical(q)==row['physical_decimal_strings'] and q.read_bytes()==raw[k],'whole final input readback '+k)
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall);need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original static resource bounds')
 put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k] for k in ('status','helper_blocks','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
