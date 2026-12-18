#!/usr/bin/env python3
"""Check the exact joint3324 and training3271 union without transferring qualification."""
import argparse,importlib.util,json,stat,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
import graft
def read(p):
 p=Path(p);a=p.lstat();graft.need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete physical input')
 b=p.read_bytes();c=p.lstat();graft.need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')),'stable complete physical input');return b
def load(path,name):
 raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);graft.need(read(path)==raw,'whole checker unchanged');return m
def compose(base,training,rankn):
 graft.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source checker')
 started=time.monotonic();lock=json.loads(read(HERE/'inputs-lock.json'));before={}
 for relative,pin in lock['files'].items():
  raw=read(ROOT/relative);graft.need(graft.pin(raw)==pin,'whole producer '+relative);before[str(ROOT/relative)]=pin
 raw=[read(p) for p in (base,training,rankn)];parents={str(p):graft.pin(x) for p,x in zip((base,training,rankn),raw)}
 candidate,proof=graft.generate(*raw);high=graft.bodies(raw[2],3324);current=graft.bodies(candidate,3368)
 common=load(ROOT/'tools/current_runtime/common2764_bool_bitwise_v1/compose.py','rankn_union_structure')
 checker=load(ROOT/common.CHECKER,'rankn_union_ssa')
 parser=load(ROOT/'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py','rankn_union_parser')
 calls=load(ROOT/'tools/current_runtime/rankn_matmul_current3082_v1/basis-call-checker.py','rankn_union_calls')
 for name,body in current.items():checker.check_function(name,body)
 parsed=parser.parse_source(candidate);graft.need(parsed['definitions']==current and not parsed['imports'] and not parsed['exports'],'complete strict standalone production parser')
 abi=calls.check_calls({k:v.decode() for k,v in high.items()},{k:v.decode() for k,v in current.items()})
 structure=common.structural(raw[2],candidate)
 forbidden=(b'"function":"putw"',b'"function":"put4"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',b'buffer.store(',b'buffer.store_bytes(',b'buffer.try_new(',b'owner.drop(')
 readonly={}
 for name in graft.READONLY:
  closure,ext=common.closure(current,[name],set());graft.need(not ext and all(not any(t in current[k] for t in forbidden) for k in closure),'whole readonly dispatch closure '+name);readonly[name]=closure
 graft.need(all(graft.pin(read(p))==v for p,v in {**before,**parents}.items()),'all full producer and parent bytes unchanged')
 return candidate,dict(status='PASS_COMPLETE_TRAINING_JOINT3368_SOURCE_ONLY',graft=proof,source=graft.pin(candidate),functions=3368,all_complete_inputs_unchanged=True,inputs=before,parents=parents,complete_internal_call_ABI_and_DAG=abi,structure=structure,readonly_selection_closures=readonly,strict_parser={k:parsed[k] for k in ('functions','blocks','instructions')},native_executed=False,Torch_executed=False,complete_parent_producers_regenerated=False,previous_numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('base','training','rankn','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();candidate,report=compose(a.base,a.training,a.rankn);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_bytes(candidate);(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','source','functions','elapsed_seconds')}),flush=True)
if __name__=='__main__':main()
