"""Run the unchanged published frontend and leaf matrices on one pinned image."""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, subprocess, sys, time

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,value):
    raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--repository',required=True,type=Path)
    p.add_argument('--binary',required=True,type=Path)
    p.add_argument('--sha256',required=True)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    image_before=pin(a.binary.read_bytes());assert image_before['sha256']==a.sha256
    suites=[('rankn26','tests/python_rankn_transport_v1/run.py','--sha256',26),
            ('legacy21','tests/python_rankn_transport_v1/legacy.py','--sha256',21),
            ('sgd25','tests/native_python_optim_v1/run_native.py','--expected-sha256',25),
            ('leaf50','tests/f64_detach_leaf_v1/run.py','--sha256',50),
            ('references24','tests/f64_detach_leaf_v1/check_references.py','--sha256',24),
            ('shape68','tests/python_shape_views_v1/run_native.py','--sha256',68),
            ('module16','tests/native_python_nn_v1/run.py','--sha256',16),
            ('sum30','tools/current_runtime/f64_sum_ad_v1/run.py','--sha256',30)]
    paths=[a.repository/path for label,path,flag,total in suites]
    paths+=[a.repository/'tests/native_python_tensor3844_v1/run_native.py']
    paths+=sorted((a.repository/'bindings/python/heptatorch').glob('*.py'))
    originals={p:p.read_bytes()for p in paths}
    for path,raw in originals.items():write(a.output/'executed-sources'/path.relative_to(a.repository),raw)
    write(a.output/'controller.executed.py',Path(__file__).read_bytes())
    source_before={str(p.relative_to(a.repository)):pin(raw)for p,raw in originals.items()}
    def run(suite):
        label,path,flag,total=suite;control=a.output/label/'control';control.mkdir(parents=True,exist_ok=False)
        command=[sys.executable,'-I','-S','-B',str(a.repository/path),'--binary',str(a.binary),flag,a.sha256,'--output',str(a.output/label/'actual')]
        write(control/'request.json',dict(command=command,timeout_seconds=1200,python=sys.version,runner=pin(originals[a.repository/path]),expected_cases=total))
        begin=time.monotonic()
        with(control/'stdout').open('xb')as stdout,(control/'stderr').open('xb')as stderr:
            result=subprocess.run(command,stdout=stdout,stderr=stderr,timeout=1200,check=False)
        terminal=dict(exit_code=result.returncode,elapsed_seconds=time.monotonic()-begin,
                      stdout=pin((control/'stdout').read_bytes()),stderr=pin((control/'stderr').read_bytes()))
        write(control/'terminal.json',terminal)
        report_path=a.output/label/'actual/report.json'
        report=json.loads(report_path.read_text())if report_path.exists()else None
        row=dict(suite=label,expected_cases=total,terminal=terminal,report=pin(report_path.read_bytes())if report else None,
                 status=report.get('status')if report else 'NO_REPORT',total=report.get('total')if report else None,
                 passed=report.get('passed')if report else None)
        print(json.dumps(row,sort_keys=True),flush=True);return row
    with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=list(pool.map(run,suites))
    assert all(p.read_bytes()==raw for p,raw in originals.items()),'executed source changed'
    image_after=pin(a.binary.read_bytes());assert image_before==image_after
    success=all(row['terminal']['exit_code']==0 and row['status']=='PASS' and row['total']==row['passed']==row['expected_cases']for row in rows)
    report=dict(schema='heptatorch.scan3942.integrated-frontend-regressions.v1',status='PASS'if success else'FAIL',
                native_before=image_before,native_after=image_after,executed_sources=source_before,
                suites=rows,expected_cases=sum(row[3]for row in suites),original_runners_unchanged=True,
                old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    write(a.output/'report.json',report);raise SystemExit(0 if success else 1)

if __name__=='__main__':main()
