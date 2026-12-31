#!/usr/bin/env python3
"""Finite real mutations of complete archived data, without editing the artifact."""
import argparse,copy,gzip,json,os,struct,sys,types,zlib
from pathlib import Path
from REPLAY975 import need,pin,parse,enc,lines,load,single_gzip,ReplaySession,Context,ArchiveOutput
from REPLAY_BINDING import Archive

class ReadOnlyCAS:
    def __init__(self,storage,path):self.reader=storage.Reader(path)
    def get(self,row):return self.reader.get(row['sha256'],row['length'])
    def put(self,raw):
        h=pin(raw)['sha256'];need(self.reader.get(h,len(raw))==raw,'complete CAS binding');return h

class OverlayPath:
    def __init__(self,path,replace):self.path=Path(path);self.replace=replace
    def __truediv__(self,n):return OverlayPath(self.path/n,self.replace)
    def read_bytes(self):return self.replace.get(str(self.path),self.path.read_bytes())
    def read_text(self):return self.read_bytes().decode()


def audit(root):
    root=Path(root);n=root/'native/native-root/native975';r=n/'actual-numerical';cmp=n/'ready/comparison'
    repo=root/'reference/references/reference-binding/reference-inputs/repository'
    strict=load(cmp/'adapters.py','neg_strict');fixtures=load(cmp/'fixtures.py','neg_fixture');cases=fixtures.prepare(repo)
    scopes=strict.prepare(repo,cases,parse((cmp/'ORIGINAL_INPUTS.json').read_bytes()))
    wire=scopes.support.load('tests/differentiable_view_native_review/protocol.py','neg_wire')
    storage=scopes.support.load('tests/rankn_views/owner_cas.py','neg_cas')
    original=scopes.original_run.main.__globals__;support=original['s']
    observer=support.load('tests/rankn_views/observer.py','neg_observer')
    refs={x['id']:x for x in lines(single_gzip((root/'reference/references/reference-binding/actual-original731/observations.jsonl.gz').read_bytes(),32<<20))}
    image_sha=parse((r/'REPORT.json').read_bytes())['cold']['native']['sha256'];rows=[]
    def reject(name,fn):
        try:fn()
        except (AssertionError,ValueError,KeyError,IndexError,zlib.error,EOFError) as e:
            rows.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)[:700]));return
        raise AssertionError('negative not rejected: '+name)
    def one_case(target,mutate=None,wire_mutate=None):
        ctx=object.__new__(Context);ctx.role='original731';ctx.path=r/'original731';ctx.support=support;ctx.observer=observer
        ctx.image_sha=image_sha;ctx.cas=ReadOnlyCAS(storage,ctx.path/'owner-cas');ctx.session_census=[]
        ctx.wire=types.SimpleNamespace(**vars(wire));ctx.wire.Session=lambda b,directory,address_limit=None:ReplaySession(ctx,b,directory,address_limit)
        ReplaySession.exchange=wire.transport.OwnerSession.exchange;ReplaySession.receive=wire.transport.OwnerSession.receive
        ctx.constructor=lambda binary,path,cas,wire,observer:ctx.make_run(path,cas,wire,observer)
        batch=target//16;run=ctx.make_run(ctx.path/f'batch-{batch:04d}')
        if wire_mutate:wire_mutate(run.session)
        run.call([],label='initialize')
        answer=None
        for i in range(batch*16,target+1):
            sample=cases.legacy[i];reference=refs[sample['id']]
            if i==target and mutate:sample,reference=mutate(copy.deepcopy(sample),copy.deepcopy(reference))
            execute=original['gradient'].execute if 'gradient'in sample else original['native'].execute
            answer=execute(run,sample,reference,i)
        return answer
    target=next(i for i,s in enumerate(cases.legacy) if refs[s['id']]['results'][0]['snapshot']['numel']>0 and 'gradient'not in s)
    grad=next(i for i,s in enumerate(cases.legacy) if 'gradient'in s)
    need(one_case(target)['status']=='PASS' and one_case(grad)['gradient_input'] is True,'two real original positive replay baselines')
    def wrong_bool(s,ref):
        z=ref['results'][0]['snapshot'];raw=bytearray.fromhex(z['logical_hex']);raw[0]^=1;z['logical_hex']=raw.hex();return s,ref
    def wrong_shape(s,ref):ref['results'][0]['snapshot']['shape']=[123];return s,ref
    def wrong_gradient(s,ref):ref['gradient_states']['leaf']['identity']['requires_grad']=False;return s,ref
    def wrong_source(s,ref):
        raw=bytearray.fromhex(s['tensors'][0]['physical_hex']);raw[0]^=1;s['tensors'][0]['physical_hex']=raw.hex();return s,ref
    reject('literal_Bool_result_byte',lambda:one_case(target,wrong_bool))
    reject('complete_output_geometry',lambda:one_case(target,wrong_shape))
    reject('original_input_byte_request',lambda:one_case(target,wrong_source))
    reject('original_gradient_leaf_identity',lambda:one_case(grad,wrong_gradient))
    reject('raw_request_wire_byte',lambda:one_case(0,wire_mutate=lambda s:setattr(s,'requests_raw',b'X'+s.requests_raw[1:])))
    reject('truncated_response_wire',lambda:one_case(0,wire_mutate=lambda s:setattr(s,'responses_raw',s.responses_raw[:15])))
    def bad_status(s):
        b=bytearray(s.responses_raw);struct.pack_into('<Q',b,16+24,7);s.responses_raw=bytes(b);s.responses.raw=bytes(b)
    reject('actual_response_nonzero_status',lambda:one_case(0,wire_mutate=bad_status))
    reject('Owner_transport_pid',lambda:one_case(0,wire_mutate=lambda s:s.owner_rows[0].__setitem__('pid',s.pid+1)))
    reject('Owner_actual_live_flag',lambda:one_case(0,wire_mutate=lambda s:s.owner_rows[0].__setitem__('live',0)))
    casroot=r/'original731/owner-cas';manifest_path=next((casroot/'owners').glob('*.json'));manifest=parse(manifest_path.read_bytes())
    def cas_read(overlays):
        c=storage.Reader(casroot);c.root=OverlayPath(casroot,overlays);return c.get(manifest['sha256'],manifest['bytes'])
    block=casroot/'blocks'/(manifest['blocks'][0]+'.gz');raw=gzip.decompress(block.read_bytes());bad=bytearray(raw);bad[0]^=1
    reject('Owner_block_raw_SHA',lambda:cas_read({str(block):gzip.compress(bytes(bad),mtime=0)}))
    changed=copy.deepcopy(manifest);changed['bytes']+=1
    reject('Owner_complete_length',lambda:cas_read({str(manifest_path):enc(changed)}))
    reject('gzip_complete_CRC',lambda:single_gzip(block.read_bytes()[:-5]+b'\0'*5,65536))
    reject('gzip_trailing_member',lambda:single_gzip(block.read_bytes()+gzip.compress(b'x'),65536))
    reject('gzip_truncated_extent',lambda:single_gzip(block.read_bytes()[:-1],65536))
    # Shared original document predicates reject missing populations before any native code.
    expected=parse((cmp/'EXPECTED_SOURCE.json').read_bytes());actual=expected['ci_binding']['actual_lock'];lock=expected['ci_binding']['source_lock']
    A=Archive(root,Path(__file__).parent/'FIXED_CHECKOUT_CONTROLS')
    scope=dict(__name__='negative_ci_admission',__file__=str(cmp/'CI_ADMISSION.py'),need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile((cmp/'CI_ADMISSION.py').read_bytes(),scope['__file__'],'exec'),scope)
    wrong=copy.deepcopy(lock);wrong['counts']['units_planned']=63
    reject('original_64_unit_population',lambda:scope['api_verify_ci_endpoint'](A.take,wrong,actual))
    wrong=copy.deepcopy(actual);wrong['native']['sha256']='0'*64
    reject('wrong_actual_native_image_pin',lambda:scope['api_verify_ci_endpoint'](A.take,lock,wrong))
    bad_row=dict(actual['source_index']);bad_row['sha256']='0'*64
    reject('archive_member_full_pin',lambda:A.take(bad_row))
    termination=parse((r/'original731/resources/termination.json').read_bytes());limits=(r/'original731/resources/child-limits.txt').read_text()
    need(str(24<<20) in limits and termination['exit_code']==0,'positive recorded resource limit')
    def original_limit(text):
        line=next(x for x in text.splitlines() if x.startswith('Max address space'))
        need(line.split()[-3:-1]==[str(24<<20)]*2,'actual child allocation limit')
    reject('original24MiB_resource_bound',lambda:original_limit(limits.replace(str(24<<20),str(32<<20))))
    return dict(schema='heptatorch.native975.archive-boundary-tests.v1',status='PASS_ARCHIVE_REPLAY_BOUNDARY_NEGATIVES',
                positive_original_replays=2,negative_controls=rows,source_native_execution=False,Torch_executed=False,
                artifact_files_modified=False,new_native_qualification=None)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
    sys.dont_write_bytecode=True;active=[True];blocked=[]
    def guard(e,a):
        if not active[0]:return
        bad=e in ('subprocess.Popen','os.fork','os.system','os.posix_spawn','os.posix_spawnp') or e.startswith('os.exec') or e.startswith('socket.connect')
        if e=='open':
            p,m,f=a;bad|=isinstance(f,int) and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND));bad|=isinstance(m,str) and any(x in m for x in 'wax+')
            bad|=isinstance(p,(str,bytes)) and os.fsdecode(p).startswith('/proc/')
        bad|=e=='import' and (a[0]=='torch' or str(a[0]).startswith('torch.'))
        bad|=e in ('os.mkdir','os.remove','os.rmdir','os.rename','os.link','os.symlink','os.chmod','os.utime')
        if bad:blocked.append(e);raise PermissionError(('archive test forbidden effect',e))
    sys.addaudithook(guard)
    try:r=audit(args.root)
    finally:active[0]=False
    need(not blocked,'zero forbidden effects');r['forbidden_effect_attempts']=blocked
    Path(args.output).write_bytes(enc(r));print(json.dumps({'status':r['status'],'negative_controls':len(r['negative_controls'])}))
if __name__=='__main__':main()
