#!/usr/bin/env python3
"""Prepare the original installed smoke and one unchanged reference case00."""
import ast, hashlib, json, os, resource, signal, time
from pathlib import Path

B=Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT=Path(__file__).resolve().parent
OLD=B/'precision/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1'
L=B/'root-lowp-highrank-native-v1/controls-e157-v3'
P=B/'owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package'
N=B/'source/adam-lowp-rankn-e157e693-native65-machine64-v1/nativee157e693-lowp-adam-rankn-local-v1'
PROFILE=dict(bytes=38681,sha256='7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8')
IMAGE=dict(bytes=16666624,sha256='186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
PASS='PASS_ACTUAL_NATIVE_UNIFIED_CLIENT_CASE00_ALL9_FIXED_TORCH_STAGES'

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def content(b):return {k:pin(b)[k] for k in ('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:need(f.write(b)==len(b),'whole create-only output')
    need(p.read_bytes()==b,'whole readback')
    return dict(path=str(p),content=pin(b))
def read(p,w):
    need(not any(x.is_symlink() for x in (p,*p.parents)),'ordinary input')
    b=p.read_bytes();need((len(b),pin(b)['sha256'])==w,'complete fixed input '+str(p))
    return b
def patch(raw,edits):
    t=raw.decode();steps=[]
    for a,b in edits:
        need(a!=b and t.count(a)==1,'unique exact source edit')
        t=t.replace(a,b);steps.append(dict(before=a,after=b))
    reverse=t
    for s in reversed(steps):
        need(reverse.count(s['after'])==1,'unique inverse')
        reverse=reverse.replace(s['after'],s['before'])
    need(reverse.encode()==raw,'whole controller inverse')
    ast.parse(t);compile(t,'<prepared>','exec')
    return t.encode(),dict(before=pin(raw),after=pin(t.encode()),before_utf8=raw.decode(),after_utf8=t,edits=steps,whole_forward_and_reverse=True)
def functions(raw):
    lines=raw.decode().splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode() for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)));started,cpu=time.monotonic(),time.process_time()
    out=ROOT/'validation-controls';need(not out.exists(),'new validation identity');out.mkdir()
    manifest_raw=(ROOT/'release-v1/MANIFEST.json').read_bytes();manifest=json.loads(manifest_raw)
    build_raw=(ROOT/'release-v1/BUILD_REPORT.json').read_bytes();build=json.loads(build_raw)
    need(build['status']=='PASS_COMPLETE_SELF_CONTAINED130' and content(manifest_raw)=={k:build['manifest'][k] for k in ('bytes','sha256')},'actual full130 build manifest')
    need(manifest['name']=='currente157_public_optimizers_release_v1' and manifest['source_profile']==PROFILE
         and manifest['image']==IMAGE and manifest['file_count']==130,'exact e157 release identity')
    need((ROOT/'installed-v1/RELEASE.json').read_bytes()==manifest_raw,'actual same release installed')
    installation=json.loads((ROOT/'installed-v1/INSTALLATION.json').read_bytes())
    need(installation['status']=='PASS_COMPLETE_OFFLINE_INSTALL' and installation['manifest']==content(manifest_raw)
         and installation['payload_files']==130,'actual complete installer result')
    for row in manifest['files']:
        raw=read(ROOT/'installed-v1'/row['path'],(row['bytes'],row['sha256']))
        need(pin(raw)['git_blob_sha']==row['git_blob_sha'],'all130 installed byte identities')
    entry=(ROOT/'release-v1/ENTRY.py').read_bytes()
    need(content(entry)=={k:build['entry'][k] for k in ('bytes','sha256')},'actual exact source ENTRY')
    before=read(OLD/'CHECK_INSTALL.py',(8446,'10ddf7a01c9e1dff6bb2abc9e94577007551e47b392a4f460f329623654d828b'))
    edits=[
      ("MANIFEST = (60512, '26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac')","MANIFEST = "+repr((len(manifest_raw),pin(manifest_raw)['sha256']))),
      ("ENTRY = (11422, '7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e')","ENTRY = "+repr((len(entry),pin(entry)['sha256']))),
      ("IMAGE = (16445440, '663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057')","IMAGE = "+repr((IMAGE['bytes'],IMAGE['sha256'])))
    ]
    smoke,smoke_inverse=patch(before,edits);need(functions(before)==functions(smoke),'all original smoke function bodies unchanged')
    smoke_row=put(out/'CHECK_INSTALL.py',smoke)
    worker=read(L/'CHECK_LAYOUT12_NATIVE.py',(25303,'badfcee39bb4dc3a3deee5a52fe830226fdb6e6d9bfc42eb19555d2a5dd2b64d'))
    old_status='PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES'
    old_final='report["status"]="'+old_status+'"if report["completed_cases"]==report["passed_cases"]==12 and report["completed_stages"]==report["public53_successes"]==108 and report["actual_Adam_steps"]==36 else"FAIL_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12"'
    new_final='report["status"]="'+PASS+'"if report["completed_cases"]==report["passed_cases"]==1 and report["completed_stages"]==report["public53_successes"]==9 and report["actual_Adam_steps"]==3 else"FAIL_ACTUAL_NATIVE_UNIFIED_CLIENT_CASE00"'
    worker_edits=[
      ('Actual fixed rank5/17/64 layout Adam12 against all108 reference stages.','One original rank5 Half layout case00 against its nine unchanged reference stages.'),
      ('original120-second complete lowprecision Adam12 admitted cohort','original120-second single original lowprecision Adam case00'),
      ('heptatorch.adam-lowprecision.actual-native-rankn-layout12.v1','heptatorch.adam-lowprecision.actual-native-unified-client-case00.v1'),
      ('selected=list(range(12))','selected=[0]'),
      ('need([x["case"]for x in plan["cases"]]==selected and','need([x["case"]for x in plan["cases"]]==list(range(12)) and'),
      ('report["covered_ranks"]=[5,17,64]','report["covered_ranks"]=[5]'),
      (old_final,new_final),
      ('return 0 if report["status"]=="'+old_status+'"else 1','return 0 if report["status"]=="'+PASS+'"else 1')
    ]
    case00,case_inverse=patch(worker,worker_edits)
    a,z=functions(worker),functions(case00);need(a.keys()==z.keys() and all(a[n]==z[n] for n in a if n!='main'),'all original fixture, arithmetic, comparisons, trace and cleanup functions unchanged')
    case_row=put(out/'CHECK_CASE00_NATIVE.py',case00)
    outer=read(L/'RUN_LAYOUT12_NATIVE_ONCE.py',(4577,'0adb4b6cbedb7d2a4a41ad603073fc4df5b3e59090f43393ecffe21679fe9158'))
    outer_edits=[
      ('One fixed rank5/17/64 layout Adam12 native cohort under the unchanged original supervisor.','One original rank5 Half case00 under the unchanged original supervisor.'),
      ('heptatorch.adam-lowprecision.native-rankn-layout12-request.v1','heptatorch.adam-lowprecision.native-unified-client-case00-request.v1'),
      ('q["cohort"]==dict(cases=12,stages=108)','q["cohort"]==dict(cases=1,stages=9)'),
      ('r.get("completed_cases")==r.get("passed_cases")==12 and r.get("completed_stages")==108','r.get("completed_cases")==r.get("passed_cases")==1 and r.get("completed_stages")==9')
    ]
    derived_outer,outer_inverse=patch(outer,outer_edits);outer_row=put(out/'RUN_CASE00_NATIVE_ONCE.py',derived_outer)
    helper=read(L/'PROC_EXIT_NATIVE_HELPERS.v2.py',(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'))
    supervisor=read(L/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'))
    helper_row=put(out/'PROC_EXIT_NATIVE_HELPERS.v2.py',helper);supervisor_row=put(out/'PROC_EXIT_PIPE_SUPERVISOR.v3.py',supervisor)
    relation=dict(schema='heptatorch.e157.release.validation-controls.complete-inverse.v1',smoke=smoke_inverse,case00=case_inverse,outer=outer_inverse,
                  all_original_smoke_function_bodies_equal=True,all_original_case_and_comparison_functions_equal=True,
                  full12_reference_bytes_and_population_check_retained=True,selected_original_indices=[0],selected_stages=9,
                  original90CPU_120alarm_150outer_2GiB_limits_unchanged=True,source_or_compiler_executed=False)
    relation_row=put(out/'COMPLETE_CONTROL_INVERSES.json',enc(relation))
    request=dict(schema='heptatorch.e157.installed-smoke.request.v1',worker=dict(path=smoke_row['path'],**smoke_row['content']),
                 arguments=['--installed',str(ROOT/'installed-v1'),'--entry',str(ROOT/'release-v1/ENTRY.py'),'--output',str(ROOT/'actual-installed-smoke-v1/result')],
                 limits=LIMITS,native_executed=True,native_execution_requested=True,Torch_executed=False)
    put(ROOT/'REQUEST_INSTALLED_SMOKE.json',enc(request))
    fixed=[
      (B/'root-lowp-highrank-reference-v1/PLAN.json',(36315,'458f52f26abf72fd98914d629c58420904a69f011d6823d7c99dbefe6d4f9dbd')),
      (B/'root-lowp-highrank-reference-v1/actual-reference-v1/result/REPORT.json',(1745961,'962d6d659260e5d91fa79e98aa0f478914837ce3c26c39b84903d172e028d9c7')),
      (ROOT/'basis/CLIENT14_MANIFEST.json',(2683,'37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987')),
      (B/'owner/adam-lowprecision-rankn-v1/native-bind-rebind-v1/NATIVE_IMAGE_BINDING.json',(298651,'4969240d1fb072385992432a700aae15f8cc7ff918dfe87018a9c805b9669d23'))
    ]
    controls=[case_row,outer_row,helper_row,supervisor_row,relation_row]
    bodies=[]
    for path,want in fixed:
        raw=read(path,want);controls.append(dict(path=str(path),content=pin(raw)));bodies.append(raw)
    binding=json.loads(bodies[-1])
    q=dict(schema='heptatorch.adam-lowprecision.native-unified-client-case00-request.v1',kind='candidate-native',
           worker=case_row,cohort=dict(cases=1,stages=9),control_inputs=controls,limits=LIMITS,
           arguments=['--client',str(ROOT/'installed-v1/client'),'--client-manifest',str(fixed[2][0]),
                      '--image',str(N/'cold/heptatorch'),'--binding',str(fixed[3][0]),'--binding-sha256',fixed[3][1][1],
                      '--plan',str(fixed[0][0]),'--reference',str(fixed[1][0]),'--output',str(ROOT/'actual-unified-case00-v1/result')],
           expected_worker_status=PASS,worker_report_path=str(ROOT/'actual-unified-case00-v1/result/REPORT.json'),
           image=binding['image']['content'],runtime=binding['runtime']['content'],
           scope=dict(selected_original_reference_indices=[0],reference_total_cases=12,ordinary_valid_Tensor_API_only=True,
                      new_reference_execution=False,new_compilation=False,old_application_qualification_inherited=False,
                      client_is_exact_installed_client=True,image_is_original_same_hash_native_path=True,
                      installed_image_wiring_checked_separately_by_two_original_smoke_cases=True))
    put(out/'REQUEST_CASE00.json',enc(q))
    report=dict(status='PASS_PREPARED_EXACT_INSTALL_SMOKE_AND_SINGLE_ORIGINAL_CASE00',control_relations=relation_row,
                selected_original_reference_indices=[0],native_executed=False,original_reference_executed=False,
                manifest=pin(manifest_raw),installed130_whole_read=True,source_entry=pin(entry),
                CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,
                limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19))
    put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.alarm(0)
if __name__=='__main__':main()
