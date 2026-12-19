from pathlib import Path
import hashlib,importlib.util,json,sys
R=Path('/run/heptatorch-root-f32-step-boundary-v1');C=R/'pure-control-v2';C.mkdir(exist_ok=False)
p=Path('/run/heptatorch-optimizer-step64-workbench-v1/basis-process.py');assert hashlib.sha256(p.read_bytes()).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
s=importlib.util.spec_from_file_location('f32step_original_process_supervisor',p);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
argv=[sys.executable,'-I','-S','-B',str(R/'native-package-v2/compare_component.py'),'--native',str(R/'native-v2'),'--reference',str(R/'fixed-reference-report.json'),'--output',str(R/'pure-v2')]
(C/'request-intent.json').write_text(json.dumps(dict(argv=argv,cwd=str(R),timeout_seconds=1200),indent=2,sort_keys=True)+'\n')
r=P.execute(argv,C,1200,cwd=R,mirror_stderr=False);(C/'terminal.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r,sort_keys=True));raise SystemExit(r['exit_code'])
