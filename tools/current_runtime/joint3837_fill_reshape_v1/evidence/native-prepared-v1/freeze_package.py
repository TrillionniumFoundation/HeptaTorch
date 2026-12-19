#!/usr/bin/env python3
"""Freeze the11-file ordinary3837 cold package and its exact original budgets."""
from pathlib import Path
import ast,base64,hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
NAMESPACE='tools/current_runtime/joint3837_fill_reshape_v1'
HROOT='/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 package=HERE/'package';files={p.name:p.read_bytes()for p in package.iterdir()if p.is_file()};assert len(files)==11
 for name,raw in files.items():
  if name.endswith('.py'):compile(raw,name,'exec');ast.parse(raw)
 help_report={}
 for name in ('build.py','guard.py','source_evidence.py','source_check.py'):
  p=subprocess.run([sys.executable,'-I','-S','-B',str(package/name),'--help'],capture_output=True,timeout=30)
  assert p.returncode==0 and not p.stderr
  help_report[name]=dict(argv=p.args,timeout_seconds=30,returncode=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),complete_stdout=p.stdout.decode(),complete_stderr=p.stderr.decode())
 (HERE/'four-cli-help-report.json').write_text(json.dumps(help_report,sort_keys=True,indent=2)+'\n')
 stage=(HERE/'stage_template.py').read_text().replace('HROOT_VALUE',repr(HROOT)).replace('FILES_VALUE',repr([dict(path=n,**pin(b),base64=base64.b64encode(b).decode())for n,b in sorted(files.items())]))
 compile(stage,'stage-and-build.py','exec');(HERE/'stage-and-build.py').write_text(stage)
 pub={NAMESPACE+'/native-package-v1/'+n:b for n,b in files.items()};evidence=NAMESPACE+'/evidence/native-prepared-v1/'
 for n in ('derive_guard.py','freeze_package.py','stage_template.py','four-cli-help-report.json','local-source-report.json','local-preflight-v1-failure.json','stage-and-build.py'):pub[evidence+n]=(HERE/n).read_bytes()
 pub[evidence+'first-source-evidence-local-domain-failure.py']=(HERE/'package-local-preflight-failed-v1/source_evidence.py').read_bytes()
 manifest=dict(schema='heptatorch.publication-manifest.v1',description='3837 paired cold source package; complete original controller inverses, actual source/capacity identities, and19 corrupt evidence controls. No new native outcome claimed.',files=[dict(path=n,**pin(b),git_blob=blob(b))for n,b in sorted(pub.items())])
 pub[evidence+'publication-manifest.json']=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
 rows=[dict(path=n,**pin(b),git_blob=blob(b),base64=base64.b64encode(b).decode())for n,b in sorted(pub.items())]
 (HERE/'publication-rows.json').write_text(json.dumps(rows));(HERE/'publication-metadata.json').write_text(json.dumps(dict(source_lock=pin(files['source-lock.json']),bootstrap=pin(stage.encode()),manifest=pin(pub[evidence+'publication-manifest.json']),files=len(rows)),sort_keys=True,indent=2)+'\n')
 print((HERE/'publication-metadata.json').read_text())
if __name__=='__main__':main()
