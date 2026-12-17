#!/usr/bin/env python3
"""Preserve complete source identities while replaying the failed R3 Owner."""
import base64
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat
import sys
import time

ROOT = Path(__file__).resolve().parent
PRIOR = Path('/dev/shm/heptatorch-resource7-proof-encoding-c10d-v1')
REPO = ROOT / 'repository'
HERE = REPO / 'tools/current_runtime/successor_image16_v1'
OLD_SHA = '5018ca7dfe66ff910f49123a28e4797fcf507b6c763a9ff940e9fa823025b3b1'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj

def install():
    payload = json.loads((PRIOR / 'failure-inputs.json').read_bytes())
    downloaded = json.loads((ROOT / 'downloaded-inputs.json').read_bytes())
    HERE.mkdir(parents=True)
    for name in ('bounded_guard.py','fe_partition.py','resource_audit_domain.py','resource-audit-pins.json.gz'):
        shutil.copyfile(PRIOR/'repository/tools/current_runtime/successor_image16_v1'/name, HERE/name)
        (HERE/name).chmod(0o644)
    mark = base64.b64decode(downloaded['mark']['content'])
    assert sha(mark) == '4669ddb77a176a3c7ff163ae3e8ddfcacdb3ae4eaca439114bfc2e06fd90f45e'
    (HERE/'resource_mark_domain.py').write_bytes(mark)
    original = payload['original_helper'].encode()
    assert sha(original) == OLD_SHA
    helper_path=HERE/'resource_mark_owner_binding.py'
    helper_path.write_bytes(original)
    (ROOT/'original-resource_mark_owner_binding.py').write_bytes(original)
    original_owner = REPO/'tests/differentiable_view_preserve_resource_review/owner_view05.py'
    original_owner.parent.mkdir(parents=True)
    shutil.copyfile(PRIOR/'repository/tests/differentiable_view_preserve_resource_review/owner_view05.py', original_owner)
    owner_bytes=original_owner.read_bytes()
    assert sha(owner_bytes)=='4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f'
    proof=copy.deepcopy(payload['r3_header']['original_owner_derivation'])
    proof['original_path']=str(original_owner)
    derived=owner_bytes
    for edit in proof['edits']:
        before,after=bytes.fromhex(edit['before_hex']),bytes.fromhex(edit['after_hex'])
        assert derived.count(before)==edit['count']
        derived=derived.replace(before,after,edit['count'])
    assert sha(derived)==proof['derived_sha256']=='d95fef528f0320a5fa718c112e8cc8e10dbbbd70a3c0c068d5f5942afcadf5bf'
    owner_directory=ROOT/'derived-original-owner';owner_directory.mkdir()
    derived_path=owner_directory/'owner_view05.py';derived_path.write_bytes(derived)
    packed=base64.b64decode(downloaded['owner']['data_base64'])
    assert downloaded['owner']['eof'] is True and len(packed)==downloaded['owner']['size']
    assert sha(packed)==downloaded['owner']['chunk_sha256']
    raw=gzip.decompress(packed)
    assert len(raw)==2271888 and sha(raw)=='d1dd4fea69a6788a04365a3966b04a2fded490806f029ce75674469ab1d6b337'
    (ROOT/'actual-failed-owner.gz').write_bytes(packed)
    budget=base64.b64decode(downloaded['budget']['content'])
    fixture=payload['r3_original_fixture'].encode()
    actual=(PRIOR/'actual.hepta').read_bytes()
    canonical=(PRIOR/'repository/tools/current_runtime/source/runtime.hepta').read_bytes()
    for name,value in [('actual.hepta',actual),('canonical.hepta',canonical),('original-r3-budget.json',budget),('original-r3-fixture.py',fixture)]:
        (ROOT/name).write_bytes(value)
    (ROOT/'actual-failed-capture-source.json').write_bytes(payload['r3_header_raw'].encode())
    dump(ROOT/'actual-failed-copied-owner-info.json',payload['derived_copy_info'])
    return original,helper_path,original_owner,derived_path,owner_directory,proof,raw,budget,fixture,actual,canonical

def main():
    started=time.monotonic()
    original,hp,op,dp,od,proof,raw,budget,fixture,actual,canonical=install()
    args=(REPO,None,actual,canonical,budget,fixture,raw,[4,5],lambda p: Path(p).read_bytes())
    kw=dict(original_owner_derivation=proof,owner_directory=od)
    op.chmod(0o644);dp.chmod(0o600)
    before=module(hp,'r3_mode_before')
    try:
        before.capture(args[0],ROOT/'before-real-mode-failure',*args[2:],**kw)
    except ValueError as exc:
        assert str(exc)=='original R3 complete marker Owner binding: every recorded original source identity and its unchanged original provenance'
        observed_error=str(exc)
    else:
        raise AssertionError('original complete identity check must reject the actual mode loss')
    before_header=json.loads((ROOT/'before-real-mode-failure/source.json').read_bytes())
    assert before_header['original_derived_owner_source']['mode']==0o600
    assert stat.S_IMODE((ROOT/'before-real-mode-failure/owner/derived-owner.py').stat().st_mode)==0o644
    old_line=b'        save(target / name, gzip.compress(raw, compresslevel=1, mtime=0) if name.endswith(".gz") else raw)\n'
    new_line=b'        save(target / name, gzip.compress(raw, compresslevel=1, mtime=0) if name.endswith(".gz") else raw,\n             original_pin["mode"] if name == "owner/original-owner.py" else 0o644)\n'
    old_derived=b'    save(target / "owner/derived-owner.py", derived)\n'
    new_derived=b'    save(target / "owner/derived-owner.py", derived, derived_pin["mode"])\n'
    assert original.count(old_line)==original.count(old_derived)==1
    fixed=original.replace(old_line,new_line,1).replace(old_derived,new_derived,1)
    assert fixed.replace(new_line,old_line,1).replace(new_derived,old_derived,1)==original
    hp.write_bytes(fixed)
    fixed_reader=module(hp,'r3_mode_after')
    positive=[]
    for om,dm in [(0o644,0o600),(0o600,0o644),(0o600,0o600),(0o644,0o644)]:
        op.chmod(om);dp.chmod(dm)
        target=ROOT/f'after-{om:o}-{dm:o}'
        result=fixed_reader.capture(args[0],target,*args[2:],**kw)
        again=fixed_reader.readback(target,args[-1])
        assert again==result
        header=json.loads((target/'source.json').read_bytes())
        assert header['original_owner_source']['mode']==om and header['original_derived_owner_source']['mode']==dm
        assert stat.S_IMODE((target/'owner/original-owner.py').stat().st_mode)==om
        assert stat.S_IMODE((target/'owner/derived-owner.py').stat().st_mode)==dm
        positive.append(dict(original_mode=om,derived_mode=dm,all_capture_readback_fields_equal=True,
            proof_sha256=sha(fixed_reader.encoded(result)),root_node=result['complete_recomputed_result']['root_node'],
            reachable_nodes=result['complete_recomputed_result']['reachable_nodes']))
    target=ROOT/'after-644-600'
    negative=[]
    for rel,mode in [('owner/derived-owner.py',0o644),('owner/original-owner.py',0o600)]:
        path=target/rel;old_mode=stat.S_IMODE(path.stat().st_mode)
        original_manifest=(target/'manifest.json').read_bytes()
        path.chmod(mode)
        refreshed=json.loads(original_manifest)
        refreshed['files']=fixed_reader.census(target,args[-1],skip=('manifest.json',))
        (target/'manifest.json').write_bytes(fixed_reader.encoded(refreshed))
        try:
            fixed_reader.readback(target,args[-1])
        except ValueError as exc:
            assert 'every recorded original source identity' in str(exc)
            negative.append(dict(changed=rel,new_mode=mode,refreshed_outer_manifest=True,error=str(exc)))
        else:
            raise AssertionError('whole provenance mode must remain enforced')
        path.chmod(old_mode);(target/'manifest.json').write_bytes(original_manifest)
    assert fixed_reader.readback(target,args[-1])['complete_recomputed_result']['reachable_nodes']==[4,5]
    report=dict(schema='heptatorch.original-r3-owner-mode-preservation.v1',status='PASS_ACTUAL_FAILED_OWNER_COMPLETE_REPLAY_ONLY',
       source={'before_bytes':len(original),'before_sha256':sha(original),'after_bytes':len(fixed),'after_sha256':sha(fixed),
               'after_git_sha1':hashlib.sha1(b'blob '+str(len(fixed)).encode()+b'\0'+fixed).hexdigest(),
               'whole_file_inverse_exact':True},actual_failure_source_sha256=sha((ROOT/'actual-failed-capture-source.json').read_bytes()),
       actual_owner={'bytes':len(raw),'sha256':sha(raw)},original_failure_reproduced=observed_error,
       positives=positive,negative_controls=negative,complete_original_decode_verify_and_marker_word_model_executed=True,
       provenance_equalities_removed=False,native_or_Torch_executed=False,original_oom_numerical_recipe_executed=False,
       actual7_qualified=False,elapsed_seconds=time.monotonic()-started)
    dump(ROOT/'report.json',report)
    print(json.dumps(report,sort_keys=True))

if __name__=='__main__':
    main()
