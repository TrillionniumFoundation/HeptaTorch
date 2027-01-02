#!/usr/bin/env python3
"""Preserve the original complete archive and wire algorithms with exact new pins."""
import argparse,ast,hashlib,json
from pathlib import Path
C=Path(__file__).resolve().parent;L=C.parent/'linear-lr-v1';F=Path('/tmp/heptatorch-constant-public24-custody-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def derive(name,want,edits,relation):
    raw=(L/name).read_bytes();assert(len(raw),pin(raw)['sha256'])==want;text=raw.decode()
    for old,new,n in edits:assert text.count(old)==n,(old,text.count(old));text=text.replace(old,new)
    rev=text
    for old,new,n in reversed(edits):assert rev.count(new)==n,(new,rev.count(new));rev=rev.replace(new,old)
    assert rev.encode()==raw;ast.parse(text);put(C/name,text.encode())
    r=dict(schema='heptatorch.constantlr.public-complete-custody-control-inverse.v1',original=pin(raw),candidate=pin(text.encode()),complete_original=raw.decode(),complete_candidate=text,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_forward_inverse_equal=True,no_new_native_Torch_VM_execution=True)
    put(C/relation,enc(r));print(json.dumps(dict(file=name,content=pin(text.encode()),relation=pin(enc(r)))))
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--phase',choices=['capture','restore'],required=True);a=p.parse_args()
    if a.phase=='capture':
        derive('CAPTURE_PUBLIC24.v1.py',(5857,'2bdfe677d8c671b0bd4cf6f094fa47401bea9c7c59df0d2fb6b828914af73a34'),[
          ('Lossless actual LinearLR reference24/native24 public evidence; no execution is repeated.','Lossless actual ConstantLR reference24/native24 public evidence; no execution is repeated.',1),
          ("S=Path('/tmp/heptatorch-owner-linearlr-public24-v1')","S=Path('/tmp/heptatorch-owner-constant-public24-v1')",1),
          ("OUT=Path('/tmp/heptatorch-linear-public24-custody-v1')","OUT=Path('/tmp/heptatorch-constant-public24-custody-v1')",1),
          ("'client-source-v1':L/'client-source-v1'}","'client-source-v1':L/'client-source-v1','site-localization-v2':L/'site-localization-v2'}",1),
          ("Path('/tmp/heptatorch-fixed-torch215-site-local-v1/LOCALIZED_SITE_MANIFEST.json')","Path('/tmp/heptatorch-fixed-torch215-constant-local-v2/LOCALIZED_SITE_MANIFEST.json')",1),
          ('PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES',1),
          ("source_report['completed_stages']==166","source_report['completed_stages']==183",1),
          ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE',1),
          ("vm_report['completed_stages']==166","vm_report['completed_stages']==183",1),
          ('heptatorch.linearlr.','heptatorch.constantlr.',2),
          ('reference24_session=15429,native24_session=23011,reference_stages=166,native_stages=166','reference24_session=44434,native24_session=43936,reference_stages=183,native_stages=183',1)],'PUBLIC_CAPTURE_COMPLETE_RELATION.json')
    else:
        ib=(F/'INDEX.json').read_bytes();ix=json.loads(ib);members=ix['ZIP_members'];logical=ix['logical_files'];assert members==logical+1
        original=(L/'RESTORE_PUBLIC24_AND_AUDIT.v1.py').read_text()
        line=next(x for x in original.splitlines()if x.startswith(" raw=(x.frozen/'INDEX.json').read_bytes();"))
        new=" raw=(x.frozen/'INDEX.json').read_bytes();assert pin(raw)=="+repr(pin(ib))+";index=json.loads(raw);parts=[];offset=0"
        edits=[
          (line,new,1),
          ('assert tail[:5]==(0x06054b50,0,0,285,285)','assert tail[:5]==(0x06054b50,0,0,%d,%d)'%(members,members),1),
          ('len(infos)==len(set(z.namelist()))==285','len(infos)==len(set(z.namelist()))==%d'%members,1),
          ('assert len(records)==284','assert len(records)==%d'%logical,1),
          ("worker=nc/'CHECK_NATIVE_LINEAR24.v1.py'","worker=nc/'CHECK_NATIVE_CONSTANT24.v1.py'",1),
          ('c47968790a28bcdf1a5e5a9fdb1d8129aacf23c0cc0dcc7d8ac4acc4785f143e','c1d2d5e0c16ea277ee81853ee181fac89c2bd707e770f996ff795ba488e01fa5',1),
          ("run_name='complete_pure_linear_wire_reader'","run_name='complete_pure_constant_wire_reader'",1),
          ('PASS_ACTUAL_NATIVE_LINEAR24_ALL166_FIXED_TORCH_STAGES','PASS_ACTUAL_NATIVE_CONSTANT24_ALL183_FIXED_TORCH_STAGES',1),
          ('PASS_ACTUAL_FIXED_TORCH_LINEAR_REFERENCE','PASS_ACTUAL_FIXED_TORCH_CONSTANT_REFERENCE',1),
          ('(stages,frames,schedules,updates,audits)==(166,4523,284,69,166)','(stages,frames,schedules,updates,audits)==(183,5747,314,83,183)',1),
          ('heptatorch.linearlr.public24.independent-complete-wire-and-stage-proof.v1','heptatorch.constantlr.public24.independent-complete-wire-and-stage-proof.v1',1),
          ('original_native_session=23011','original_native_session=43936',2),
          ('original_reference_session=15429','original_reference_session=44434',2),
          ('heptatorch.linearlr.public285-independent-readback.v1','heptatorch.constantlr.public%d-independent-readback.v1'%members,1),
          ('PASS_COMPLETE285_BYTES_AND166_STAGES','PASS_COMPLETE%d_BYTES_AND183_STAGES'%members,1),
          ('logical_files=284,ZIP_members=285','logical_files=%d,ZIP_members=%d'%(logical,members),1),
          ('all166_type_sensitive_stages_equal','all183_type_sensitive_stages_equal',1),
          ('all4523_wire_frames_reaudited','all5747_wire_frames_reaudited',1)]
        derive('RESTORE_PUBLIC24_AND_AUDIT.v1.py',(7121,'c45b8ea02d951204f126ae9dff33b5b3b710d5515f0fa0fdf6c05a618402aa34'),edits,'PUBLIC_RESTORE_COMPLETE_RELATION.json')
if __name__=='__main__':main()
