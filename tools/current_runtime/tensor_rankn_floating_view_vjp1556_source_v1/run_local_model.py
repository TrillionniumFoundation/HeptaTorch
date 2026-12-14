#!/usr/bin/env python3
"""Finite whole-HIA model; preserve every complete transaction Owner.

No native compiler, Torch reference, process launch or remote H operation.
The observer below reads Owner bytes before/after the unchanged step function.
No HIA helper, numerical instruction or allocation is replaced.
"""
from pathlib import Path
import argparse,hashlib,json,sys,time,zlib
import model_harness as h
from hia_owner_model import need,pin
from recipes import rows

HERE=Path(__file__).resolve().parent
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def deny(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','socket.connect'):raise RuntimeError('local model only: '+event)
    if event=='import'and args and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('no Torch')
def write(path,data):
    with path.open('xb')as f:f.write(data)
    need(path.read_bytes()==data,'whole local saved '+str(path))
    return dict(path=path.name,**pin(data))
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--indices',default='all');p.add_argument('--late',action='store_true');args=p.parse_args()
    args.output.mkdir(mode=0o700,exist_ok=False);sys.addaudithook(deny)
    aggregate=(HERE/'source-v4/aggregate.hepta').read_bytes();owners=(HERE/'owners.hepta').read_bytes()
    need(pin(aggregate)['sha256']=='447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7','whole exact1556')
    need(pin(owners)['sha256']=='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e','unchanged complete Owner source')
    selected=rows()if args.indices=='all'else[rows()[int(i)]for i in args.indices.split(',')]
    original_step=h.step;completed=[];all_owners={};current=[]
    def retain(owner):
        raw=bytes(owner.data);ident=pin(raw);key=ident['sha256']
        if key not in all_owners:
            compressed=zlib.compress(raw,9);name=key+'.owner.zlib';file=write(args.output/name,compressed)
            need(zlib.decompress(compressed)==raw,'complete Owner compression roundtrip')
            all_owners[key]=dict(owner_serial=owner.serial,whole=ident,compressed=file,codec='single-zlib')
        return dict(owner_serial=owner.serial,alive=owner.alive,whole=ident)
    def observe_step(program,owner,commands,tail=b''):
        before=retain(owner);returned,reply=original_step(program,owner,commands,tail)
        after=retain(returned);current.append(dict(before=before,after=after,request_hex=reply['request_hex'],response_hex=reply['response_hex']))
        return returned,reply
    h.step=observe_step
    for row in selected:
        started=time.monotonic();current.clear()
        record=h.run_case(row,aggregate,owners)
        record['whole_transaction_Owners']=list(current);record['candidate']=pin(aggregate)
        record['no_HIA_helper_substitution']=True;record['no_Torch_no_native_no_H']=True
        file=write(args.output/('case-%02d.json'%row['index']),js(record));completed.append(dict(index=row['index'],dtype=row['base']['dtype'],domain=row['implementation_domain'],record=file,transactions=len(current)))
        print(json.dumps(dict(index=row['index'],dtype=row['base']['dtype'],status='PASS_LOCAL_WHOLE_HIA_MODEL_ONLY',seconds=time.monotonic()-started,record=file),sort_keys=True),flush=True)
    late=[]
    if args.late:
        for index in (24,36):
            current.clear();record=h.late_refusal(rows()[index],aggregate,owners);record['whole_transaction_Owners']=list(current)
            file=write(args.output/('late-%02d.json'%index),js(record));late.append(dict(index=index,record=file))
            print(json.dumps(dict(late_index=index,status='PASS_LOCAL_REAL_LATE_ROLLBACK_ONLY',record=file),sort_keys=True),flush=True)
    report=dict(schema='heptatorch.floating-view-vjp1556.local-model.v1',status='PASS_SELECTED_FINITE_MODEL_ONLY',candidate=pin(aggregate),original_Owner_source=pin(owners),cases=completed,late_refusals=late,whole_Owners=list(all_owners.values()),HIA_helper_substitution=False,reference_or_native_qualification=False,full_derivative_qualification=False)
    file=write(args.output/'report.json',js(report));print(json.dumps(dict(report=file,cases=len(completed),unique_whole_Owners=len(all_owners),no_native_no_reference_qualification=True),sort_keys=True),flush=True)
if __name__=='__main__':main()
