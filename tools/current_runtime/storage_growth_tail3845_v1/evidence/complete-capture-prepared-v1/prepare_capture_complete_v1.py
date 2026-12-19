#!/usr/bin/env python3
"""Derive an explicit complete capture from the previous verified archive writer."""
from pathlib import Path
import ast,hashlib,json
W=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-optimizer-capacity3838-v1/archive_complete.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old=OLD.read_bytes();text=old.decode();edits=[]
 def change(before,after,count=1):
  nonlocal text
  assert text.count(before)==count,before
  text=text.replace(before,after);edits.append(dict(before=before,after=after,occurrences=count))
 prefix=text[text.index('ROOTS={'):text.index('def pin(b):')]
 roots={
  'old-integer':'/tmp/HeptaTorch-cumprod3844-integer-H-v1',
  'old-protocol':'/tmp/HeptaTorch-cumprod3844-protocol-H-v1',
  'old-matrix-timeout':'/tmp/HeptaTorch-cumprod3844-legacy-matrix-H-v1',
  'old-resource-failure':'/tmp/HeptaTorch-cumprod3844-legacy-controls-H-v1',
  'old-control-sources':'/tmp/HeptaTorch-cumprod3844-original-controls-H-v1',
  'original-legacy-reference':'/tmp/HeptaTorch-cumprod3844-legacy156-reference-restoration-H-v1/restored/reference',
  'current-native':'/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1',
  'current-J':'/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1',
  'current-resource-pass':'/tmp/HeptaTorch-storage-growth3845-legacy-controls-H-v1',
  'current-control-sources':'/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1',
 }
 newprefix='ROOTS={\n'+''.join(' %r:Path(%r),\n'%(k,v)for k,v in roots.items())+'}\n'
 newprefix+='OUT=Path("/tmp/HeptaTorch-storage-growth3845-complete-old-new-evidence-H-v1")\n'
 newprefix+='REPORTS=[\n (ROOTS["current-J"]/"actual/admission.json",13722031,"eb0f27ccfc453aaabae40ae87f8836bb04392dc519391d4f1793ac5ff5ef8433"),\n (Path("/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1/actual/admission.json"),9835129,"328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1")]\n'
 change(prefix,newprefix)
 change('Archive exact complete capacity-native and public-replay files without repeating work.','Archive exact old failed/successful controls, full current cold/J and original24MiB success without repeating work.')
 change('return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]','return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]')
 change('  for path,row in r["inputs"].items():\n   assert path not in bound or bound[path]==row;bound[path]=row\n',
 '  for path,original in r["inputs"].items():\n   row={k:original[k]for k in("bytes","sha256","mode")}\n   row["physical_identity"]=original["physical"]\n   assert path not in bound or bound[path]==row;bound[path]=row\n')
 assertions=text[text.index(' native=json.loads('):text.index(' paths=set(bound)')]
 replacement=''' current=json.loads(read(REPORTS[0][0]));previous=json.loads(read(REPORTS[1][0]))
 assert current["native"]==dict(bytes=13402112,sha256="033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67")
 assert current["units"]==31 and current["products_per_side"]==66 and current["processes"]==64 and current["external_call_sites"]==30961
 assert current["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(current["inputs"])==4514
 resource_raw=read(ROOTS["current-resource-pass"]/"actual/report.json")
 assert pin(resource_raw)==dict(bytes=6763,sha256="16a3cd91415f67b445dcb6b127ed6a98844675b7676ad34c3e135fa5da9e1257")
 resource=json.loads(resource_raw)
 assert resource["resource_frames"]==73 and resource["regular_frames"]==111 and resource["address_limit_bytes"]==25165824
 assert resource["actual_allocation_failures"]==resource["recovery_cases"]==12 and all(r["exit_code"]==0 for r in resource["processes"])
 for label in ("old-matrix-timeout","old-resource-failure"):
  assert json.loads(read(ROOTS[label]/"failure.json"))["status"]=="FAIL"
'''
 change(assertions,replacement)
 change('heptatorch.complete-capacity-native-public-replay.archive-index.v1','heptatorch.storagegrowth3845.complete-old-new.archive-index.v1')
 change('"baseline_six_AD84_failures_preserved":[72,73,74,75,76,77]','"old_resource_release_failure_and_matrix_timeout_preserved":True,"historical21422_Torch_reference_missing":True,"later3845_three_regressions_not_in_this_capture":True')
 change('preset=6','preset=3')
 change('heptatorch.complete-capacity-native-public-replay.archive-verification.v1','heptatorch.storagegrowth3845.complete-old-new.archive-verification.v1')
 change('heptatorch.capacity-complete-archive.parts.v1','heptatorch.storagegrowth3845.complete-old-new.parts.v1')
 change('heptatorch.capacity-complete-archive.publication-files.v1','heptatorch.storagegrowth3845.complete-old-new.publication-files.v1')
 restored=text
 for e in reversed(edits):
  assert restored.count(e['after'])==e['occurrences'];restored=restored.replace(e['after'],e['before'])
 assert restored.encode()==old;ast.parse(text)
 p=W/'complete-capture-source-v1';p.mkdir(exist_ok=False)
 for name,b in [('basis-archive.py',old),('capture.py',text.encode()),('whole-archive-inverse.json',enc(dict(original=pin(old),current=pin(text.encode()),edits=edits,whole_file_inverse=True)))]:
  q=p/name;q.write_bytes(b);q.chmod(0o644)
 print(json.dumps(dict(files=3,source=pin(text.encode()),inverse_edits=len(edits),root=str(p)),sort_keys=True))
if __name__=='__main__':main()
