#!/usr/bin/env python3
"""Derive one exact new-image reader and retain every old numeric/terminal gate."""
import argparse,ast,hashlib,json,re
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b;return pin(b)
def edit(raw,b,a,all=False):
 assert b in raw and (all or raw.count(b)==1);n=raw.count(b);out=raw.replace(b,a);assert out.replace(a,b)==raw;return out,dict(before=b.decode(),after=a.decode(),count=n)
def main():
 a=argparse.ArgumentParser()
 for n in('controls','binder','output'):a.add_argument('--'+n,type=Path,required=True)
 q=a.parse_args();out=q.output;out.mkdir(parents=True,exist_ok=False);old=(q.controls/'CHECK_NATIVE_JOIN.py').read_bytes();assert pin(old)['sha256']=='50be1e608f27ae6a3c7bb860fe9ead072deb6766c26818099853674644d6347f';new=old;changes=[]
 def change(b,a,all=False):
  nonlocal new
  new,e=edit(new,b.encode(),a.encode(),all);changes.append(e)
 change('"""Real e157 public joins, actual backward and complete original transport."""','"""New78728 public joins and gradient-node names; unchanged numerical and terminal gates."""')
 change('e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719','78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b')
 change("==16107085,'fixed e157 source'","==16108734,'fixed new78728 source'")
 change('7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8','f60fd8a1381c34e76572b05d8c36b073788e970f0e10d0ff4a4d8c239037c806')
 change("==38681,'complete e157 profile'","==40450,'complete new78728 profile'")
 change('186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6','efe6fb316f30b4132641abee6b60876f7b40f5ecc07b77b8271aea398ad33299')
 change('exact executed e157 image','exact executed new78728 image')
 change('grad_fn_named_graph_inspection_qualification=False','grad_fn_next_functions_qualification=False',True)
 change("heptatorch.public-cat-stack.actual-native32.v1","heptatorch.public-cat-stack.actual-native32.v2")
 marker="  row['phase']='forward';observe('forward',dict(output=C.native_snapshot(y),leaves=[C.native_snapshot(t)for t in leaves],inputs=[C.native_snapshot(t)for t in inputs]))\n"
 addition="  row['phase']='public-grad-fn-name';gradient_node=y.grad_fn;actual_name=None if gradient_node is None else gradient_node.name();actual_type=None if gradient_node is None else type(gradient_node).__name__;row['public_grad_fn_name']=dict(name=actual_name,type=actual_type,expected=expected['reference_grad_fn']);C.need(actual_name==actual_type==expected['reference_grad_fn'],'exact public grad_fn name and type');del gradient_node\n"
 change(marker,addition+marker)
 ast.parse(new);put(out/'CHECK_NATIVE_JOIN.v2.py',new)
 def full_function(raw,name):
  tree=ast.parse(raw);node=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==name);return ast.get_source_segment(raw.decode(),node)
 assert full_function(new,'audit_join_trace')==full_function(old,'audit_join_trace')
 inv=new
 for e in reversed(changes):inv=inv.replace(e['after'].encode(),e['before'].encode())
 assert inv==old
 binder=q.binder.read_bytes();updated=binder;be=[]
 replacements={
 'PROFILE_PIN':(40450,'f60fd8a1381c34e76572b05d8c36b073788e970f0e10d0ff4a4d8c239037c806'),
 'RUNTIME_PIN':(16108734,'78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b'),
 'BUILD_PIN':(109132,'8f2e6249f4183a3d4c523e5dd95770d4781fc99961d39b41ad0773d77debf189'),
 'IMAGE_PIN':(16666624,'efe6fb316f30b4132641abee6b60876f7b40f5ecc07b77b8271aea398ad33299'),
 'NATIVE_REPORT_PIN':(227184,'9675b275ec9e5d7f1dbc81297756bc58c6a79b4d678670d901cf4377a3f18267')}
 for name,value in replacements.items():
  m=re.search(rb'^'+name.encode()+rb'=[^\n]+\n',updated,re.M);assert m;line=(name+'=('+str(value[0])+','+json.dumps(value[1])+')\n').encode();updated,e=edit(updated,m[0],line);be.append(e)
 updated,e=edit(updated,b'instructions=213070,units_planned=64',b'instructions=213096,units_planned=64');be.append(e)
 updated,e=edit(updated,b'Read completed e157e693 highrank lowprecision source113/native65 in full; no execution or new qualification.',b'Read completed new78728 cat-stack-rrelu source113/native65 in full; no execution or new qualification.');be.append(e)
 inv=updated
 for e in reversed(be):inv=inv.replace(e['after'].encode(),e['before'].encode())
 assert inv==binder;ast.parse(updated);put(out/'READ_COMPLETE_NATIVE_BINDING.v2.py',updated)
 copied={}
 for name in ['JOIN_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','RUN_JOIN_ONCE.py']:
  raw=(q.controls/name).read_bytes();ast.parse(raw);copied[name]=put(out/name,raw)
 result=dict(schema='heptatorch.cat-stack.complete-v1-v2-control-inverses.v1',old_worker=dict(**pin(old),source=old.decode()),new_worker=dict(**pin(new),source=new.decode()),worker_edits=changes,old_binding_reader=dict(**pin(binder),source=binder.decode()),new_binding_reader=dict(**pin(updated),source=updated.decode()),binding_reader_edits=be,unchanged_controls=copied,all_original_numeric_stages_and_comparator_unchanged=True,all_original_transport_terminal_assertions_unchanged=True,all_original_90_120_150_2GiB_limits_unchanged=True,old_reference32_not_rerun=True,new_observation='public grad_fn name/type against existing fixed reference; normal temporary Node lifetime',cat_stack_next_functions_qualification=False,native_executed=False)
 put(out/'COMPLETE_CONTROL_INVERSES.json',enc(result));print(json.dumps(dict(status='PASS_COMPLETE_CONTROL_INVERSES_AND_AST_ONLY',worker=pin(new),binding_reader=pin(updated),inverse=pin(enc(result))),sort_keys=True))
if __name__=='__main__':main()
