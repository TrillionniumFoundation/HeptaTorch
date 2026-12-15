#!/usr/bin/env python3
"""Real tar writer/reader check using synthetic transport inputs, no tensor run."""
import argparse, hashlib, importlib.util, json, os, subprocess, sys, tarfile, tempfile
from pathlib import Path

def need(ok, rule):
    if not ok:raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('delta','parent-review','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();raw=a.delta.read_bytes();d=json.loads(raw);praw=a.parent_review.read_bytes();parent=json.loads(praw)
    need(pin(praw)['sha256']=='5da5e9cd174ec2c03e503f6fd90703e8d8b7037ae829b5fee8ef946f833bef43','whole original reviewed parent')
    files=parent['files'];includes=d['compact_includes'];after=d['whole_edit']['after_text']
    archiver=files['tools/archive_evidence.py'];need(pin(archiver.encode())==parent['pins']['tools/archive_evidence.py'],'exact unmodified original archiver')
    with tempfile.TemporaryDirectory(prefix='hepta-compact-fixture-')as directory:
        base=Path(directory);runner=base/'runner';repo=base/'repo';runner.mkdir();repo.mkdir();roots={'runner-temp':runner,'workspace':repo};selected={}
        for name in includes:
            parts=name.split('/');dest=roots[parts[0]].joinpath(*parts[1:]);dest.parent.mkdir(parents=True,exist_ok=True)
            if name in d['optional_failure_or_actual_binding_paths']:continue
            if name=='runner-temp/combined-ci/stage-processes':
                dest.mkdir();dest=dest/'stage-1.runner.stdout';name+='/stage-1.runner.stdout'
            if parts[0]=='workspace':
                relative='/'.join(parts[1:]);content=(after if relative=='.github/workflows/typed-chain2073-native-baseline.yml'else files[relative]).encode()
            elif name.endswith('/strict-oracle.lock'):content=b''
            else:content=(b'SYNTHETIC_TRANSPORT_ONLY\n'+name.encode()+b'\n')*101
            dest.write_bytes(content);dest.chmod(0o600);selected[name]=content
        for rel in ('installed-reference/lib/omitted.dat','private-reference/lib/omitted.dat','wheels/omitted.whl'):
            target=runner/'typed-chain2073-native-baseline-ci'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b'EXCLUDED_BULKY_BODY')
        source=base/'original_archive.py';source.write_text(archiver)
        spec=importlib.util.spec_from_file_location('original_compact_fixture_archiver',source);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        out=runner/'typed-chain2073-reference-compact-evidence';manifest=module.pack(out,roots,includes)
        checker=base/'inline.py';checker.write_text(d['complete_inline_checker'])
        result=subprocess.run([sys.executable,'-I','-S','-B',str(checker)],env=dict(os.environ,RUNNER_TEMP=str(runner),REFERENCE_OUTCOME='success'),capture_output=True,timeout=30)
        need(result.returncode==0,('complete embedded transport checker',result.stderr.decode()))
        actual={}
        with tarfile.open(out/'native-evidence.tar','r:')as archive:
            for member in archive:
                if member.isdir():continue
                need(member.isfile()and member.mode==0o600,'regular fixture with original mode')
                stream=archive.extractfile(member);value=stream.read();need(stream.read(1)==b'','complete member EOF');actual[member.name]=value
        need(actual==selected,'all original selected bytes; no excluded body')
        receipt=json.loads((out/'compact-selection.json').read_bytes())
        need(receipt['status']=='COMPLETE_REFERENCE23_TRANSPORT'and receipt['reference23_complete']is True,'transport completeness')
        proof=dict(status='PASS_REAL_COMPACT_ARCHIVE_SELECTION_FIXTURE',input_kind='SYNTHETIC_TRANSPORT_ONLY_NOT_REFERENCE_OBSERVATIONS',delta=pin(raw),original_archiver=pin(archiver.encode()),selected_regular_files=len(selected),all_selected_full_bytes_equal=True,original_modes_equal=True,excluded_dummy_bodies=3,fixture_payload_bytes=sum(map(len,selected.values())),fixture_tar_bytes=manifest['archive']['size'],fixture_inline_stdout=result.stdout.decode(),reference_executed=False,native_executed=False,numerical_qualification=False)
    result_raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb')as f:f.write(result_raw)
    need(a.output.read_bytes()==result_raw,'whole proof readback');print(json.dumps(dict(status=proof['status'],**pin(result_raw)),sort_keys=True))

if __name__=='__main__':main()
