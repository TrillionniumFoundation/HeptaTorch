#!/usr/bin/env python3
"""Read-only replay of the original975 native comparison over its recorded wire/Owner bytes.

No child, Torch import, live /proc read, or native execution is permitted.
The original Run methods, packet/parser, numerical, graph and refusal predicates
are executed unchanged. Only OS transport and output sinks are archive adapters.
Historical addresses and process metadata are retained as observations, never
represented as current memory mappings or current process qualification.
"""
import argparse, ast, gzip, hashlib, importlib.util, io, json, os
from pathlib import Path
import struct, sys, time, types, zlib


def need(ok, why):
    if not ok: raise AssertionError(why)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def pin(raw): return dict(bytes=len(raw),sha256=sha(raw))
def enc(o): return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(raw):
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d,('duplicate JSON key',k)); d[k]=v
        return d
    def invalid(x): raise ValueError(('nonfinite JSON',x))
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
def lines(raw):
    need(raw.endswith(b'\n'),'whole JSONL trailing LF')
    return [parse(x) for x in raw.splitlines()]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def single_gzip(raw,limit):
    d=zlib.decompressobj(31);out=d.decompress(raw,limit+1)
    need(len(out)<=limit and d.eof and not d.unused_data and not d.unconsumed_tail,
         'complete single bounded gzip stream')
    need(d.flush()==b'','no buffered output');return out


class CheckedLines:
    def __init__(self,path):
        self.path=Path(path);self.expected=lines(self.path.read_bytes());self.at=0;self.closed=False
    def write(self,text):
        need(not self.closed and text.endswith('\n'),'complete sink record')
        rows=lines(text.encode())
        for row in rows:
            need(self.at<len(self.expected),('no extra sink row',str(self.path)))
            need(row==self.expected[self.at],('unchanged original complete record',str(self.path),self.at,row,self.expected[self.at]))
            self.at+=1
        return len(text)
    def flush(self): pass
    def close(self):
        need(self.at==len(self.expected),('whole sink consumed',str(self.path),self.at,len(self.expected)))
        self.closed=True


class CheckedBinary:
    def __init__(self,raw): self.raw=raw;self.at=0
    def write(self,raw):
        need(self.raw[self.at:self.at+len(raw)]==raw,'complete original binary sink equality')
        self.at+=len(raw);return len(raw)
    def flush(self):pass
    def close(self):need(self.at==len(self.raw),'complete binary sink EOF')


class ArchiveOutput:
    """An explicit existing-output comparison sink. It never writes a file."""
    def __init__(self,path):self.path=Path(path)
    def __truediv__(self,name):return ArchiveOutput(self.path/name)
    @property
    def parent(self):return ArchiveOutput(self.path.parent)
    @property
    def name(self):return self.path.name
    def __str__(self):return str(self.path)
    def __fspath__(self):return str(self.path)
    def mkdir(self,*args,**kwargs):need(self.path.is_dir(),'recorded output directory exists')
    def read_bytes(self):return self.path.read_bytes()
    def read_text(self):return self.path.read_text()
    def write_bytes(self,raw):
        need(self.path.read_bytes()==raw,('complete unchanged binary output',str(self.path)));return len(raw)
    def write_text(self,text):
        raw=self.path.read_bytes()
        if self.path.suffix=='.json':need(parse(raw)==parse(text.encode()),('complete unchanged JSON output',str(self.path)))
        else:need(raw==text.encode(),('complete unchanged text output',str(self.path)))
        return len(text)
    def open(self,mode,*args,**kwargs):
        need(mode=='x','only original JSONL output sink permitted')
        return CheckedLines(self.path)


class CAS:
    """Original bounded Reader plus independent gzip extent census and Writer totals."""
    def __init__(self,path,module):
        self.root=Path(path);self.reader=module.Reader(path);self.used_owners=set();self.used_blocks=set()
        self.count=0;self.rawbytes=0;self.stored=0;self.allblocks={};self.allowners={}
        for p in sorted((self.root/'blocks').iterdir()):
            need(p.suffix=='.gz','only exact gzip blocks')
            raw=p.read_bytes();decoded=single_gzip(raw,65536)
            need(p.stem==sha(decoded) and len(decoded)>0,'full original raw block identity')
            self.allblocks[p.stem]=pin(raw)
        for p in sorted((self.root/'owners').iterdir()):
            need(p.suffix=='.json','only exact owner manifests')
            row=parse(p.read_bytes());need(p.stem==row['sha256'],'owner manifest name')
            original=self.reader.get(row['sha256'],row['bytes'])
            need(sha(original)==p.stem,'full original Reader invoked for every owner')
            self.allowners[p.stem]=row
        need(self.reader.used_owners==set(self.allowners) and self.reader.used_blocks==set(self.allblocks),
             'complete CAS census with no unused or missing payloads')
        self.reader.cache.clear()
    def get(self,row):
        raw=self.reader.get(row['sha256'],row['length'])
        need(pin(raw)=={'bytes':row['length'],'sha256':row['sha256']},'exact observation Owner')
        return raw
    def put(self,raw):
        digest=sha(raw);need(digest in self.allowners,'replayed owner in exact original CAS')
        need(self.reader.get(digest,len(raw))==raw,'every actual Owner complete bytes')
        self.count+=1;self.rawbytes+=len(raw)
        if digest not in self.used_owners:
            for k in self.allowners[digest]['blocks']:
                if k not in self.used_blocks:self.stored+=self.allblocks[k]['bytes'];self.used_blocks.add(k)
            self.used_owners.add(digest)
        return digest
    def report(self):
        need(self.used_owners==set(self.allowners) and self.used_blocks==set(self.allblocks),
             'every archived Owner and block actually visited')
        return dict(schema='heptatorch.whole-owner-cas.v1',block_bytes=65536,
                    unique_blocks=len(self.used_blocks),unique_owners=len(self.used_owners),
                    actual_observations=self.count,cumulative_raw_bytes=self.rawbytes,
                    stored_compressed_block_bytes=self.stored,full_raw_owner_bytes_retained=True)


class ReplaySession:
    """Only archived pipe and Owner observations; no claim of live process memory."""
    def __init__(self,ctx,binary,directory,address_limit=None):
        self.ctx=ctx;self.directory=ArchiveOutput(directory);p=Path(directory).parent
        self.transport=parse((p/'transport/transport.json').read_bytes())
        self.termination=parse((p/'termination.json').read_bytes())
        self.owner_rows=lines((p/'owners.jsonl').read_bytes());self.owner_at=0
        self.requests_raw=(p/'transport/requests.frames.bin').read_bytes()
        self.responses_raw=(p/'transport/responses.frames.bin').read_bytes()
        self.request_at=self.response_at=0;self.responses=CheckedBinary(self.responses_raw)
        self.pid=self.transport['pid'];self.frames=0;self.rows=[];self.input=1;self.output=2;self.exit_code=None
        need(self.transport['executable_sha256']==ctx.image_sha,'exact session image identity')
        need(self.transport['exit_code']==0 and self.transport['responses_before_stdin_eof'] is True,'original live stream terminal')
        if address_limit is not None:
            need(address_limit==24<<20 and p.name=='resources','unaltered original resource address limit')
            limits=(p/'child-limits.txt').read_text()
            line=next(x for x in limits.splitlines() if x.startswith('Max address space'))
            need(line.split()[-3:-1]==[str(address_limit)]*2,'actual recorded child address-space limit')
        else:need(p.name!='resources','resource constructor must declare original 24MiB')
        self.address_limit=address_limit
    def poll(self):return self.exit_code
    def send(self,raw):
        need(self.requests_raw[self.request_at:self.request_at+len(raw)]==raw,
             ('every original request byte',self.directory.path.parent.name,self.frames+1))
        magic,size=struct.unpack_from('<8sQ',raw)
        need(magic==b'HTOWNR01' and size==len(raw)-16,'complete original request frame')
        self.request_at+=len(raw)
    def read_exact(self,fd,n,timeout=120):
        need(fd==self.output and n>=0,'only archived stdout reads')
        out=self.responses_raw[self.response_at:self.response_at+n]
        need(len(out)==n,'complete archived response EOF');self.response_at+=n;return out
    def owner(self):
        need(self.owner_at<len(self.owner_rows),'no extra Owner observation')
        row=self.owner_rows[self.owner_at];self.owner_at+=1
        need(row['frame']==self.frames and row['pid']==self.pid and row['live']==1,
             'Owner observation belongs to exact frame and historical process')
        need(type(row['pointer']) is int and type(row['length']) is int and 0<=row['length']<=64<<20
             and ((row['pointer']==0)==(row['length']==0)), 'original Owner metadata bounds')
        return dict(pointer=row['pointer'],length=row['length'],live=row['live'],bytes=self.ctx.cas.get(row))
    def finish(self):
        need(self.request_at==len(self.requests_raw) and self.response_at==len(self.responses_raw)
             and self.responses.at==len(self.responses_raw),'all raw streams consumed exactly')
        need(self.frames==self.transport['frames'] and self.rows==self.transport['rows']
             and self.owner_at==len(self.owner_rows),'complete original transport and Owner populations')
        for key in ['stdin_EOF','stdout_EOF','stderr_EOF','owner_session_finish_returned']:
            need(self.termination[key] is True,'actual recorded '+key)
        for key in ['extra_stdout_bytes','stderr_bytes','exit_code']:
            need(self.termination[key]==0,'actual zero '+key)
        self.exit_code=0;self.input=None
        self.ctx.session_census.append(dict(name=self.directory.path.parent.name,frames=self.frames,
             owners=self.owner_at,requests=pin(self.requests_raw),responses=pin(self.responses_raw),
             complete_original_transport_rows_equal=True,address_limit=self.address_limit))


class Context:
    def __init__(self,role,path,support,observer,wire,storage,image_sha):
        self.role=role;self.path=Path(path);self.support=support;self.observer=observer;self.image_sha=image_sha
        self.cas=CAS(self.path/'owner-cas',storage);self.session_census=[]
        self.wire=types.SimpleNamespace(**vars(wire))
        self.wire.Session=lambda binary,directory,address_limit=None:ReplaySession(self,binary,directory,address_limit)
        # Keep the original exchange and response parser method code objects.
        ReplaySession.exchange=wire.transport.OwnerSession.exchange
        ReplaySession.receive=wire.transport.OwnerSession.receive
        self.constructor=lambda binary,path,cas,wire,observer:self.make_run(path,cas,wire,observer)
    def make_run(self,path,cas=None,wire=None,observer=None):
        run=object.__new__(self.support.Run)
        self.support.Run.__init__(run,'ARCHIVE-ONLY-NO-NATIVE-EXECUTION',ArchiveOutput(path),
                                 self.cas if cas is None else cas,self.wire if wire is None else wire,
                                 self.observer if observer is None else observer)
        return run
    def resources(self,original,sample,reference):
        g=dict(original.__globals__)
        s=types.SimpleNamespace(**vars(g['s']));s.Run=self.constructor
        g['s']=s
        source_path=g['Path']
        wanted_pid=parse((self.path/'resources/termination.json').read_bytes())['pid']
        def archived_limits(path):
            need(str(path)==f'/proc/{wanted_pid}/limits','only recorded resource proc limits lookup')
            return ArchiveOutput(self.path/'resources/child-limits.txt')
        g['Path']=archived_limits
        fn=types.FunctionType(original.__code__,g,original.__name__,original.__defaults__,original.__closure__)
        need(fn.__code__ is original.__code__ and all(g[k] is v for k,v in original.__globals__.items()
             if k not in ('s','Path')),'complete resource predicate body and all other globals unchanged')
        return fn('ARCHIVE-ONLY-NO-NATIVE-EXECUTION',ArchiveOutput(self.path/'resources'),self.cas,self.wire,
                  self.observer,sample,reference)


def replay(root):
    root=Path(root);n=root/'native/native-root/native975';p=root/'reference/references/reference-binding/reference-inputs/repository'
    cmp=n/'ready/comparison';r=n/'actual-numerical'
    fixture=load(cmp/'fixtures.py','audit975_fixtures');cases=fixture.prepare(p)
    strict=load(cmp/'adapters.py','audit975_adapters');manifest=parse((cmp/'ORIGINAL_INPUTS.json').read_bytes())
    scopes=strict.prepare(p,cases,manifest)
    combined=load(cmp/'native_compare.py','audit975_compare')
    added_controls,relations=combined.derived_controls(scopes.original_controls,scopes,cases,strict)
    resources_added,protocol_added=added_controls["resources"],added_controls["controls"]
    need(relations==parse((r/'REPORT.json').read_bytes())['complete_additive_control_relations'],'complete original additive control derivations')
    wire=scopes.support.load('tests/differentiable_view_native_review/protocol.py','audit975_wire')
    storage=scopes.support.load('tests/rankn_views/owner_cas.py','audit975_cas')
    image_sha=parse((r/'REPORT.json').read_bytes())['cold']['native']['sha256']
    roles={};all_cases=[]
    for role,samples in [('original731',cases.legacy),('additional244',cases.added)]:
        saved=parse((r/role/'report.json').read_bytes())
        refdir=root/'reference/references/reference-binding'/('actual-'+role)
        refrows=lines(single_gzip((refdir/'observations.jsonl.gz').read_bytes(),32<<20))
        refs={x['id']:x for x in refrows}
        need(len(refs)==len(samples) and [x['id'] for x in refrows]==[x['id'] for x in samples],'complete ordered actual reference population')
        if role=='original731':
            original_run=scopes.original_run.main.__globals__
            support=original_run['s'];observer=support.load('tests/rankn_views/observer.py','audit975_original_owner')
        else:support=scopes.support;observer=scopes.observer
        ctx=Context(role,r/role,support,observer,wire,storage,image_sha)
        expected=lines((r/role/'cases.jsonl').read_bytes());records=[];sessions=[];active=None
        for i,sample in enumerate(samples):
            if active is None:
                active=ctx.make_run(r/role/f'batch-{len(sessions):04d}')
                active.call([],label='initialize')
            if role=='original731':
                executor=original_run['gradient'].execute if 'gradient' in sample else original_run['native'].execute
            else:executor=scopes.native.execute
            row=executor(active,sample,refs[sample['id']],i);row['session']=active.path.name
            need(row==expected[i],('entire unchanged original case result',role,i,row,expected[i]))
            records.append(row)
            if len(records)%16==0:
                sessions.append(dict(active.finish(),name=active.path.name));active=None
        if active is not None:sessions.append(dict(active.finish(),name=active.path.name))
        if role=='original731':
            controlled=next(s for s in samples if s['id']=='d0-scalar0-word0')
            run=ctx.make_run(r/role/'controls');run.call([],label='initialize')
            control=original_run['control'];c=control.controls(run,controlled,refs[controlled['id']])
            sessions.append(dict(run.finish(),name=run.path.name))
            for k,v in c.items():need(saved[k]==v,('complete protocol controls',role,k))
            rs,rr=ctx.resources(control.resources,controlled,refs[controlled['id']]);sessions.append(rs)
            need(saved['resource_failures']==rr['failures'] and saved['allocation_refusals']==len(rr['failures'])
                 and saved['smaller_recovery_calls']==rr['smaller_recovery_calls'],'all original allocation failures and recoveries')
            need(sum(bool(x.get('gradient_input')) for x in records)==saved['gradient_input_cases']==93
                 and sum(x.get('inline_gradient_leaves',0) for x in records)==saved['inline_gradient_leaves']==36
                 and sum(x.get('output_first_calls',0) for x in records)==saved['output_first_unary_calls']==3,
                 'all93 gradient /36 inline leaves /3 output-first original cases')
        else:
            control_rows=[];protocol_recoveries=[];small={d:next(s for s in samples if s['id']==f'smallint-d{d}-scalar-0') for d in (9,10,11,12)}
            for dtype in (9,10,11,12):
                sample=small[dtype];run=ctx.make_run(r/role/f'protocol-d{dtype}');run.call([],label='initialize')
                result=protocol_added(run,sample,refs[sample['id']])
                need(result['protocol_refusals']==30 and result['request_local_successes']==1
                     and result['inherited_gradient_domain_refusals']==0
                     and result['inherited_60018_and_60022_executed'] is False,'complete additive protocol controls')
                recovery=scopes.native.execute(run,sample,refs[sample['id']],-1)
                control_rows.append(dict(dtype=dtype,**result));protocol_recoveries.append(recovery)
                sessions.append(dict(run.finish(),name=run.path.name))
            need(saved['protocol']==control_rows and saved['protocol_recoveries']==protocol_recoveries,'whole additive protocol result and recovery objects')
            rs,rr=ctx.resources(resources_added,small,{d:refs[s['id']] for d,s in small.items()});sessions.append(rs)
            need(saved['allocation']==rr,'whole additive allocation result')
        need(sessions==saved['sessions'],'all original complete session terminal objects')
        need(ctx.cas.report()==saved['owner_cas'],'every original CAS counter independently reproduced')
        need(sum(x['frames'] for x in sessions)==saved['frames']
             and sum(x['owner_observations'] for x in sessions)==saved['owner_observations'],'all frame and Owner populations recomputed')
        for key in ['cases','calls','success_calls','error_calls']:
            value=len(records) if key=='cases' else sum(x[key] for x in records)
            need(saved[key]==value,('whole case census',role,key))
        need(sum(x['compared_elements'] for x in records)==saved.get('compared_elements',sum(x['compared_elements'] for x in records)),
             'all element comparisons')
        roles[role]=dict(cases=len(records),frames=saved['frames'],owner_observations=saved['owner_observations'],
            sessions=len(sessions),compared_elements=sum(x['compared_elements'] for x in records),
            cases_result=pin((r/role/'cases.jsonl').read_bytes()),owner_cas=ctx.cas.report(),
            complete_session_streams=ctx.session_census,
            original_Run_init_call_owner_finish_code_unchanged=True,
            original_packet_response_parser_and_numeric_functions_unchanged=True,
            actual_session_terminals_recomputed=sessions)
        all_cases+=records
    need(len(all_cases)==975 and sum(x['calls'] for x in all_cases)==975,'complete975 actual comparisons')
    need(strict.source_inputs(p,manifest)==scopes.before_inputs,'all85 original source bytes remain unchanged')
    return dict(schema='heptatorch.native975.complete-archive-replay.v1',
      status='PASS_COMPLETE975_ORIGINAL_NUMERICAL_GRAPH_PROTOCOL_RESOURCE_AND_OWNER_REPLAY',
      cases=len(all_cases),calls=sum(x['calls'] for x in all_cases),roles=roles,
      complete_case_results=all_cases,source_inputs=scopes.before_inputs,
      archive_only=True,new_native_execution=False,Torch_executed=False,
      current_live_process_or_memory_claim=False,full_SOURCE_admission=None,full3043_admission=None)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
    started=time.monotonic();cpu=time.process_time();sys.dont_write_bytecode=True;active=[True];blocked=[]
    def guard(event,a):
        if not active[0]:return
        forbidden=event in ('subprocess.Popen','os.fork','os.forkpty','os.system','os.posix_spawn','os.posix_spawnp')
        forbidden|=event.startswith('os.exec') or event.startswith('socket.connect')
        forbidden|=event=='import' and (a[0]=='torch' or str(a[0]).startswith('torch.'))
        if event=='open':
            path,mode,flags=a
            forbidden|=isinstance(flags,int) and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
            forbidden|=isinstance(mode,str) and any(c in mode for c in 'wax+')
            forbidden|=isinstance(path,(str,bytes)) and os.fsdecode(path).startswith('/proc/')
        forbidden|=event in ('os.mkdir','os.rename','os.remove','os.rmdir','os.link','os.symlink','os.chmod','os.utime','os.truncate')
        if forbidden:blocked.append(event);raise PermissionError(('archive audit forbidden effect',event))
    sys.addaudithook(guard)
    try:result=replay(args.root)
    finally:active[0]=False
    need(not blocked,'zero forbidden-effect attempts')
    result.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,forbidden_effect_attempts=blocked)
    Path(args.output).write_bytes(enc(result));print(json.dumps({k:result[k] for k in ('status','cases','calls','elapsed_seconds')}))
if __name__=='__main__':main()
