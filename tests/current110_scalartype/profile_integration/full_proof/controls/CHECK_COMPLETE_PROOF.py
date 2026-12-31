#!/usr/bin/env python3
"""Retain the full independent predicate proof beside real check(root) admission."""
import argparse,hashlib,importlib.util,json,os,sys,time,zlib
from pathlib import Path
from types import MappingProxyType
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def save(path,raw):
    with path.open('xb') as stream:need(stream.write(raw)==len(raw),'whole proof write');stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,'whole proof readback')
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    root=args.root.resolve(strict=True);out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'Python -I -S -B')
    A=load(root/'tools/check_acceptance.py','_current110_complete_proof_checker');C=A.contracts;registry=A.select_registry('current110-scalartype')
    V=load(root/'tools/acceptance_verifiers/puretype48_current110_v1.py','_current110_complete_proof_verifier')
    identities={};mraw=C.read_regular(root,C.MANIFEST,128*1024*1024,identities);manifest=C.json_object(mraw);sources={C.MANIFEST:mraw}
    for entry in [manifest['runtime']]+manifest['units']:
        name='tools/current_runtime/source/'+entry['path'];raw=C.read_regular(root,name,128*1024*1024,identities);need(pin(raw)['sha256']==entry['sha256'],'whole source member');sources[name]=raw
    envelope_raw=C.read_regular(root,'qualification/claim-0.json',128*1024*1024,identities);envelope=C.json_object(envelope_raw)
    files={role:C.read_pinned(root,row,128*1024*1024,identities) for role,row in envelope['files'].items()}
    need(registry['native',V.SCHEMAS[0]].source_file.resolve()==Path(V.__file__).resolve(),'same source owns admitted callback and detailed proof')
    snapshot=C.Snapshot('native',V.SCHEMAS[0],pin(mraw)['sha256'],manifest['expected_native_sha256'],MappingProxyType(sources),MappingProxyType(files))
    started=time.monotonic();proof=V.check_current110_snapshot(snapshot);elapsed=time.monotonic()-started
    for name,raw in sources.items():need(C.read_regular(root,name,128*1024*1024,identities)==raw,'whole final source custody')
    for role,row in envelope['files'].items():need(C.read_pinned(root,row,128*1024*1024,identities)==files[role],'whole final evidence custody')
    need(C.read_regular(root,'qualification/claim-0.json',128*1024*1024,identities)==envelope_raw,'whole final envelope custody')
    raw=enc(proof);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,'lossless complete proof')
    save(out/'COMPLETE_PROOF.json',raw);save(out/'COMPLETE_PROOF.json.zlib',packed)
    report={'schema':'heptatorch.current110.scalartype.complete-detailed-proof.actual.v1','status':'PASS_COMPLETE_RECOMPUTED_CURRENT110_PROOF','elapsed_seconds':elapsed,'proof':pin(raw),'compressed':pin(packed),'source':pin(Path(V.__file__).read_bytes()),'all_source_inputs':{name:pin(raw) for name,raw in sources.items()},'all_evidence_inputs':{role:pin(raw) for role,raw in files.items()},'immutable_Snapshot_type':'original admission engine Snapshot','counts':{k:proof[k] for k in ('matrix_cases','reference_calls','exceptions_preserved','frames','Owner_endpoints','original_family_refusals','controls','cold_builds','original_objects_per_build','original_processes_per_build')},'qualifications_counted_by_this_supplement':0,'qualification_requires_real_check_root':True,'new_native_or_reference_execution':False,'whole_pytorch_rewrite_complete':False}
    save(out/'REPORT.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k not in ('all_source_inputs','all_evidence_inputs')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
