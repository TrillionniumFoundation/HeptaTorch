"""Execute independent NG source proofs; constructor population remains HOLD."""
from pathlib import Path
import argparse,hashlib,json,os,stat,sys,time,traceback,types

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 parser=argparse.ArgumentParser(description=__doc__)
 for key in('basis','actual','previous','canonical','modules','output'):parser.add_argument('--'+key,type=Path,required=True)
 args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False);inputs={}
 def bind(p,pin=None):
  p=Path(p).absolute();s=p.stat();b=p.read_bytes();t=p.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
  assert stat.S_ISREG(s.st_mode)and all(getattr(s,x)==getattr(t,x)for x in fields)and(pin is None or sha(b)==pin)
  r=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(t.st_mode));assert str(p)not in inputs or inputs[str(p)]==r
  inputs[str(p)]=r;return b
 def module(p,name):
  m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
  exec(compile(bind(p),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
 at=time.monotonic();report=dict(schema='heptatorch.ng3951.command-source-increment.v1',native_executed=False,Torch_executed=False,runtime_qualification_transferred=False,original_numerical_assertions_modified=False)
 try:
  bind(Path(__file__).resolve());api=module(args.basis/'api.py','ng_increment_api');M,C,G,_=api.load(bind)
  raw={n:bind(getattr(args,n))for n in('actual','previous','canonical')}
  a,previous,h=(C.functions(raw[n])for n in('actual','previous','canonical'))
  mods={n:module(args.modules/(n+'.py'),'ng_increment_'+n)for n in('to_command_ng','lookup_ng','scan_postconditions_ng','predicates_ng')}
  proofs={}
  proofs['to_command']=mods['to_command_ng'].prove(raw['actual'],raw['previous'],raw['canonical'],C)
  proofs['lookup']=mods['lookup_ng'].prove(a,previous,h,G,M['lookup'])
  proofs['predicates']=mods['predicates_ng'].prove(a,previous,h,G,M,mods['scan_postconditions_ng'])
  controls=[]
  def reject(name,call):
   try:call()
   except (AssertionError,ValueError,TypeError)as e:controls.append(dict(name=name,status='REJECTED',error=repr(e)));return
   raise ValueError('negative control accepted: '+name)
  bad=dict(a);needle=b'  v2:u64 = const() {"value":0}\n';assert bad['rankn_previous_public_node'].count(needle)==1
  bad['rankn_previous_public_node']=bad['rankn_previous_public_node'].replace(needle,needle+b'  injected_write:u64 = call(v0,v2,v2) {"function":"putw"}\n',1)
  reject('lookup_writer_injection',lambda:mods['lookup_ng'].successful_lookup_is_read_only(bad,G))
  bad_basic=dict(a);needle=b'  v3:u64 = const() {"value":4}\n';assert bad_basic['ranknmmad3128_dtype'].count(needle)==1
  bad_basic['ranknmmad3128_dtype']=bad_basic['ranknmmad3128_dtype'].replace(needle,b'  v3:u64 = const() {"value":2}\n',1)
  reject('basic_dtype2_guard_mutation',lambda:mods['scan_postconditions_ng'].whole_zero(bad_basic,G,'scanad3845_basic','scanad3845_geometry'))
  bad_view=dict(a);needle=b'  a248:u64 = const() {"value":4}\n';assert bad_view['scanad3845_view_state'].count(needle)==1
  bad_view['scanad3845_view_state']=bad_view['scanad3845_view_state'].replace(needle,b'  a248:u64 = const() {"value":2}\n',1)
  reject('view_dtype2_guard_mutation',lambda:mods['scan_postconditions_ng'].whole_zero(bad_view,G,'scanad3845_view_state','u1542_rankn_adview_geometry_valid'))
  bad_alias=dict(a);alias='scanad3845_previous_public_node';bad_alias[alias]=a[alias].replace(b' effects(read,write,trap)',b' effects(read,trap)',1);assert bad_alias[alias]!=a[alias]
  reject('whole_lookup_alias_inverse',lambda:mods['lookup_ng'].prove(bad_alias,previous,h,G,M['lookup']))
  reject('whole_current_source_identity',lambda:mods['to_command_ng'].prove(raw['actual']+b'\n',raw['previous'],raw['canonical'],C))
  assert len(controls)==5
  report.update(status='PASS_INDEPENDENT_INCREMENT_WITH_POPULATION_HOLD',proofs=proofs,negative_controls=controls,function_counts=dict(actual=len(a),previous=len(previous),canonical=len(h)),full_source33_admission='HOLD',remaining='Complete original16/resource7 opcode-to-constructor-to-kind provenance, including same-frame temporary nodes; owner snapshots alone are insufficient.',full_pytorch_rewrite_complete=False)
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 try:
  for p,r in list(inputs.items()):bind(p,r['sha256'])
  report['all_inputs_unchanged']=True
 except BaseException as e:report.update(status='FAIL',input_error=repr(e),all_inputs_unchanged=False)
 report.update(elapsed_seconds=time.monotonic()-at,argv=sys.argv,python_executable=sys.executable,python_version=sys.version,inputs=inputs)
 data=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with(args.output/'report.json').open('xb')as f:f.write(data);f.flush();os.fsync(f.fileno())
 summary={k:report[k]for k in('status','elapsed_seconds','native_executed','all_inputs_unchanged')};summary['report']=dict(bytes=len(data),sha256=sha(data))
 if 'error'in report:summary['error']=report['error']
 else:summary.update(to_command_cases=192,conditional_predicate_cases=24,negative_controls=5,full_source33_admission='HOLD')
 with(args.output/'summary.json').open('x')as f:json.dump(summary,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 print(json.dumps(summary,sort_keys=True));return int(report['status']=='FAIL')
if __name__=='__main__':raise SystemExit(main())
