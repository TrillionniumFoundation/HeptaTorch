"""All 124 constructor proofs, original controls and unrestricted-read controls."""
from pathlib import Path
import argparse,collections,hashlib,json,os,re,sys,time,types

ACTUAL='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
FULL='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235'
PREVIOUS_PROOF='003b3c6e63a7639b330861211645e634de2f25aa5cd59fe35762a4f663c6ef2c'
OLD_PROJECTION='47f3759ffbcd6f96464de9ad4717aa6488abea62e30597c2755c7050506c600d'

def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for name in ('basis','artifact','modules','population','projection','previous-proof','output'):
  p.add_argument('--'+name,type=Path,required=True)
 args=p.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
 assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
 started=time.monotonic();inputs={}
 def read(path,pin=None):
  path=Path(path).absolute();a=path.stat();raw=path.read_bytes();b=path.stat()
  assert (a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)
  assert pin is None or sha(raw)==pin
  row=dict(bytes=len(raw),sha256=sha(raw),mode=b.st_mode&511)
  assert str(path)not in inputs or inputs[str(path)]==row
  inputs[str(path)]=row;return raw
 def load(path,name):
  raw=read(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
 def dump(name,obj):
  raw=(json.dumps(obj,sort_keys=True,indent=2)+'\n').encode();path=out/name
  with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
  assert path.read_bytes()==raw
  return dict(path=name,bytes=len(raw),sha256=sha(raw))
 read(Path(__file__))
 api=load(args.basis/'api.py','unrestricted_v2_original_api');M,C,G,contents=api.load(read)
 original=read(args.projection/'ssa_kind_projection_original.py',OLD_PROJECTION)
 derived=read(args.projection/'ssa_kind_projection_unrestricted.py')
 change=json.loads(read(args.projection/'source-change.json'))
 assert change['old']['sha256']==sha(original)and change['new']['sha256']==sha(derived)
 inverse=derived
 for row in reversed(change['edits']):
  at=row['offset'];before=bytes.fromhex(row['before_hex']);after=bytes.fromhex(row['after_hex']);assert inverse[at:at+len(after)]==after
  inverse=inverse[:at]+before+inverse[at+len(after):]
 assert inverse==original
 projection=load(args.projection/'ssa_kind_projection_unrestricted.py','unrestricted_v2_projection')
 names=('kind_contracts_ng','integer_kind_error_ng','compiled_callgraph_ng','asstrided_request_domain_ng','resource_request_domain_ng','constructor_controls_ng')
 mods={n:load(args.modules/(n+'.py'),'unrestricted_v2_'+n)for n in names}
 actual=read(args.artifact/'runtime.hepta',ACTUAL);aggregate=read(args.artifact/'full-aggregate.hepta',FULL)
 previous=json.loads(read(args.previous_proof,PREVIOUS_PROOF))
 proof=mods['kind_contracts_ng'].prove(aggregate,actual,G,projection,mods['integer_kind_error_ng'],mods['compiled_callgraph_ng'])
 assert proof['contracts']==previous['contracts']and set(proof['proofs'])==set(previous['proofs'])
 assert proof['all_contract_callers']==previous['all_contract_callers']
 assert set(proof['unresolved_scan_callers'])==set(previous['unresolved_scan_callers'])=={'publiccumprod3844_float_tensor','publiccumsum3595_float_tensor'}
 assert proof['descriptor_read_induction_premises']==[]
 old_reads=collections.Counter((x['function'],x['read']['block'],x['read']['instruction'])for x in previous['descriptor_read_induction_premises'])
 rows=[dict(function=n,read=row)for n,p in proof['proofs'].items()for row in p['proof']['unrestricted_descriptor_reads']]
 new_reads=collections.Counter((x['function'],x['read']['block'],x['read']['instruction'])for x in rows)
 assert old_reads==new_reads and sum(new_reads.values())==43 and len(new_reads)==13
 assert all(x['read']['domain']==[(0,(1<<64)-1)]for x in rows)
 for name,pf in proof['proofs'].items():
  assert pf['proof']['status']=='PASS_ALL_PROJECTED_CALL_ARGUMENTS_EXCLUDE_SCAN'and pf['proof']['queue_exhausted']
  assert pf['proof']['actual_sha256']==previous['proofs'][name]['proof']['actual_sha256']
 result=dict(schema='heptatorch.ng-constructor-unrestricted-read-proof.v2',status='PASS_ALL_124_CONSTRUCTORS_WITHOUT_KIND_READ_ASSUMPTIONS',original_complete_constructor_result=proof,previous_full_proof_sha256=PREVIOUS_PROOF,whole_projection_inverse=True,unrestricted_descriptor_reads=rows,original43_premises_removed=43,descriptor_kind_induction_premises=[],same124_function_population=True,same25_parameter_contracts=True,same_complete_caller_population=True,memory_separation_proved=False,source33_qualified=False,native_executed=False)
 files=[dump('proof.json',result)]
 bodies=mods['compiled_callgraph_ng'].parse(aggregate)[0]
 population={str(path.relative_to(args.population)):read(path)for path in sorted(args.population.rglob('*'))if path.is_file()}
 am=mods['asstrided_request_domain_ng'];rm=mods['resource_request_domain_ng']
 controls=mods['constructor_controls_ng'].prove(bodies,G,projection,mods['integer_kind_error_ng'],am,rm,population)
 assert controls['cases']==14
 files.append(dump('original-controls.json',controls))
 # These are stronger positive controls: both excluded scan values are
 # supplied at every former induction site without assuming their absence.
 adversarial=[]
 for (root,block,line),multiplicity in sorted(new_reads.items()):
  old=line.encode();assert bodies[root].count(old)==1
  for value in (63320,63321):
   lhs=line.split(' = ',1)[0];new=(lhs+' = const() {"value":'+str(value)+'}\n').encode()
   altered=dict(bodies);altered[root]=altered[root].replace(old,new)
   request=previous['proofs'][root]['proof']
   observed=projection.prove_calls(altered,G,root,request['parameter'],request['contracts'],domain=tuple(tuple(x)for x in request['input_domain']),integer_error=proof['integer_error_postcondition'])
   assert observed['status']=='PASS_ALL_PROJECTED_CALL_ARGUMENTS_EXCLUDE_SCAN'and not observed['descriptor_kind_induction_reads']
   adversarial.append(dict(function=root,block=block,original_multiplicity=multiplicity,read_value=value,before_hex=old.hex(),after_hex=new.hex(),original_body_sha256=sha(bodies[root]),mutated_body_sha256=sha(altered[root]),proof=observed))
 assert len(adversarial)==26
 files.append(dump('unrestricted-read-controls.json',dict(status='PASS_ALL_26_FORCED_SCAN_READ_CONTROLS',cases=26,rows=adversarial,native_executed=False)))
 # A descriptor read forwarded to a kind writer must remain unsafe. This
 # catches the previous implicit NONSCAN assumption in an independent sink.
 source=b'''fn direct(s:mutbuf,n:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,n:u64)
  p:u64 = call(s,n) {"function":"dptr"}
  forty:u64 = const() {"value":40}
  where:u64 = int.add.wrap(p,forty)
  kind:u64 = call(s,where) {"function":"getw"}
  result:u64 = call(s,kind) {"function":"sink"}
  ret(result)
end
'''
 direct=projection.prove_calls({'direct':source},G,'direct',-1,{'sink':1})
 assert direct['status']=='HOLD_UNBOUNDED_OR_SCAN_KIND_ARGUMENT'and not direct['descriptor_kind_induction_reads']and len(direct['failures'])==1
 files.append(dump('direct-read-sink-control.json',dict(status='PASS_UNRESTRICTED_READ_CANNOT_DISCHARGE_KIND_SINK',source=source.decode(),source_sha256=sha(source),proof=direct,native_executed=False)))
 for path,pin in list(inputs.items()):assert read(path)==Path(path).read_bytes()and inputs[path]==pin
 report=dict(status=result['status'],inputs=inputs,inputs_unchanged=True,files=files,functions=124,contracts=25,original43_read_premises_removed=43,unique_sites=13,original_controls=14,forced_scan_read_controls=26,direct_read_sink_control=1,guard_source_and_budgets_unchanged=True,native_source_unchanged=True,source33_qualified=False,native_executed=False,elapsed_seconds=time.monotonic()-started)
 dump('report.json',report);print(json.dumps({k:v for k,v in report.items()if k not in('inputs','files')},sort_keys=True))
if __name__=='__main__':main()
