"""Verify the exact frozen producer against complete local input bytes.

The fixture maps only the 115 fixed remote identities to exact local files.
No H operation, compiler, linker, native program, or compatibility model runs.
"""
from pathlib import Path
import copy, hashlib, json, resource, runpy, signal, subprocess, sys, tempfile, time

HERE=Path(__file__).resolve().parent


def need(ok,message):
    if not ok:raise ValueError(message)


def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)


def fixture():
    D=runpy.run_path(str(HERE/'prepared/MATERIALIZE_COPY112_SOURCE110.py'))
    packet=json.loads((HERE/'prepared/PACKET.json').read_bytes())
    fact=json.loads((HERE/'prepared/LOCAL_DERIVATION.json').read_bytes())
    mapping={k:Path(v)for k,v in fact['local_fixture_map'].items()}
    calls=[]
    def read(e):
        b=mapping[e['path']].read_bytes()
        need(pin(b)=={k:e[k]for k in('bytes','sha256')},'whole fixed local fixture')
        calls.append(dict(e));return b
    return D,packet,mapping,read,calls


def budget_child():
    resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
    D,p,m,read,calls=fixture();start=time.monotonic()
    files,proof=D['derive'](read,p)
    need({n:pin(b)for n,b in files.items()}==D['EXPECTED_OUTPUTS'],'all121 complete frozen output bytes')
    need(len(files)==121 and len(m)==115 and len(proof['whole_input_rows'])==115 and len(calls)==230,'full production input/read/output population')
    for e in proof['whole_input_rows']:read(e)
    need(len(calls)==345 and proof['changed_members']==6 and proof['unchanged_members']==104 and len(proof['python_syntax_rows'])==43,'complete final read and43AST')
    signal.alarm(0)
    print(json.dumps(dict(status='PASS_ORIGINAL15CPU30ALARM256M_COMPLETE_PREWRITE',elapsed_seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,inputs=len(m),reads=len(calls),outputs=len(files),source_index=proof['source_index'],counts=proof['after_counts'],external_calls=proof['complete64_external_calls'],H_operations=0,native_executed=False),sort_keys=True),flush=True)


def main():
    D,p,m,read,calls=fixture();results=[]
    def reject(name,fn):
        start=time.monotonic()
        try:fn()
        except (ValueError,AssertionError,KeyError,TypeError)as e:results.append(dict(name=name,rejected=True,type=type(e).__name__,error=str(e),elapsed_seconds=time.monotonic()-start))
        else:raise ValueError('negative accepted '+name)
    for name,change in [
        ('extra-packet-field',lambda x:x.__setitem__('extra',None)),
        ('image-limit',lambda x:x['request']['limits'].__setitem__('image_bytes',16777217)),
        ('wrong-parent-source',lambda x:x['request']['source_index'].__setitem__('sha256','0'*64)),
        ('wrong-output-root',lambda x:x['request'].__setitem__('output',x['request']['output']+'-wrong')),
        ('changed-patch-bytes',lambda x:x.__setitem__('patch_utf8',x['patch_utf8']+' ')),
        ('changed-prepared-bytes',lambda x:x.__setitem__('prepared_relation_utf8',x['prepared_relation_utf8']+' ')),
    ]:
        pp=copy.deepcopy(p);change(pp);reject(name,lambda pp=pp:D['derive'](read,pp))
    for name,target in [('runtime','/runtime.hepta'),('unit28','/scan3920v1_28.hepta'),('canonical-tail','/canonical-client14/heptatorch/optim.py'),('actual-parent-report','/REPORT.json')]:
        def damaged(e,target=target):return read(e)+(b' 'if e['path'].endswith(target)else b'')
        reject('whole-input:'+name,lambda damaged=damaged:D['derive'](damaged,p))
    def run_rebound(name,field,change):
        pp=copy.deepcopy(p);value=json.loads(pp[field]);change(value);pp[field]=enc(value).decode()
        key='patch'if field=='patch_utf8'else'prepared_relation';pp['request'][key]=pin(pp[field].encode())
        saved=D['derive'].__globals__['FROZEN'];D['derive'].__globals__['FROZEN']=pp['request']
        try:reject(name,lambda:D['derive'](read,pp))
        finally:D['derive'].__globals__['FROZEN']=saved
    run_rebound('deep-missing-function','patch_utf8',lambda x:x['functions'].pop('retained_enable'))
    run_rebound('deep-runtime-offset','patch_utf8',lambda x:x['files']['source82/tools/current_runtime/source/runtime.hepta']['edits'][0].__setitem__('offset',0))
    def changed_function(x,side):
        e=x['functions']['gradient_get_public'];s=e[side+'_utf8'];s=s.replace('block zero()','block zero_changed()',1)
        e[side+'_utf8']=s;e[side]=pin(s.encode())
    run_rebound('deep-complete-function-before','patch_utf8',lambda x:changed_function(x,'before'))
    run_rebound('deep-complete-function-after','patch_utf8',lambda x:changed_function(x,'after'))
    run_rebound('deep-preserved-logical-not-population','patch_utf8',lambda x:x['preserved_logical_not_functions'].pop())
    run_rebound('deep-prepared-function-population','prepared_relation_utf8',lambda x:x['changed_functions'].pop())
    def wrong_relation(x):
        entry=next(e for e in x['members']if not e['changed']);entry['changed']=True
    run_rebound('deep-unchanged-member-relation','prepared_relation_utf8',wrong_relation)
    counters={}
    def final_changed(e):
        counters[e['path']]=counters.get(e['path'],0)+1;b=read(e)
        return b+(b' 'if e['path'].endswith('/scan3920v1_28.hepta')and counters[e['path']]==2 else b'')
    reject('mutation-on-final-full-reread',lambda:D['derive'](final_changed,p))
    inv=json.loads((HERE/'prepared/MATERIALIZER_WHOLE_INVERSE.json').read_bytes())
    current=(HERE/'prepared/MATERIALIZE_COPY112_SOURCE110.py').read_bytes()
    need(D['inverse'](inv,current)['edits']==6,'all six whole controller inverses')
    inverse_controls=[]
    for i in range(6):
        bad=copy.deepcopy(inv);bad['edits'][i]['whole_before']['sha256']='0'*64
        try:D['inverse'](bad,current)
        except ValueError as e:inverse_controls.append(dict(step=i,rejected=True,error=str(e)))
        else:raise ValueError('corrupt whole inverse accepted')
    io=[]
    with tempfile.TemporaryDirectory(prefix='copy112-create-only-',dir='/tmp')as td:
        parent=Path(td);stage=parent/'stage';stage.mkdir();D['write'](stage,'a/source.hepta',b'original\n')
        try:D['write'](stage,'a/source.hepta',b'changed\n')
        except FileExistsError:io.append(dict(name='existing-file',rejected=True))
        else:raise ValueError('existing file overwritten')
        outside=parent/'outside';outside.write_bytes(b'original');(stage/'link').symlink_to(outside)
        try:D['write'](stage,'link',b'changed')
        except ValueError:io.append(dict(name='symlink',rejected=True))
        else:raise ValueError('symlink followed')
        (stage/'link').unlink();target=parent/'target';target.mkdir()
        try:D['publish'](stage,target)
        except ValueError:io.append(dict(name='existing-directory',rejected=True))
        else:raise ValueError('existing directory replaced')
        target.rmdir();D['publish'](stage,target)
        need((target/'a/source.hepta').read_bytes()==b'original\n','atomic whole-source publication');io.append(dict(name='fresh-publish',passed=True))
    budget=json.loads((HERE/'prepared/LOCAL_BUDGET_PROCESS.json').read_bytes())
    need(budget['returncode']==0 and budget['stderr_utf8']=='','actual original-budget prewrite success')
    result=dict(schema='r54.copy112-autograd.local-materializer-checks.v1',status='PASS_COMPLETE_LOCAL_PREWRITE_AND_REFUSALS',positive=json.loads(budget['stdout_utf8']),negative_controls=results,inverse_controls=inverse_controls,filesystem_controls=io,original17_helpers_preserved=True,original14_limits=D['FROZEN']['limits'],H_operations=0,native_executed=False,full_SOURCE=None)
    put(HERE/'prepared/LOCAL_CHECKS.json',enc(result))
    print(json.dumps(dict(status=result['status'],negative_controls=len(results),inverse_controls=len(inverse_controls),filesystem_controls=len(io))),flush=True)


def budget_parent():
    argv=[sys.executable,'-I','-S','-B',str(Path(__file__).resolve()),'--budget-child'];start=time.monotonic()
    cp=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
    result=dict(argv=argv,returncode=cp.returncode,stdout_utf8=cp.stdout.decode(),stderr_utf8=cp.stderr.decode(),elapsed_seconds=time.monotonic()-start,timeout_seconds=35)
    put(HERE/'prepared/LOCAL_BUDGET_PROCESS.json',enc(result));print(json.dumps(result),flush=True)
    need(cp.returncode==0 and cp.stderr==b'','original budget child passed')


if __name__=='__main__':
    if sys.argv[1:]==['--budget-child']:budget_child()
    elif sys.argv[1:]==['--budget-parent']:budget_parent()
    else:main()
