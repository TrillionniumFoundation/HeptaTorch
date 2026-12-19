#!/usr/bin/env python3
import argparse,ast,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('root','build-basis','basis','output','parent','basis-source'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);inputs={}
 def read(p,want=None):
  assert p.is_file() and not p.is_symlink();b=p.read_bytes();actual=pin(b)
  if want is not None:assert actual==want,(p,actual,want)
  inputs[str(p.resolve())]=actual;return b
 spec=importlib.util.spec_from_file_location('wide14_leaf_image_source_check',HERE/'image_admission.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
 accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis.resolve(),read,a.parent.resolve(),a.basis_source.resolve())
 old=read(HERE/'original-run_native.py');previous=read(HERE/'basis-run_native.py');old_doc=json.loads(read(HERE/'controller-inverse.json'));A.inverse(old,previous,old_doc)
 assert old==read(a.basis/'run_native.py')
 docs=json.loads(read(HERE/'joint-consumer-inverse.json'))['files']
 for item in docs:
  A.inverse(read(HERE/item['basis']),read(HERE/('basis-prereset-'+item['path'])),dict(basis=item['before'],derived=item['after'],edits=item['edits']))
 new=read(HERE/'basis-prereset-run_native.py');doc=next(x for x in docs if x['path']=='run_native.py');doc=dict(basis=doc['before'],derived=doc['after'],edits=doc['edits']);old=previous
 for p in HERE.iterdir():
  if p.suffix=='.py':compile(read(p),str(p),'exec')
 cmd=[sys.executable,'-I','-S','-B',str(a.basis/'check_source.py'),'--source',str(a.basis_source),'--output',str(a.output/'original-public14-source')]
 child=subprocess.run(cmd,capture_output=True,timeout=1200,env={'PATH':''})
 (a.output/'original.stdout').write_bytes(child.stdout);(a.output/'original.stderr').write_bytes(child.stderr)
 assert child.returncode==0 and not child.stderr
 controls=[]
 for name,before,after in [('basis-controller',old+b'\n',new),('derived-controller',old,new+b'\n')]:
  try:A.inverse(before,after,doc)
  except (AssertionError,ValueError):controls.append(name)
  else:raise AssertionError('controller mutation accepted')
 for path,want in inputs.items():assert pin(Path(path).read_bytes())==want
 report=dict(status='PASS_COMPLETE_SOURCE_AND_PAIRED_CONSUMER_ADMISSION',admission=accepted,inputs=inputs,whole_controller_inverse=True,original24_source_and14_refusals_reexecuted=True,negative_controls=controls,child=dict(argv=cmd,returncode=child.returncode,stdout=pin(child.stdout),stderr=pin(child.stderr),both_eof=True,timeout_seconds=1200),native_executed=False,Torch_executed=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','child')},sort_keys=True))
if __name__=='__main__':main()
