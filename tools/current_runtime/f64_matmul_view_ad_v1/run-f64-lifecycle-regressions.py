"""Run all four unchanged F64 lifecycle matrices on one specified native image."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,importlib.util,json,sys

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 for name in('repository','binary','runtime-source','output'):parser.add_argument('--'+name,type=Path,required=True)
 parser.add_argument('--sha256',required=True);a=parser.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 supervisor=Path(__file__).resolve().parent/'original-supervisor.py';raw=supervisor.read_bytes()
 assert pin(raw)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
 spec=importlib.util.spec_from_file_location('f64_original_supervisor',supervisor)
 P=importlib.util.module_from_spec(spec);exec(compile(raw,str(supervisor),'exec'),P.__dict__)
 suites=[('versions32','check_versions.py',32),('aliases8','check_alias_mutation.py',8),('derived6','check_derived_views.py',6),('audit6','check_retained_audit.py',6)]
 paths=[a.repository/'tests/f64_detach_leaf_v1'/row[1]for row in suites]
 paths+=list((a.repository/'bindings/python/heptatorch').glob('*.py'))
 sources={str(p):pin(p.read_bytes())for p in paths}
 for p in paths:write(a.output/'executed-sources'/p.relative_to(a.repository),p.read_bytes())
 write(a.output/'controller.executed.py',Path(__file__).read_bytes());write(a.output/'supervisor.executed.py',raw)
 native=pin(a.binary.read_bytes());runtime=pin(a.runtime_source.read_bytes());assert native['sha256']==a.sha256
 def run(row):
  name,filename,count=row;directory=a.output/name;control=directory/'control';control.mkdir(parents=True)
  argv=[sys.executable,'-I','-S','-B',str(a.repository/'tests/f64_detach_leaf_v1'/filename),'--binary',str(a.binary),'--sha256',a.sha256,'--runtime-source',str(a.runtime_source),'--output',str(directory/'actual')]
  write(control/'request.json',dict(argv=argv,cwd=str(control),timeout_seconds=1200,expected_cases=count))
  receipt=P.execute(argv,control,1200,cwd=control,mirror_stderr=False)
  report_path=directory/'actual/report.json';report=json.loads(report_path.read_bytes())if report_path.exists()else {}
  result=dict(name=name,expected=count,status=report.get('status','NO_REPORT'),passed=report.get('passed'),total=report.get('total'),frames=report.get('frames'),receipt=receipt,report=pin(report_path.read_bytes())if report_path.exists()else None)
  write(directory/'observation.json',result);print(json.dumps({k:v for k,v in result.items()if k!='receipt'},sort_keys=True),flush=True);return result
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=list(pool.map(run,suites))
 unchanged=native==pin(a.binary.read_bytes())and runtime==pin(a.runtime_source.read_bytes())and sources=={str(p):pin(p.read_bytes())for p in paths}
 assert unchanged
 success=all(r['status']=='PASS'and r['passed']==r['total']==r['expected']and r['receipt']['exit_code']==0 for r in rows)
 write(a.output/'report.json',dict(schema='heptatorch.f64.lifecycle.integrated-four-matrices.v1',status='PASS'if success else'FAIL_NATIVE_CASES',native=native,runtime=runtime,all_sources_unchanged=unchanged,sources=sources,matrices=rows,original_runners_unchanged=True,expected_cases=52,whole_rewrite_qualified=False))
 return 0 if success else 1

if __name__=='__main__':raise SystemExit(main())
