#!/usr/bin/env python3
"""Read every original source-CI archive member and materialize exact native prerequisites only."""
import gzip,hashlib,io,json,os,stat,tarfile,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
ZIP=ROOT/'HeptaTorch_FiveAxis2912_SourceGeneration_CI50136328344_Originals.zip'
OUT=ROOT/'readback-v1'
EXPECTED=dict(bytes=23500767,sha256='072a2ee5a037730bfb8ff8eb3ede6c0ccf7b495b441a77ae57506d941313d2ef')
def need(ok,message):
 if not ok:raise ValueError(message)
def digest(stream):
 h=hashlib.sha256();n=0
 while b:=stream.read(1<<20):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def pin(path):
 with path.open('rb')as f:return digest(f)
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def selected(name):
 return (name.startswith('execution/repository/')
 or name.startswith('execution/candidate-producer/')
 or name.startswith('execution/candidate2912/')
 or name.startswith('execution/restored/toolchain/')
 or name.startswith('execution/source-chain/2904/')
 or name.startswith('execution/processes/')
 or name=='execution/integer-source-controls/report.json'
 or name.startswith('execution/')and name.count('/')==1)
OUT.mkdir(exist_ok=False);target=OUT/'selected';target.mkdir()
need(pin(ZIP)==EXPECTED,'whole official source CI archive')
with zipfile.ZipFile(ZIP)as z:
 names=z.namelist();need(len(names)==len(set(names))==3,'three complete original artifact members')
 verification=json.loads(z.read(next(n for n in names if n.endswith('.verification.json'))))
 need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and not verification['exclusions']
 and verification['files']==219 and verification['entries']==294 and verification['original_bytes']==121126170,
 'entire original source artifact population')
 archive=next(n for n in names if n.endswith('.tar.gz'));manifest=archive+'.manifest.jsonl.gz'
 for name,label in [(archive,'archive'),(manifest,'manifest')]:
  with z.open(name)as f:need(digest(f)=={k:verification[label][k]for k in ['bytes','sha256']},'complete compressed '+label)
 with z.open(manifest)as f:
  with gzip.GzipFile(fileobj=f)as g:rows=[json.loads(line)for line in g]
 expected={r['path']:r for r in rows};need(len(expected)==len(rows)==294,'entire original member manifest')
 observed=[];restored=[];files=0;total=0
 with z.open(archive)as cf:
  with gzip.GzipFile(fileobj=cf)as gf:
   with tarfile.open(fileobj=gf,mode='r|')as t:
    for m in t:
     name=m.name;p=PurePosixPath(name)
     need(name in expected and name not in {r['path']for r in observed}and not p.is_absolute()and '..'not in p.parts,'unique safe exact original path')
     row=dict(path=name,mode=m.mode)
     if m.isdir():row['type']='directory'
     elif m.isfile():
      h=hashlib.sha256();n=0;f=t.extractfile(m);need(f is not None,'complete regular original member')
      dest=target/name if selected(name)else None
      if dest is not None:dest.parent.mkdir(parents=True,exist_ok=True);output=dest.open('xb')
      try:
       while b:=f.read(1<<20):
        h.update(b);n+=len(b)
        if dest is not None:output.write(b)
      finally:
       if dest is not None:output.close()
      row.update(type='file',bytes=n,sha256=h.hexdigest());files+=1;total+=n
      if dest is not None:
       dest.chmod(m.mode);need(pin(dest)=={k:row[k]for k in ['bytes','sha256']}and stat.S_IMODE(dest.stat().st_mode)==m.mode,'entire selected physical byte/mode readback')
       restored.append(row)
     elif m.issym():row.update(type='symlink',target=m.linkname);need(not selected(name),'no selected symlink')
     else:raise ValueError('unsupported original member type')
     need(row==expected[name],'whole original member bytes/mode/link '+name);observed.append(row)
   while tail:=gf.read(1<<20):need(not any(tail),'only terminal tar padding')
 need(observed==rows,'entire original ordered member ledger unchanged')
 need(files==219 and total==121126170,'all original file bytes read')
 need(z.testzip()is None,'all ZIP CRC/EOF')
need(pin(ZIP)==EXPECTED,'whole immutable official ZIP after full readback')
execution=target/'execution'
q=json.loads((execution/'qualification.json').read_bytes())
need(q['status']=='PASS_ACTUAL_PYTHON_EMISSION_AND_COMPLETE_FIVE_AXIS2912_SOURCE_GATES_ONLY'
 and q['source']==dict(bytes=9621655,sha256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033')
 and q['kernels']==dict(bytes=84954,sha256='d215d9ccbcadbb23adc6b9d45312716d9a2225349247ea360daae5b4297cf868')
 and q['native_cases_executed']==q['Torch_reference_cases_executed']==0,'actual source-only original qualification')
controls=json.loads((execution/'integer-source-controls/report.json').read_bytes())
need(len(controls['cases'])==9 and len(controls['semantic_negative_controls'])==3
 and all(r['rejected']for r in controls['semantic_negative_controls'])
 and controls['actual_native_HIA_executed']is False,'actual source controls, no numeric qualification')
save(OUT/'readback.json',dict(status='PASS_COMPLETE_2912_SOURCE_CI_ORIGINALS_READBACK',zip=EXPECTED,entries=len(rows),files=files,
 original_bytes=total,all_member_bytes_modes_links_and_CRC_EOF_verified=True,all_manifest_rows_original_order=True,
 selected_prerequisites=restored,actual_original_qualification=q,source_controls=controls,
 all_originals_materialized=False,native_or_Torch_qualification_added=False))
save(OUT/'original-verification.json',verification)
print(json.dumps(dict(status='PASS_COMPLETE_2912_SOURCE_CI_ORIGINALS_READBACK',entries=len(rows),files=files,original_bytes=total,selected_files=len(restored),source=q['source'],frozen_composer=q['frozen_composer'])),flush=True)
