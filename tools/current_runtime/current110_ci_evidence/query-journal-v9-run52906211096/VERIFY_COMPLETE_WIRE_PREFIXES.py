#!/usr/bin/env python3
"""Pure full-byte audit of archived v9 native/replay streams; no native execution."""
import argparse, collections, hashlib, json, struct, zipfile
from pathlib import Path

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def exact(f,n):
    b=f.read(n);need(len(b)==n,"whole declared frame");return b
def frame(f,magic):
    h=exact(f,16);need(h[:8]==magic,"original wire magic")
    n=struct.unpack_from('<Q',h,8)[0];need(n<=16*1024*1024,"bounded frame")
    return h+exact(f,n)
def prefix(z,a,b):
    count=0;ha=hashlib.sha256()
    with z.open(a) as af,z.open(b) as bf:
        while True:
            bb=bf.read(1<<20)
            if not bb: break
            aa=af.read(len(bb));need(aa==bb,"whole replay prefix equals original native "+b)
            count+=len(bb);ha.update(bb)
    return {"bytes":count,"sha256":ha.hexdigest(),"equal":True,"entire_original_equal":z.getinfo(a).file_size==count}
def audit_stream(z,p,inventory):
    names=('frames.jsonl','requests.frames.bin','responses.frames.bin')
    hashes={n:hashlib.sha256() for n in names};lengths={n:0 for n in names}
    histogram=collections.Counter();statuses=collections.Counter();count=0;last=None
    with z.open(p+'frames.jsonl') as lines,z.open(p+'requests.frames.bin') as rq,z.open(p+'responses.frames.bin') as rs:
        for line in lines:
            need(line.endswith(b'\n'),"whole jsonl record")
            q=json.loads(line);count+=1;need(q['frame']==count,"all sequential original frames")
            request=frame(rq,b'HTOWNR01');response=frame(rs,b'HTOWNS01')
            need(pin(request)==q['request'] and pin(response)==q['response'],"entire request/response row pins")
            need(len(response)>=48 and struct.unpack_from('<Q',response,40)[0]==q['status'],"actual wire status equals row")
            for n,b in zip(names,(line,request,response)):hashes[n].update(b);lengths[n]+=len(b)
            statuses[str(q['status'])]+=1;body=request[16:]
            if len(body)>=64 and body[:8]==b'HTINSP01' and struct.unpack_from('<Q',body,32)[0]==96:
                histogram['%d/%d'%struct.unpack_from('<QQ',body,48)]+=1
            last=q
        tails={}
        for n,f in (('requests.frames.bin',rq),('responses.frames.bin',rs)):
            b=f.read(16*1024*1024+17);need(len(b)<=16*1024*1024+16 and f.read(1)==b'',"bounded complete in-flight tail")
            hashes[n].update(b);lengths[n]+=len(b);tails[n]={**pin(b),'hex':b.hex()}
        for n in names:
            need({'bytes':lengths[n],'sha256':hashes[n].hexdigest()}=={k:inventory[p+n][k]for k in ('bytes','sha256')},"full source file matches independently audited inventory")
    tname=p+'transport.json';complete=tname in z.namelist()
    if complete:
        t=json.loads(z.read(tname));need(t['attempted_frames']==t['completed_frames']==count and t['exit_code']==0 and t['clean_eof'] and t['process_stopped'] and not t['cleanup_errors'] and t['error'] is None,"complete actual original transport")
        need(all(x['bytes']==0 for x in tails.values()),"no tail on completed transport")
        for n in names:need(t[n]=={k:inventory[p+n][k]for k in ('bytes','sha256')},"whole transport source identity")
        need(t['stderr']['bytes']==t['stdout_after_responses']['bytes']==0,"original complete empty auxiliary streams")
    return {'prefix':p,'complete_transport':complete,'completed_frame_pairs':count,'last_row':last,'status_counts':dict(statuses),'opcode96_query_action_counts':dict(sorted(histogram.items())),'full_files':{n:{'bytes':lengths[n],'sha256':hashes[n].hexdigest()}for n in names},'in_flight_tails':tails}
def main():
    a=argparse.ArgumentParser();a.add_argument('--archive',type=Path,required=True);a.add_argument('--inventory',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
    need(not q.output.exists(),'fresh report');v=q.archive.stat();invraw=q.inventory.read_bytes();inv=json.loads(invraw)
    need(inv['archive']=={'bytes':239660211,'sha256':'163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'} and inv['file_count']==14396 and inv['complete_bytes']==1182770078,'exact whole archive inventory')
    h=hashlib.sha256()
    with q.archive.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    need(q.archive.stat().st_size==inv['archive']['bytes'] and h.hexdigest()==inv['archive']['sha256'],'whole original archive')
    result={}
    with zipfile.ZipFile(q.archive) as z:
        for role in ('matching','canonical'):
            batches=[]
            for batch in range(3):
                p='original3043-%s/result/actual/batches/%04d/'%(role,batch)
                native=audit_stream(z,p+'native/',inv['files']);replay=audit_stream(z,p+'replay/',inv['files'])
                compares={n:prefix(z,p+'native/'+n,p+'replay/'+n)for n in ('frames.jsonl','requests.frames.bin','responses.frames.bin')}
                need(replay['completed_frame_pairs']<=native['completed_frame_pairs'],'bounded replay cutoff')
                need(native['complete_transport'] and replay['complete_transport']==(batch<2),'actual third replay incomplete only')
                batches.append({'batch':batch,'native':native,'replay':replay,'full_replay_prefix_comparisons':compares})
            worker=json.loads(z.read('original3043-%s/result/WORKER_PROCESS.json'%role))
            result[role]={'batches':batches,'worker_process':worker,'original_complete_qualification':None}
    need(v==q.archive.stat(),'archive metadata unchanged')
    out={'schema':'heptatorch.owner-v9.complete-wire-prefix-audit.v1','status':'PASS_ARCHIVED_PREFIX_AUDIT_ONLY','run':52906211096,'inventory':pin(invraw),'roles':result,'native_executed':False,'inner_owner_xz_redecoded':False,'original3043_qualification':None}
    raw=enc(out);q.output.parent.mkdir(parents=True,exist_ok=True);q.output.write_bytes(raw)
    print(json.dumps({'status':out['status'],'report':pin(raw),'frames':{r:[(b['native']['completed_frame_pairs'],b['replay']['completed_frame_pairs'])for b in result[r]['batches']]for r in result}},sort_keys=True))
if __name__=='__main__':main()
