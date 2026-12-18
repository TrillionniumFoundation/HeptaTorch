#!/usr/bin/env python3
"""Real native rank 5/64 optimizer group, geometry-hold and state lifetimes."""
import argparse,hashlib,importlib.util,json,math,os,signal,struct,traceback
from pathlib import Path
Q=lambda words:struct.pack('<'+'Q'*len(words),*words)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('binary','source','protocol','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    paths=[Path(__file__).resolve(),a.binary,a.source,a.protocol,a.protocol.parent.parent/'owned_sessions/client.py']
    inputs={str(p):pin(p.read_bytes()) for p in paths}
    assert pin(a.binary.read_bytes())=={'bytes':12660736,'sha256':'3d4e735a463a852a3d358c431de0e3337c1bf6befaf0621670d759e8681a6944'}
    assert pin(a.source.read_bytes())=={'bytes':11246732,'sha256':'c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb'}
    assert pin(a.protocol.read_bytes())['sha256']=='5b99b0e508c2093fe830e509fffbb46b709f65e85b669ab6d79a32d425aa95ac'
    spec=importlib.util.spec_from_file_location('rankn_lifecycle_wire',a.protocol);W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
    report={'schema':'heptatorch.owned-rankn-adam3427.lifecycle.v1','status':'RUNNING','native_executed':False,'Torch_executed_here':False,'full_pytorch_rewrite_complete':False,'cases':[],'frames':0,'exact_values':0}
    scalar=set()
    def save():(a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    def tensor(s,rank,values,requires=True):
        shape=[1]*(rank-1)+[len(values)];strides=[max(len(values),1)]*(rank-1)+[1]
        geo=Q([0,rank,0,len(values)]+shape+strides);raw=struct.pack('<'+'f'*len(values),*values)
        tid=s.run([(147,1,1,W.Payload(geo),len(geo),W.Payload(raw,4),len(raw))])[0]['value']
        if requires:s.run([(202,1,1,tid)])
        return tid
    def meta(s,t):
        if t in scalar:return dict(W.meta(s.run([(13,t)])[0]),full_header='scalar16')
        row=s.run([(202,1,2,t)])[0];h=list(struct.unpack('<14Q',row['payload'][:112]));rank=h[2]
        assert h[:2]==[1,0] and 5<=rank<=64 and len(row['payload'])==112+16*rank
        dims=list(struct.unpack('<'+'Q'*(2*rank),row['payload'][112:]));assert h[12] and h[13]==64+16*rank
        return {'rank':rank,'numel':h[3],'shape':dims[:rank],'strides':dims[rank:],'storage_offset':h[4],'storage_bytes':4*h[5],
          'storage_id':h[6],'version_id':h[7],'version':h[8],'requires_grad':h[9],'geometry_hold':h[12],'full_header':h}
    def values(s,t,want):
        row=s.run([(10,t)] if t in scalar else [(202,1,3,t)])[0]
        raw=struct.pack('<'+'f'*len(want),*want);assert row['payload']==raw,(row['payload'].hex(),raw.hex())
        report['exact_values']+=len(want)
    def cfg(amsgrad=1):return [W.bits(.125),0,0,0,0,amsgrad,0,0]
    def group(ids,mask=0,words=None):return Q([len(ids),mask]+(words or [0]*8)+ids)
    def create(s,ids=None,groups=None,amsgrad=1):
        groups=groups if groups is not None else [group(ids)]
        return s.run([(71,1,W.Payload(Q(cfg(amsgrad))),W.Payload(Q([len(groups)])+b''.join(groups)))])[0]['value']
    def fields(s,opt,g=0,p=0,count=4):
        ids=[r['value'] for r in s.run([(77,opt,g,p,j) for j in range(1,count+1)])]
        if ids[0]:scalar.add(ids[0])
        return ids
    def inv(s,opt,g=0,p=0):
        row=s.run([(76,opt,g,p)])[0];return list(struct.unpack('<'+'Q'*(len(row['payload'])//8),row['payload']))
    def seed(s,p,rank,data):
        g=tensor(s,rank,data,False);s.run([(92,p,g)]);return g
    def versions(s,ids):return [meta(s,t)['version'] for t in ids]
    def reject(s,commands,status):
        before=s.owner();actual,rows=W.parse(s.exchange(W.packet(commands)));assert actual==status and not rows,(actual,status);assert s.owner()==before
    def run_case(name,body):
        scalar.clear();row={'name':name,'status':'RUNNING'};report['cases'].append(row);save();s=None
        try:
            s=W.Session(a.binary,directory=a.output/name,address_limit=512<<20);report['native_executed']=True
            details=body(s);s.run([(53,)]);s.finish();row.update(status='PASS',details=details,frames=s.frames,exit_code=s.exit_code,all_responses_before_stdin_EOF=True);report['frames']+=s.frames
        except BaseException:
            row.update(status='FAIL',error=traceback.format_exc())
            if s is not None and s.poll() is None:
                os.kill(s.pid,signal.SIGKILL)
                try:s.finish(expected=-signal.SIGKILL)
                except BaseException:row['cleanup_error']=traceback.format_exc()
        save()
    for rank in (5,64):
        def lifetime(s):
            p=tensor(s,rank,[1.,-2.]);opt=create(s,[p]);before=meta(s,p)
            assert inv(s,opt)[1]==0 and fields(s,opt)==[0]*4
            s.run([(72,opt)]);assert meta(s,p)==before
            seed(s,p,rank,[8.,-4.]);s.run([(72,opt)]);st=fields(s,opt)
            assert len(set([p]+st))==5 and inv(s,opt)[1]==30
            ms=[meta(s,t) for t in [p]+st];assert len({m['storage_id'] for m in ms})==5 and len({m['version_id'] for m in ms})==5
            assert versions(s,[p]+st)==[1,1,1,2,1]
            values(s,p,[.875,-1.875]);values(s,st[3],[64.,16.])
            s.run([(73,opt,1)]);seed(s,p,rank,[2.,-1.]);s.run([(72,opt)])
            assert fields(s,opt)==st;values(s,p,[.84375,-1.84375]);values(s,st[3],[64.,16.])
            s.run([(73,opt,0),(72,opt)]);values(s,p,[.84375,-1.84375]);values(s,st[1],[0.,0.]);values(s,st[2],[0.,0.]);values(s,st[0],[3.])
            assert versions(s,[p]+st)==[3,3,3,6,3]
            s.run([(73,opt,1)]);snap=[meta(s,t) for t in [p]+st];s.run([(72,opt)]);assert [meta(s,t) for t in [p]+st]==snap
            ids=[(m['storage_id'],m['version_id']) for m in snap];holds=[m.get('geometry_hold') for m in snap]
            s.run([(33,0)]);np=s.run([(75,opt,0,0)])[0]['value'];ns=fields(s,opt)
            assert all(x!=y for x,y in zip([p]+st,[np]+ns,strict=True))
            after=[meta(s,t) for t in [np]+ns];assert [(m['storage_id'],m['version_id']) for m in after]==ids and [m.get('geometry_hold') for m in after]==holds
            s.run([(78,opt)]);values(s,ns[3],[64.,16.]);values(s,np,[.84375,-1.84375])
            return {'rank':rank,'lazy_None':True,'four_distinct_states':True,'defined_zero_updates':True,'None_preserves_state':True,'geometry_hold_survives_public_reset':True,'public_state_survives_optimizer_drop':True}
        run_case('rank'+str(rank)+'-state-lifetime-None-zero',lifetime)
        def groups(s):
            other=5 if rank==64 else 64;p=tensor(s,rank,[1.]);q=tensor(s,other,[1.]);r=tensor(s,rank,[2.])
            opt=create(s,groups=[group([p]),group([q],32,[0]*8)]);reject(s,[(77,opt,1,0,4)],7)
            seed(s,p,rank,[8.]);seed(s,q,other,[2.]);s.run([(72,opt)])
            ps=fields(s,opt);qs=fields(s,opt,1,count=3);assert inv(s,opt)[1]==30 and inv(s,opt,1)[1]==14
            s.run([(79,opt,W.Payload(group([r,r])))]);assert fields(s,opt)==ps and fields(s,opt,1,count=3)==qs
            s.run([(73,opt,1)]);seed(s,r,rank,[4.]);s.run([(72,opt)]);rs=fields(s,opt,2);assert fields(s,opt,2,1)==rs
            values(s,r,[1.75]);values(s,rs[0],[2.]);values(s,rs[3],[16.]);assert versions(s,[r]+rs)==[2,2,2,4,2]
            s.run([(73,opt,1)]);seed(s,r,rank,[1.]);s.run([(72,opt)]);values(s,r,[1.6875]);values(s,rs[0],[4.]);values(s,ps[3],[64.])
            bad=cfg(2);reject(s,[(71,1,W.Payload(Q(bad)),W.Payload(Q([1])+group([p])))],7)
            bad=cfg();bad[7]=1;reject(s,[(71,1,W.Payload(Q(bad)),W.Payload(Q([1])+group([p])))],7)
            return {'mixed_rank_groups':True,'ordinary_and_AMSGrad_groups':True,'duplicate_order_and_state_sharing':True,'add_group_preserves_older_states':True,'original_flag_refusals':True}
        run_case('rank'+str(rank)+'-groups-and-duplicates',groups)
        def mutable(s):
            p=tensor(s,rank,[1.]);opt=create(s,[p]);seed(s,p,rank,[8.]);s.run([(72,opt)]);st=fields(s,opt);mx=st[3]
            s.run([(201,1,1,mx,W.bits(-16.),0)]);values(s,mx,[-16.])
            s.run([(73,opt,1)]);seed(s,p,rank,[2.]);s.run([(72,opt)]);values(s,p,[.75]);values(s,mx,[4.]);assert meta(s,mx)['version']==3
            s.run([(201,1,1,mx,W.bits(float('nan')),0),(73,opt,1)]);seed(s,p,rank,[1.]);s.run([(72,opt)])
            for tid in (p,mx):
                row=s.run([(202,1,3,tid)])[0];assert math.isnan(struct.unpack('<f',row['payload'])[0])
            return {'public_maximum_is_mutable_real_state':True,'negative_maximum_recovers':True,'NaN_propagates':True}
        run_case('rank'+str(rank)+'-published-max-mutation-NaN',mutable)
    assert all(pin(Path(p).read_bytes())==want for p,want in inputs.items())
    report.update(status='PASS_RANKN_ADAM_LIFECYCLE' if all(c['status']=='PASS' for c in report['cases']) else 'FAIL_RANKN_ADAM_LIFECYCLE',inputs_unchanged=True,input_files=inputs,
      artifact_manifest={str(p.relative_to(a.output)):pin(p.read_bytes()) for p in sorted(a.output.rglob('*')) if p.is_file() and p.name!='report.json'})
    save();print(json.dumps({k:report[k] for k in ['status','frames','exact_values']}),flush=True);return int(report['status']!='PASS_RANKN_ADAM_LIFECYCLE')
if __name__=='__main__':raise SystemExit(main())
