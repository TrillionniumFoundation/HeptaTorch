#!/usr/bin/env python3
"""Read exact current3395 route closure and whole existing preparation receipts."""
import gzip, hashlib, json, os, re, shutil, sys, time, types
from pathlib import Path
OUT=Path('/tmp/HeptaTorch-joint3395-full35-route-completion-v1')
CURRENT=Path('/tmp/HeptaTorch-training-f32-joint3395-source-v1/source/aggregate.hepta')
CANONICAL=Path('/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository/tools/current_runtime/source/runtime.hepta')
DISPATCH=Path('/tmp/HeptaTorch-joint3395-full35-route-inspection-v1/repository/tools/current_runtime/successor_image16_v1/command_dispatch.py')
ROOTS=('int64mm2962_publish','publish_tensor','f64sgd2971_selected','rankn_descriptor_valid','ranknf64suffix_graph','rankndetach3227_candidate','halfclone2806_selected','rankn_previous_public_node','public_node','valid','scalar_previous_command_argument','tensor_dtype')
OLD_ROOTS=('public_f64_binary','valid','public_node','publish_tensor','scalar_previous_command_argument','command_argument','command','binary','typed_fill','typed_command','to_command','dtype_audit')
def need(value,message):
    if not value: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def enc(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(path):
    need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical actual input path')
    a=path.stat();raw=path.read_bytes();b=path.stat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(a.st_nlink==1 and all(getattr(a,k)==getattr(b,k) for k in fields),'whole unchanged single-link input')
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),physical={k:getattr(b,k) for k in fields})
def main():
    started=time.monotonic()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated original source interpreter')
    need(sys.version_info[:2]==(3,12),'exact CPython3.12 source semantics')
    os.umask(0o022)
    mem=[x.split() for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')]
    need(len(mem)==1 and mem[0][2]=='kB' and int(mem[0][1])*1024 >= 2<<30 and shutil.disk_usage('/tmp').free >= 2<<30,'two GiB source-only startup reserves')
    need(not OUT.exists(),'create-only independent source inspection')
    source,source_id=physical(CURRENT);old,old_id=physical(CANONICAL);dispatch,dispatch_id=physical(DISPATCH)
    need((len(source),sha(source))==(11117635,'fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795'),'whole actual3395 source')
    need(sha(old)=='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c','whole canonical800 source')
    need((len(dispatch),sha(dispatch))==(33843,'753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5'),'whole original source parser')
    mod=types.ModuleType('_current3395_route_completion_original_dispatch')
    mod.__file__=str(DISPATCH);sys.modules[mod.__name__]=mod
    exec(compile(dispatch,str(DISPATCH),'exec',dont_inherit=True,optimize=0),mod.__dict__)
    current=mod.functions(source);canonical=mod.functions(old)
    need((len(current),len(canonical))==(3395,800),'whole current and canonical populations')
    calls={name:set(x.decode() for x in re.findall(rb'"function":"([A-Za-z_][A-Za-z_0-9]*)"',body)) for name,body in current.items()}
    closures={}
    for root in ROOTS:
        need(root in current,'all exact required current roots present: '+root)
        seen=set();todo=[root];external=set()
        while todo:
            name=todo.pop()
            if name in seen: continue
            seen.add(name)
            for child in calls[name]:
                if child in current: todo.append(child)
                else: external.add(child)
        closures[root]=dict(functions=sorted(seen),external=sorted(external))
    names=set().union(*(set(v['functions']) for v in closures.values()))
    selected={n:dict(body=current[n].decode(),bytes=len(current[n]),sha256=sha(current[n]),callees=sorted(calls[n])) for n in sorted(names)}
    need(all(n in canonical for n in OLD_ROOTS),'all exact canonical comparison roots present')
    historical={n:dict(body=canonical[n].decode(),bytes=len(canonical[n]),sha256=sha(canonical[n])) for n in OLD_ROOTS}
    source_before={str(p):q for p,q in ((CURRENT,source_id),(CANONICAL,old_id),(DISPATCH,dispatch_id))}
    for p in (CURRENT,CANONICAL,DISPATCH):need(physical(p)[1]==source_before[str(p)],'all complete sources unchanged')
    receipt_paths=[
      Path('/tmp/HeptaTorch-joint3395-full35-cold-bridge-v1/actual-profile/profile.json'),
      Path('/tmp/HeptaTorch-joint3395-full35-cold-bridge-v1/actual-profile/admission.json'),
      Path('/tmp/HeptaTorch-joint3395-full35-preparation-v1/report.json'),
      Path('/tmp/HeptaTorch-joint3395-full35-preparation-v1/prepare-original206/process.json'),
      Path('/tmp/HeptaTorch-joint3395-full35-preparation-v1/prepare-original206/request.json'),
      Path('/tmp/HeptaTorch-joint3395-full35-preparation-v1/prepare-original206/runner.stdout'),
      Path('/tmp/HeptaTorch-joint3395-full35-preparation-v1/prepare-original206/runner.stderr')]
    prepared=Path('/tmp/HeptaTorch-joint3395-full35-prepared-v1')
    need(prepared.is_dir(),'actual complete206 preparation root')
    receipt_paths.extend(sorted(prepared.glob('*.json')))
    receipt_paths=sorted(set(receipt_paths))
    receipts={}
    for path in receipt_paths:
        raw,p=physical(path)
        need(len(raw)<=32<<20,'bounded individual full source receipt')
        receipts[str(path)]=dict(identity=p,encoding='utf-8',content=raw.decode('utf-8'))
    for path in receipt_paths:need(physical(path)[1]==receipts[str(path)]['identity'],'all original complete receipts unchanged')
    need(receipts[str(receipt_paths[0])]['identity']['bytes']>=0,'nonempty receipt inventory')
    OUT.mkdir()
    closure=dict(schema='heptatorch.actual3395.complete-route-closure.v1',status='SOURCE_INSPECTION_ONLY',
      current_source=source_id,canonical_source=old_id,parser=dispatch_id,roots=closures,
      selected=selected,canonical=historical,all_complete_sources_unchanged=True,native_executed=False,Torch_executed=False)
    custody=dict(schema='heptatorch.actual3395.existing-cold-and-preparation-receipts.v1',status='WHOLE_BYTE_COPIES_ONLY',
      receipts=receipts,all_existing_receipts_unchanged=True,no_old_process_restarted=True,native_executed=False,Torch_executed=False)
    outputs={}
    for name,value in (('route-closure.json',closure),('complete-existing-receipts.json',custody)):
        raw=enc(value);(OUT/name).write_bytes(raw);z=gzip.compress(raw,mtime=0);(OUT/(name+'.gz')).write_bytes(z)
        outputs[name]=dict(bytes=len(raw),sha256=sha(raw),gzip=dict(path=str(OUT/(name+'.gz')),bytes=len(z),sha256=sha(z)))
    report=dict(schema='heptatorch.actual3395.route-completion-export.v1',status='PASS_COMPLETE_SOURCE_AND_RECEIPT_READBACK',
      complete_current_functions=len(current),complete_canonical_functions=len(canonical),selected_functions=len(selected),
      original_complete_receipts=len(receipts),outputs=outputs,source_inputs=source_before,
      all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False,
      elapsed_seconds=time.monotonic()-started)
    (OUT/'report.json').write_bytes(enc(report))
    print(json.dumps({k:v for k,v in report.items() if k!='source_inputs'},sort_keys=True),flush=True)
if __name__=='__main__':main()
