#!/usr/bin/env python3
"""Replay original complete application comparisons and wire validators on exact CI records."""
import argparse,ast,hashlib,json,os,subprocess,sys,time,types,zipfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(rows):
    d={}
    for k,v in rows:need(k not in d,'duplicate JSON key');d[k]=v
    return d
def parse(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('nonfinite JSON')))
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def put(root,name,raw):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    need(p.read_bytes()==raw,'whole original output readback');return dict(path=str(p),**pin(raw))
def load(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def pure(raw,names,extra=None):
    t=ast.parse(raw);nodes=[]
    for name in names:
        hits=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(hits)==1,'one complete original pure function');nodes+=hits
    d=dict(hashlib=hashlib,json=json,Path=Path,PurePosixPath=PurePosixPath)
    if extra:d.update(extra)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<whole-original-pure-functions>','exec',dont_inherit=True,optimize=0),d)
    return types.SimpleNamespace(**d)
class Archive:
    def __init__(self,z,manifest,root,local):
        self.z=z;self.rows=manifest['members'];self.root=root;self.local=local
    def raw(self,n):
        need(n in self.rows,'original archive member: '+n);b=self.z.read(n);need(pin(b)==ident(self.rows[n]),'original full SHA: '+n);return b
    def doc(self,n):return parse(self.raw(n))
    def name(self,p):
        q=PurePosixPath(p);root=PurePosixPath(self.root);need(q.is_relative_to(root)and '..'not in q.parts,'exact original artifact locator');return q.relative_to(root).as_posix()
    def row(self,r):
        path=Path(r['path'])
        if path.is_relative_to(self.local):_,b=self.observe(path)
        else:b=self.raw(self.name(r['path']))
        need(pin(b)==ident(r),'whole actual row');return b
    def extract(self,prefix,exclude=()):
        names=[n for n in self.rows if n.startswith(prefix+'/')and not any(n.startswith(prefix+'/'+x+'/')for x in exclude)]
        for n in names:put(self.local,n,self.raw(n))
        return self.local/prefix
    def observe(self,path):
        n=Path(path).relative_to(self.local).as_posix();b=self.raw(n);need(Path(path).read_bytes()==b,'local byte-exact archive copy')
        return dict(path=self.root+'/'+n,**pin(b)),b
def api(A):
    base='capacity-api112/result';R=A.doc(base+'/REPORT.json');q=A.doc(base+'/REQUEST.ready.json')
    original=parse((HERE/'inputs/API_ORIGINAL_PLAN.json').read_bytes())
    need(type(original)is list and len(original)==112 and q['cases']==original,'all original112 case values and order')
    probe=A.extract(base+'/probe')
    m=pure((HERE/'inputs/current110_capacity_api112.py').read_bytes(),['need','pin','unique','parse','complete_result'],dict(observe=A.observe,read=A.row))
    r,validation=m.complete_result(probe,q,A.raw(base+'/worker.stdout'),A.raw(base+'/worker.stderr'))
    need(R['api_result']==r and R['complete_actual_validation']==validation and R['status']=='PASS_CURRENT110_ORIGINAL112_DEFAULT_OUTPUT_API_CASES','entire actual API aggregate agrees')
    need(R['passed']==112 and R['actual_native_children']==112 and R['original18_complex_cases_passed']==18 and R['full_SOURCE_admission']is None,'actual API exact population and scope')
    refuses=A.doc(base+'/REFUSAL_CHECKS.json');need(len(refuses)==14 and all(x['status']=='PASS_EXPECTED_REFUSAL'for x in refuses),'all14 original API refusal checks')
    return dict(status='PASS_ORIGINAL112_BOTH_PUBLIC_ENTRIES',cases=112,public_outputs=224,complex_cases=18,native_children=112,original_refusals=14,complete_original_result=pin(A.raw(base+'/probe/REPORT.json')),complete_validation=validation)
def copy_fixed(A,family,out,refs):
    base='capacity-'+family+'/result';R=A.doc(base+'/REPORT.json');count=112 if family=='copy112'else 208
    need(R['status']=='PASS_COMPLETE_ORIGINAL_NATIVE_COMPARISON'and R['case_count']==count and R['comparison_passed']==count and R['error']is None,'complete original comparison actually passed')
    actualraw=A.row(R['actual']);planraw=A.row(R['plan']);comparisonraw=A.row(R['comparison'])
    actual,plan,comparison=map(parse,(actualraw,planraw,comparisonraw))
    originalraw=(HERE/'inputs'/(family.upper()+'_PLAN.json')).read_bytes();original=parse(originalraw)
    inv=parse(A.row(R['plan_relation']))
    need(inv['original_whole_utf8'].encode()==originalraw and inv['current_whole_utf8'].encode()==planraw
         and inv['original']==pin(originalraw)and inv['current']==pin(planraw)and len(inv['edits'])==1,'full original-to-executed plan relation')
    e=inv['edits'][0];before=e['before_utf8'].encode();after=e['after_utf8'].encode();at=e['offset']
    need(originalraw[at:at+len(before)]==before and originalraw[:at]+after+originalraw[at+len(before):]==planraw
         and planraw[:at]+before+planraw[at+len(after):]==originalraw,'complete plan forward and inverse')
    changed=dict(original);changed['owner_path']=plan['owner_path'];need(plan==changed and original['cases']==plan['cases'],'only explicit owner locator differs')
    P=pure((HERE/'inputs/current110_capacity_copy_fixed.py').read_bytes(),['need','validate_native_actual','validate_comparison'])
    facts=P.validate_native_actual(actual,plan,family)
    need(P.validate_comparison(comparison,plan,comparison['reference'],R['actual'],R['plan'],family),'every original comparison case passed')
    ref=refs/(family.upper()+'_TORCH.original.json');refraw=ref.read_bytes()
    need(pin(refraw)==ident(comparison['reference']),'complete actual historical Torch reference')
    roleout=out/family;roleout.mkdir()
    actualfile=roleout/'ACTUAL.original.json';planfile=roleout/'PLAN.original.json';comparefile=roleout/'COMPARE_REPLAY.json'
    put(roleout,actualfile.name,actualraw);put(roleout,planfile.name,planraw)
    command=[sys.executable,'-I','-S','-B',str(HERE/'inputs'/(family.upper()+'_COMPARE.py')),'--reference',str(ref),'--actual',str(actualfile),'--plan',str(planfile),'--output',str(comparefile)]
    started=time.monotonic();p=subprocess.run(command,capture_output=True,timeout=30,env={'PATH':''},cwd=roleout)
    process=dict(argv=command,env={'PATH':''},cwd=str(roleout),timeout_seconds=30,exit_code=p.returncode,stdout=put(roleout,'COMPARE.stdout',p.stdout),stderr=put(roleout,'COMPARE.stderr',p.stderr),elapsed_seconds=time.monotonic()-started,native_processes_started=False)
    put(roleout,'PROCESS.json',enc(process));need(p.returncode==0 and p.stderr==b'','original comparator successful pure replay')
    replay=parse(comparefile.read_bytes());relocations={}
    for key in('reference','actual','plan'):
        need(ident(replay[key])==ident(comparison[key]),'exact comparator '+key+' bytes')
        relocations[key]=dict(recorded=comparison[key]['path'],local=replay[key]['path'])
        replay[key]=comparison[key]
    need(replay==comparison,'all original comparator result fields and cases identical')
    need(facts==R['actual_observation']and R['native_execution']is True and R['Torch_execution']is False and R['full_SOURCE_admission']is None,'unchanged worker and finite scope')
    return dict(status='PASS_COMPLETE_ORIGINAL_COMPARATOR_REPLAY',population=count,full_cases_equal=True,raw_refusals=448 if family=='copy112'else None,original_comparison=pin(comparisonraw),replayed_comparison=pin(comparefile.read_bytes()),explicit_locator_relations=relocations,worker_predicates=facts,process=process)
def sgd(A,out):
    base='capacity-sgd-lifecycle/result';R=A.doc(base+'/REPORT.json');custody=A.doc(base+'/CUSTODY.json')
    need(R['status']=='PASS_CURRENT110_SGD112_AND_LIFECYCLE52'and R['named_passed']==112 and R['lifecycle_passed']==52 and R['actual_native_processes']==164 and len(R['groups'])==4,'complete original164')
    need(R['historical_H_job_completion_claimed']is False and R['full_SOURCE_admission']is None
         and R['original32_qualification']is None and R['original276_qualification']is False,'no inherited scope')
    directory=A.extract(base,exclude=('candidate110',))
    original=HERE/'originals';C=load((original/'tests/integrated_compat_r53_v1/common.py').read_bytes(),'common',original/'tests/integrated_compat_r53_v1/common.py')
    sys.modules['common']=C
    V=load((original/'tests/integrated_compat_r53_v1/verify.py').read_bytes(),'_original_suite',original/'tests/integrated_compat_r53_v1/verify.py')
    page=load((original/'tests/page_cursor_native_r53_v1/run.py').read_bytes(),'_original_wire',original/'tests/page_cursor_native_r53_v1/run.py')
    frozen=parse((original/'tests/integrated_compat_r53_v1/FROZEN_INPUTS.json').read_bytes());plans=parse((original/'tests/integrated_compat_r53_v1/FIXED_PLANS.json').read_bytes())['suites']
    expected=parse((original/'tests/integrated_sgd_names_r54_v1/EXPECTED.json').read_bytes());plan=expected['plan']
    need(len(plan)==56 and expected['total']==expected['passed']==56 and expected['status']=='PASS','entire original56 expected')
    roles=['client14','canonical-client14'];order=[(kind,role,n)for kind,n in[('named',56),('lifecycle',26)]for role in roles]
    need([(x['kind'],x['role'],x['total'])for x in R['groups']]==order,'all original four groups/order')
    checks=[];frames=0
    for saved,(kind,role,n)in zip(R['groups'],order):
        rel=base+'/'+kind+'-'+role;local=A.local/rel
        stdout=A.raw(base+'/'+kind+'-'+role+'.stdout');stderr=A.raw(base+'/'+kind+'-'+role+'.stderr')
        need(stderr==b''and saved['process']['timeout_seconds']==600 and saved['process']['exit_code']==0
             and saved['process']['stdout_EOF']is saved['process']['stderr_EOF']is True and not saved['process']['timed_out'],'whole original group process/resources')
        if kind=='named':
            r=A.doc(rel+'/REPORT.json');need(r['plan']==plan and r['total']==r['passed']==len(r['cases'])==56 and r['status']=='PASS','whole named population')
            need(r['native']==custody['native']and r['build_report']==custody['build_report']and r['source_index']==custody['source_index']and r['limits']==custody['limits'],'exact same actual endpoint')
            need(r['reference_provenance']==expected['reference_provenance']and r['runner']==pin(A.raw(base+'/original-repository/tests/integrated_sgd_names_r54_v1/run.py')),'fixed original worker and reference')
            need(r['complete_ci65_machine64_recomputed']is True and r['historical_H_job_completion_claimed']is False
                 and r['full_SOURCE_admission']is r['original32_qualification']is None,'actual machine gate, no SOURCE transfer')
            traces=[]
            for case,observed,reference in zip(plan,r['cases'],expected['cases']):
                need(observed['case']==reference['case']==case and observed['status']=='PASS'
                     and observed['matches_reference']is observed['native_obligations_valid']is True
                     and observed['observation']==reference['observation'],'all complete original named observations')
                need(A.doc(rel+'/'+case['name']+'.json')==observed,'whole original per-case record')
                trace=C.trace_record(page,local/case['name'],custody['native'])
                trace['directory']=A.root+'/'+rel+'/'+case['name']
                need(trace==observed['transport'],'entire original named wire and terminal record')
                traces.append(trace)
            need(r['native_processes']==len(traces)==56 and r['native_frame_pairs']==sum(x['completed_frames']for x in traces),'complete named frame counts')
            lines=[parse(x)for x in stdout.splitlines()]
            need(lines[:-1]==[dict(case=x['case']['name'],status=x['status'])for x in r['cases']]and lines[-1]=={k:r[k]for k in('mode','status','passed','total','native_processes','native_frame_pairs')},'full named stdout')
            need(traces==saved['whole_original_transports'],'all named saved transports identical')
            result=dict(status='PASS',passed=56,total=56,frames=r['native_frame_pairs'])
        else:
            spec=next(x for x in frozen['suites']if x['name']=='sgd26')
            rolefiles={k[len(role)+1:]:v for k,v in custody['files'].items()if k.startswith(role+'/')}
            result=V.suite(local,spec,plans['sgd26'],rolefiles,custody['native'],frozen,page)
            need(result['status']=='PASS'and result['passed']==result['total']==26 and not result['failures'],'original lifecycle suite full replay')
            r=A.doc(rel+'/report.json');lines=[parse(x)for x in stdout.splitlines()]
            need(len(lines)==27 and lines[:-1]==[dict(case=x['case']['name'],status=x['status'],error=x.get('error',x.get('process_or_trace_error')))for x in r['cases']]
                 and lines[-1]=={k:r[k]for k in('status','passed','total','frames')},'full lifecycle stdout')
            for trace in result['native_processes']:
                localtrace=Path(trace['directory']).relative_to(A.local).as_posix()
                trace['directory']=A.root+'/'+localtrace
            need(result['native_processes']==saved['whole_original_transports'],'every lifecycle original wire/terminal identical')
            need(r['numerical_oracle']=='independent exact dyadic arithmetic'and r['storage_lifetime_oracle']=='native weak lock and all eight Storage metadata words'and r['tensor_arithmetic']=='HIA native commands','entire original lifecycle oracles')
            result=dict(status='PASS',passed=26,total=26,frames=result['capture_frames'])
        need(saved['status']=='PASS'and saved['passed']==n and saved['native_processes']==n,'exact aggregate counts')
        frames+=result['frames'];checks.append(dict(kind=kind,role=role,**result))
    need(frames==R['native_frame_pairs'],'all actual164 frame totals')
    return dict(status='PASS_ORIGINAL_NAMED112_LIFECYCLE52_ARCHIVE_REPLAY',named=112,lifecycle=52,native_processes=164,frames=frames,groups=checks,full_original_comparisons=True,new_native_processes_started=False)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--zip',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--references',type=Path,required=True)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated archive replay')
    need(not a.output.exists(),'fresh output');a.output.mkdir();start=time.monotonic()
    manifest=parse(a.manifest.read_bytes())
    with zipfile.ZipFile(a.zip)as z:
        c=parse(z.read('_capacity-collection/REPORT.json'));need(c['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6'and int(c['run_id'])==52901716347,'one exact repaired CI')
        A=Archive(z,manifest,c['root'],a.output/'original');A.local.mkdir()
        results={'api112':api(A)}
        for family in('copy112','fixed208'):results[family]=copy_fixed(A,family,a.output,a.references)
        results['sgd164']=sgd(A,a.output)
    report=dict(schema='r56.capacity.repaired.original-applications-replay.v1',status='PASS_ALL_ORIGINAL_APPLICATION_REPLAYS',head=c['head'],run_id=52901716347,results=results,new_native_processes_started=False,Torch_execution=False,full_SOURCE_admission=None,elapsed_seconds=time.monotonic()-start)
    row=put(a.output,'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,groups={k:v['status']for k,v in results.items()}),sort_keys=True))
if __name__=='__main__':main()
