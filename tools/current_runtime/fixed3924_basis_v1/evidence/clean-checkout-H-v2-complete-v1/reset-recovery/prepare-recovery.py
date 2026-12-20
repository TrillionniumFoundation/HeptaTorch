from pathlib import Path
import base64, hashlib, json, stat

R = Path('/run/heptatorch-fixed3924-postreset-v1')
B = R / 'publication'
NS = 'tools/current_runtime/fixed3924_basis_v1/evidence/clean-checkout-H-v2-complete-v1'
OLD = json.loads((R / 'old-prepared-rows.json').read_bytes())
INDEX = {r['path'][len(NS)+1:]: r for r in OLD}

def enc(v):
    return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def oid(b):
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def save(p, b, expected=None):
    if expected is not None:
        assert pin(b) == {k:expected[k] for k in ('bytes','sha256')}, p
        assert oid(b) == expected['git_blob'], p
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        assert p.read_bytes() == b, p
    else:
        with p.open('xb') as f:
            f.write(b)
        p.chmod(0o644)
    assert p.read_bytes() == b and stat.S_IMODE(p.stat().st_mode) == 0o644

specs = {
    'originals': dict(bytes=5467400, sha256='2480aa96f750de56d76589a505cb19af7439ad8c502fccf894fa2184f6189d3b'),
    'independent': dict(bytes=239516, sha256='2b75ef5d9a72b849ac6d7297e4d56ed41d77c2a50a7ef41ca76cddd9edc6e67c'),
}
counts = {}
for kind, spec in specs.items():
    buf = bytearray(spec['bytes']); present = bytearray(spec['bytes'])
    for p in sorted((R/'chunks'/kind).glob('*.bin')):
        off = int(p.stem); raw = p.read_bytes()
        assert len(raw) == min(65536, spec['bytes']-off)
        assert off % 65536 == 0 and 0 <= off < spec['bytes']
        assert not any(present[off:off+len(raw)])
        buf[off:off+len(raw)] = raw
        present[off:off+len(raw)] = b'\x01'*len(raw)
    parts = []; ready = []
    for i, off in enumerate(range(0, len(buf), 49152)):
        name = 'parts/part-%04d.json' % i
        old = INDEX[kind+'/'+name]
        parts.append(dict(path=name, encoded={k:old[k] for k in ('bytes','sha256')}))
        raw = bytes(buf[off:off+49152])
        if not all(present[off:off+len(raw)]):
            continue
        payload = enc(dict(schema='heptatorch.fixed3924.complete-H-part.v1', kind=kind,
                           index=i, offset=off, raw=pin(raw), data_base64=base64.b64encode(raw).decode()))
        save(B/kind/name, payload, old)
        ready.append(i)
    idx = enc(dict(schema='heptatorch.fixed3924.complete-H-transport.v1', kind=kind,
                   archive=spec, chunk_bytes=49152, parts=parts))
    save(B/kind/'transport-index.json', idx, INDEX[kind+'/transport-index.json'])
    if all(present):
        assert pin(buf) == spec
        save(R/(kind+'.xz'), bytes(buf))
    counts[kind] = dict(complete=len(ready), expected=len(parts), missing=[i for i in range(len(parts)) if i not in ready], whole_archive_restored=all(present))

oldrows = [{k:v for k,v in r.items() if k != 'source'} for r in OLD if not r['path'].endswith('/publication-manifest.json')]
for row in oldrows:
    row['path'] = row['path'][len(NS)+1:]
oldmanifest = dict(schema='heptatorch.fixed3924.complete-H-publication.v1', files=oldrows,
    listed_files=len(oldrows), logical_bytes=sum(r['bytes'] for r in oldrows),
    source_commit='fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae',
    actual=dict(cases=363,tool_processes=64,units_per_build=31,paired_products=34,restored_basis_files=69,staged_public_inputs=182),
    complete_originals=dict(files=3544,logical_bytes=390521208,unique_blobs=2244),
    independent_metadata_files=8, portable_restore_actual_pass=True,
    complete_native_and_reference_inputs_in_originals_or_pinned_upstream_Git=True,
    original_metadata_v2_client_launch_ack_retained=False,
    metadata_v2_exact_request_terminal_full_streams_source_products_retained=True,
    old_Primary_raw_custody_incomplete_preserved=True,default_runtime_promoted=False,
    full_pytorch_rewrite_complete=False,project_gates_17='HOLD')
save(B/'reset-recovery/previous-publication-manifest.json',enc(oldmanifest),INDEX['publication-manifest.json'])
save(B/'reset-recovery/previous-prepared-rows.json',(R/'old-prepared-rows.json').read_bytes())

missing = [dict(path=k, **{a:v[a] for a in ('bytes','sha256','git_blob')})
           for k,v in INDEX.items() if k.startswith('portable-proof/') and k != 'portable-proof/report.json']
loss = dict(schema='heptatorch.fixed3924.Primary-portable-ledger-reset-loss.v1',
    status='HISTORICAL_ACTUAL_PASS_WITH_INCOMPLETE_RAW_CUSTODY',
    original_session=7316, actual_exit_code=0, original_files_restored=3544,
    original_actual_native_363_and_H_independent_archives_unchanged_and_retained=True,
    old_portable_proof_archive=dict(bytes=188976,sha256='dd95dbfbb4218622cc94512a226afb6469e80908f0a9bb35ae9ce157b54378f5'),
    missing_after_Primary_reset=missing,
    report_and_full_client_control_preserved=True,
    old_portable_physical_ledger_regenerated=False,
    new_H_decoder_run_is_distinct_physical_restoration=True,
    native_or_Torch_replayed=False,restored_physical_qualification_transferred=False,
    default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
save(B/'reset-recovery/old-Primary-raw-custody.json',enc(loss))
print(json.dumps(dict(status='PASS_EXACT_REGENERABLE_PARTS_AND_PRE_RESET_MANIFEST',parts=counts,
                     old_manifest=pin(enc(oldmanifest))),sort_keys=True))
