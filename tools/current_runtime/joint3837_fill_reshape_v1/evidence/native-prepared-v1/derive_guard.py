#!/usr/bin/env python3
"""Keep complete original31/66 paired controls and add complete3837 source evidence."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-optimizer-joint3836-workbench-v1/retain800-native')
BUILDER=Path('/run/heptatorch-optimizer-joint3836-workbench-v1/joint3837-builder-successor-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def main():
 out=HERE/'package';out.mkdir(exist_ok=False)
 old=(BASIS/'guard.py').read_bytes();assert pin(old)==dict(bytes=7059,sha256='2db0815f12b04427ea5fedb2faa0f8ffc2a6d25d5ba5cd1abd7549141ff17b97')
 builder=(BUILDER/'build.py').read_bytes();assert pin(builder)==dict(bytes=6835,sha256='cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a')
 source=(HERE/'source_evidence.py').read_bytes();ast.parse(source)
 changes=[];current=old
 def edit(a,b,count=1):
  nonlocal current
  a=a.encode();b=b.encode();assert current.count(a)==count,(a[:100],current.count(a));current=current.replace(a,b);changes.append(dict(before=a.decode(),after=b.decode(),count=count))
 edit('SOURCE={"bytes":12564779,"sha256":"1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0"}', 'SOURCE={"bytes":12572609,"sha256":"e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323"}')
 edit('7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede','ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25')
 edit('"source-root","base","preflight","output","compiler","linker","projection-package","canonical-source"','"source-root","source-package","base","preflight","output","compiler","linker","projection-package","canonical-source"')
 edit('source=source_root/"aggregate.hepta";builder=HERE/"build.py";process=HERE/"basis-process.py"','source=source_root/"grafted/aggregate.hepta";builder=HERE/"build.py";process=HERE/"basis-process.py"')
 edit('048ca5bfae8b288e0f7c8e2ee667e05894396245149a7f7119f69870c9469643','cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a')
 start=old.index(b' assert source_record["status"]');stop=old.index(b' ledger={str(p):',start)
 previous=old[start:stop].decode()
 replacement=''' assert pin(source_report.read_bytes())==dict(bytes=267121,sha256="7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce")
 source_reader=HERE/"source_evidence.py"
 assert pin(source_reader.read_bytes())==SOURCE_READER_PIN
 spec=importlib.util.spec_from_file_location("joint3837_complete_source_capacity_evidence",source_reader);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)
 evidence=E.admit(source_root,a.source_package,projection_root,preflight,BASE,canonical)
 assert evidence["source"]==SOURCE and evidence["projected"]==dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899") and evidence["units"]==31 and evidence["external_call_sites"]==31560
'''.replace('SOURCE_READER_PIN',repr(pin(source)))
 edit(previous,replacement)
 edit(' ledger.update(projection_ledger)\n out=a.output.absolute();out.mkdir(exist_ok=False);control=out/"control";control.mkdir()', ' ledger.update(projection_ledger)\n ledger[str(source_reader)]=pin(source_reader.read_bytes())\n ledger.update({path:{k:row[k]for k in("bytes","sha256")}for path,row in evidence["physical_inputs"].items()})\n out=a.output.absolute();out.mkdir(exist_ok=False);control=out/"control";control.mkdir()\n save(out/"source-capacity-admission.json",evidence)')
 edit('heptatorch.joint3836-retain800.paired-native.v1','heptatorch.joint3837-retain800.paired-native.v1')
 edit('heptatorch.joint3836-retain800.original-supervised-paired-build.v1','heptatorch.joint3837-retain800.original-supervised-paired-build.v1')
 edit('paired_report=pin(raw),process=receipt,','paired_report=pin(raw),source_capacity_admission=pin((out/"source-capacity-admission.json").read_bytes()),process=receipt,')
 ast.parse(current);recovered=current
 for e in reversed(changes):
  a=e['before'].encode();b=e['after'].encode();assert recovered.count(b)==e['count'];recovered=recovered.replace(b,a)
 assert recovered==old
 save(out/'basis-retain800-guard.py',old);save(out/'guard.py',current);save(out/'build.py',builder);save(out/'source_evidence.py',source)
 for name in ('basis-process.py','basis-lock.json'):save(out/name,(BASIS/name).read_bytes())
 save(out/'basis-retain800-build.py',(BASIS/'build.py').read_bytes())
 inverse=dict(schema='heptatorch.joint3837.complete-cold-guard-inverse.v1',original=pin(old),derived=pin(current),changes=changes,complete_forward_inverse=True,complete_reverse_inverse=True,original_process_runner_unchanged=True,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,original_units=31,original_products_per_side=66,original_image_limit_bytes=16777216)
 save(out/'guard-inverse.json',(json.dumps(inverse,sort_keys=True,indent=2)+'\n').encode())
 print(json.dumps(dict(guard=pin(current),build=pin(builder),source_evidence=pin(source),guard_edits=len(changes),status='PASS_COMPLETE_GUARD_FORWARD_AND_REVERSE_SOURCE_ONLY'),sort_keys=True))
if __name__=='__main__':main()
