#!/usr/bin/env python3
"""Execute one real UInt64 factory control before the unchanged full94 gate."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated single control')
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('build','observer','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--source-index-sha256',required=True);a=p.parse_args()
    raw=(a.observer/'source-index.json').read_bytes();need(pin(raw)['sha256']==a.source_index_sha256,'complete prepared source index')
    index=json.loads(raw);need({p.relative_to(a.observer).as_posix() for p in a.observer.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete observer census')
    for name,want in index['files'].items():need(pin((a.observer/name).read_bytes())==want,'complete observer source '+name)
    sp=importlib.util.spec_from_file_location('int64_exact_single_factory_control',a.observer/'probe.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    build=json.loads((a.build/'build.json').read_bytes());need(build['status']=='PASS_NATIVE_BUILD_ONLY' and pin((a.build/'runtime.hepta').read_bytes())['sha256']==build['source_sha256']==m.SOURCE and pin((a.build/'heptatorch').read_bytes())['sha256']==build['native_sha256']==m.IMAGE,'exact admitted native image')
    plan_raw=(a.observer/'cases.json').read_bytes();need(pin(plan_raw)==dict(bytes=108508,sha256='6a6794cd25f634034482790d85652f299689061a54082dad9a4b892d5c1f0db5'),'all frozen94 literals unchanged')
    plan=json.loads(plan_raw);spec=plan['cases'][91];need(len(plan['cases'])==94 and spec['name']=='refuse_UInt64','exact one original case')
    a.output.mkdir(parents=True,exist_ok=False)
    row=m.case(a.build/'heptatorch',a.output/'91',m.G.module('protocol'),m.G.module('memory'),m.G.module('lifetime'),spec)
    need(row['status']=='PASS_NORMAL_RANKN_REQUEST_AND_COMPLETE_OWNER' and row['error'] is None and row['native_exit_code']==0 and row['matmul_executed'] is False and len(row['factory_observations'])==2,'complete real factory-only control')
    report=dict(status='PASS_EXACT_SINGLE_FACTORY_CONTROL_ONLY',frames=row['frames'],complete_Owner_endpoints=row['complete_Owner_endpoints'],case_report=pin((a.output/'91/report.json').read_bytes()),source_manifest=pin(raw),full94_qualification=False)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
