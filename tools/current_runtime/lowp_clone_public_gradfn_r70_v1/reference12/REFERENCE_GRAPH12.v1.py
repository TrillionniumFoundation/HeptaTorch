"""One new fixed-Torch public grad_fn/next_functions reference identity."""
import argparse,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path

def load(q,name):
    row=next(x for x in q['control_inputs']if Path(x['path']).name==name);p=Path(row['path']);raw=p.read_bytes()
    assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256']
    spec=importlib.util.spec_from_file_location('graph_'+name.replace('.','_'),p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True);a=ap.parse_args()
    raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw)
    C=load(q,'SUM_COMMON.py');M=load(q,'CONTIGUOUS32_WORKER.v1.py');G=load(q,'GRAPH_SCENARIO.v1.py')
    start=C.configure();deadline=start[0]+120;out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.lowp-clone-public-gradfn.reference12.v1',status='FAIL',cohort=q['cohort_name'],cases=[],Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,ordinary_public_API_only=True,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS)
    bound=[]
    try:
        C.need(q['schema']=='heptatorch.tensor-casts14.once-request.v1'and q['kind']=='reference'and q['limits']==C.LIMITS,'original exact reference resources')
        bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]+[C.binding(Path(x['path']),x['content'])for x in q['control_inputs']]
        plan=json.loads(Path(q['plan']['path']).read_bytes());selected=plan['cases'];C.need(q['cohort']==dict(cases=12,stages=36)and[x['case']for x in selected]==[9,10,11,12,14,23,24,25,26,28,30,32],'whole finite graph cohort')
        report['input_bindings_before']=bound;report['plan']=q['plan']
        site=Path(q['site']);mr=Path(q['site_manifest']['path']).read_bytes();manifest=json.loads(mr)
        C.need(len(manifest)==15400 and sum(x['bytes']for x in manifest.values())==794430212,'fixed full installed site population')
        report['site_before']=M.site_audit(C,site,manifest,mr)
        for name in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
        os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(site));import torch as api
        C.need(api.__version__=='2.15.0+cpu'and api.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed Torch')
        api.set_num_threads(1);api.set_num_interop_threads(1);C.need(api._C._get_cpu_capability()=='AVX2','fixed CPU capability');api.set_warn_always(True)
        report.update(Torch_executed=True,reference=dict(version=api.__version__,git=api.version.git_version,capability=api._C._get_cpu_capability(),threads=api.get_num_threads(),interop_threads=api.get_num_interop_threads(),python=sys.version,executable=sys.executable))
        for case in selected:G.run_case(C,M,None,api,False,case,None,out,deadline,report);C.guard(deadline)
        report['site_after']=M.site_audit(C,site,manifest,mr);C.need(report['site_before']==report['site_after'],'both complete installed-site audits equal')
        report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound];C.need(report['input_bindings_after']==bound,'all complete fixed inputs unchanged');C.guard(deadline)
        report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS_COMPLETE_REFERENCE_GRAPH_CASE'for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases'])
        if report['completed_cases']==report['passed_cases']==12 and report['completed_stages']==36:report['status']='PASS_COMPLETE_FIXED_TORCH_GRAPH_COHORT'
    except BaseException as exc:report['failure']=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    finally:
        C.finish(report,start);rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb)
        print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
    return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
