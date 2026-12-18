#!/usr/bin/env python3
"""Restore the complete frozen public source and run its source-only gate."""
import base64,hashlib,importlib.util,json,lzma,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-ce-adam-adamw-public3595-H-v1')
INPUT=ROOT/'source-stage-input-v1'
SOURCE=ROOT/'source'
ENCODED={"bytes":60200,"sha256":"8e15f14be0d001faad87478f74e93721bb0a0b4b948c9fe376f270bd03db0038"}
PACKED={"bytes":45148,"sha256":"f6cecc84d5081d0a0d8ff08a64534fb8e9811fb4922d3fc532460682aff0df9c"}
PAYLOAD={"bytes":372527,"sha256":"2196d2c6fefc2e1a0aded9dcfcba9792ec1b45c2ac830741a620f7c181cb9ec8"}
PROOF={"bytes":6132,"sha256":"3bd354ec62ba5b00e4881a84e99ee38f8219e943e3b997e34f1fea7b287d7f4d"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only stage')
    encoded=(INPUT/'source-package.xz.base64').read_bytes();need(pin(encoded)==ENCODED,'complete source package base64')
    packed=base64.b64decode(encoded,validate=True);need(pin(packed)==PACKED,'whole source XZ')
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1<<28)
    raw=decoder.decompress(packed);need(decoder.eof and not decoder.unused_data and pin(raw)==PAYLOAD,'one complete source package')
    payload=json.loads(raw);files=payload['files'];identities=payload['identities']
    need(len(files)==32 and set(files)==set(identities),'all 32 source files')
    SOURCE.mkdir(parents=True,exist_ok=False)
    for name,text in files.items():
        q=Path(name);need(not q.is_absolute() and '..' not in q.parts,'ordinary relative source')
        raw=text.encode();need(pin(raw)==identities[name],'every complete frozen source')
        p=SOURCE/q;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(raw)
        p.chmod(0o644);need(p.read_bytes()==raw,'whole staged copy')
    spec=importlib.util.spec_from_file_location('new_public_e2e12_source_gate',SOURCE/'source_check.py')
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    result=C.verify(Path('/tmp/HeptaTorch-ce-owned-optimizer-e2e12-fixed-reference-H-v2/actual/actual-provenance/ce-optimizer-report.json'))
    proof=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    need(pin(proof)==PROOF,'whole H source proof equals actual Primary proof')
    with (ROOT/'source-proof.json').open('xb') as f:f.write(proof)
    for name,want in identities.items():need(pin((SOURCE/name).read_bytes())==want,'all staged source bytes unchanged')
    report=dict(schema='heptatorch.ce-adam-adamw-public3595.actual-source-stage.v1',
        status='PASS_COMPLETE_FROZEN_PUBLIC12_SOURCE_ONLY',source_files=32,source_package=PAYLOAD,
        source_manifest=pin((SOURCE/'source-manifest.json').read_bytes()),
        native_manifest=pin((SOURCE/'native/native-source-manifest.json').read_bytes()),
        source_proof=pin(proof),primary_and_H_source_proof_identical=True,
        legacy_fourteen_field_Owner_gate='OPEN',independent_public_qualification=True,
        native_executed=False,Torch_executed=False,numerically_qualified=False)
    with (ROOT/'source-stage-report.json').open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
