#!/usr/bin/env python3
"""Derive the unchanged complete ZIP reader/writer for this exact source composition."""
import argparse,ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;C=D.parent;F=Path('/tmp/heptatorch-constant-on-d5-source-custody-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def derive(parent,output,want,edits,relation):
    raw=(C/parent).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;text=raw.decode()
    for a,b,n in edits:assert text.count(a)==n,(a,text.count(a));text=text.replace(a,b)
    rev=text
    for a,b,n in reversed(edits):assert rev.count(b)==n,(b,rev.count(b));rev=rev.replace(b,a)
    assert rev.encode()==raw;ast.parse(text);put(D/output,text.encode())
    obj=dict(schema='heptatorch.constantlr.d5-composition.custody-control-inverse.v1',before=pin(raw),after=pin(text.encode()),complete_before=raw.decode(),complete_after=text,edits=[dict(before=a,after=b,occurrences=n)for a,b,n in edits],whole_inverse=True,no_model_native_Torch_execution=True)
    put(D/relation,enc(obj));print(json.dumps(dict(file=output,content=pin(text.encode()),relation=pin(enc(obj)))))
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--phase',choices=['capture','restore'],required=True);a=ap.parse_args()
    if a.phase=='capture':
        original=(C/'CAPTURE_SOURCE_VM_CLIENT.v1.py').read_text()
        roots=next(x for x in original.splitlines()if x.startswith(' roots='))
        reportline=next(x for x in original.splitlines()if x.startswith(' records=[];initial={};source_report='))
        assertline=next(x for x in original.splitlines()if x.startswith(" assert source_report['runtime']"))
        manifestline=next(x for x in original.splitlines()if x.startswith('  manifest=dict('))
        derive('CAPTURE_SOURCE_VM_CLIENT.v1.py','CAPTURE_COMPLETE_COMPOSITION.v1.py',(5522,'4462b1fef38b2e242cd7bd9a65bddfd303652cfd000c775e51e52963f5e45a48'),[
          ('Lossless source/client/actual scalar VM evidence; no execution is repeated.','Lossless D5 ConstantLR complete113/client16/source-gate evidence; no execution is repeated.',1),
          ("S=Path('/tmp/heptatorch-owner-constant-source-v1')","S=Path('/tmp/heptatorch-owner-constant-on-d5-source-v1')",1),
          ("OUT=Path('/tmp/heptatorch-constant-source-custody-v1')","OUT=Path('/tmp/heptatorch-constant-on-d5-source-custody-v1')",1),
          (roots," roots={'source-recovery-v2':S,'client16-v1':L/'client16-v1','source-process-v1':L/'source-process-v1'}",1),
          (' pairs={}',' pairs={\'frozen/PATCH.json\':L.parent/\'generated-v1/PATCH.json\',\'frozen/CONSTRUCT_COMPLETE113.original.py\':Path(\'/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py\')}',1),
          (reportline," records=[];initial={};source_report=json.loads((S/'result/REPORT.json').read_bytes())",1),
          (assertline," assert source_report['runtime']['sha256']=='b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b'and source_report['status']=='PASS_COMPLETE113_CONSTANTLR_ON_D5_SOURCE_ONLY'",1),
          ("archive=OUT/'COMPLETE_SOURCE_VM_CLIENT.zip'","archive=OUT/'COMPLETE_SOURCE_CLIENT16.zip'",1),
          (manifestline,"  manifest=dict(schema='heptatorch.constantlr.d5-source-client16-complete-custody.v1',records=records,source_package_files=113,client_files=16,native_or_VM_or_Torch_execution=False,current_source53010_original_records_retained=True,all_physical_fields_decimal_strings=True);mb=enc(manifest);z.writestr('MANIFEST.json',mb)",1),
          ('heptatorch.constantlr.complete-source-custody-index.v1','heptatorch.constantlr.d5-complete-source-custody-index.v1',1)],'CAPTURE_COMPLETE_RELATION.json')
    else:
        ib=(F/'INDEX.json').read_bytes();ix=json.loads(ib);n=ix['ZIP_members'];m=ix['logical_files'];assert n==m+1
        old=(C/'RESTORE_SOURCE_VM_CLIENT.v1.py').read_text();line=next(s for s in old.splitlines()if s.startswith(" raw=(x.frozen/'INDEX.json').read_bytes();"))
        new=" raw=(x.frozen/'INDEX.json').read_bytes();assert pin(raw)=="+repr(pin(ib))+";index=json.loads(raw);parts=[];offset=0"
        derive('RESTORE_SOURCE_VM_CLIENT.v1.py','RESTORE_COMPLETE_COMPOSITION.v1.py',(4894,'3707d49e809319b570f8ab8d149f2bc9b8931e003428dea3773307ad960882b7'),[
          ('Restore all frozen ConstantLR source and evidence bytes; run no model or native code.','Restore all frozen D5 ConstantLR source/client16 bytes; run no model or native code.',1),
          (line,new,1),
          ('assert tail[:5]==(0x06054b50,0,0,698,698)','assert tail[:5]==(0x06054b50,0,0,%d,%d)'%(n,n),1),
          ('len(infos)==len(set(z.namelist()))==698','len(infos)==len(set(z.namelist()))==%d'%n,1),
          ('assert len(records)==697','assert len(records)==%d'%m,1),
          ('heptatorch.constantlr.complete698-independent-readback.v1','heptatorch.constantlr.d5-complete%d-independent-readback.v1'%n,1),
          ('PASS_COMPLETE698_BYTES','PASS_COMPLETE%d_BYTES'%n,1),
          ('logical_files=697,ZIP_members=698','logical_files=%d,ZIP_members=%d'%(m,n),1)],'RESTORE_COMPLETE_RELATION.json')
if __name__=='__main__':main()
