"""Restore exact3924 inputs on Primary with new physical identities and no native execution."""
from pathlib import Path
import base64, hashlib, importlib.util, json, os, stat, sys
HERE = Path(__file__).resolve().parent
WORK = HERE.parent
sp = importlib.util.spec_from_file_location('original_recovery_helpers', WORK/'scan3924-audit-tail-v1/check.py')
Q = importlib.util.module_from_spec(sp)
sp.loader.exec_module(Q)
read, pin, need = Q.read, Q.pin, Q.need
OLD = Path('/tmp/HeptaTorch-scan3924-native-H-v2')
SOURCE = Path('/tmp/HeptaTorch-scanad3924-common-graph-H-v2')
PART = Path('/tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition')
BASE = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis')
FROZEN = BASE/'package/capacity/frozen-builder'
BUILDER = FROZEN/'tools/current_runtime/integrated_is_set_to1317_v1'
REBUILT = Path('/run/heptatorch-scan3924-audit-relocation-v1')
LIVE = Path('/run/heptatorch-scalar65-review-recovered-live32-v1/live32-source/basis')
outputs = {}
def save(path, raw, mode=0o644):
    path = Path(path)
    need(not path.is_symlink(), 'no restored source alias')
    existed = path.exists()
    if not existed:
        Q.save(path, raw)
        path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         'entire restored bytes/mode: '+str(path))
    outputs[str(path)] = dict(**Q.INPUTS[str(path)], existed_identical=existed)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'checked isolated recovery')
    os.umask(0o022)
    read(WORK/'scan3924-audit-tail-v1/check.py')
    for filename in ('source-blobs.json','cached-gates.json','control-blobs.json'):
        for row in json.loads(read(HERE/filename))['files']:
            if '/paired-native-v3/' in row['destination']:
                continue
            raw = row['content'].encode()
            need(pin(raw) == {k:row[k] for k in ('bytes','sha256')}, 'whole source transport')
            if 'git_blob' in row:
                need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == row['git_blob'],
                     'immutable original Git blob')
            save(row['destination'], raw)
    full = read(WORK/'scan3924-transfer/aggregate.hepta', Q.FULL_BEFORE)
    save(SOURCE/'generated/aggregate.hepta', full)
    pkg = SOURCE/'source'
    authored = {n:s.encode() for n,s in json.loads(read(pkg/'functions.json')).items()}
    hooks = json.loads(read(pkg/'derivation.json'))['hooks']
    need(len(authored)==78 and len(hooks)==17, 'complete authored78 and original17 hooks')
    suffix = read(pkg/'math-after.hepta') + b''.join(b for n,b in authored.items() if n not in hooks)
    need(full.endswith(suffix), 'entire appended18 and61 bodies')
    parent = full[:-len(suffix)]
    for name in reversed(hooks):
        original = read(WORK/'scan3924-source/basis'/(name+'.hepta'))
        need(parent.count(authored[name]) == 1, 'one complete current hook')
        parent = parent.replace(authored[name], original, 1)
    need(pin(parent)==dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6'),
         'whole original3845 inverse')
    save('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta', parent)
    save('/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta',read(pkg/'math-before.hepta'))
    save('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta',
         read(WORK/'canonical800-recovery-v1/canonical800.hepta','aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'))
    save(BUILDER/'build_portable.py',read(OLD/'projection-package/basis-build-portable.py'))
    D = Q.module(OLD/'projection-package/basis-build-portable.py','primary_original_parser')
    checks = {}
    for source,target,count,digest in (
        (REBUILT/'reconstructed-old31-v1',PART,31,'89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5'),
        (REBUILT/'reconstructed-original32-v1',OLD/'original-partition',32,'d3c8742dbd1cd9c6f2fd2b9b9c13ff0ada0d8ba384aeaec45db9e1b76e0f9a09')):
        manifest_raw = read(source/'manifest.json',digest)
        manifest = json.loads(manifest_raw)
        need(len(manifest['units'])==count,'entire original unit population')
        save(target/'manifest.json',manifest_raw)
        save(target/'runtime.hepta',read(source/'runtime.hepta',Q.PROJECTED_BEFORE))
        for row in manifest['units']:
            save(target/row['path'],read(source/row['path'],row['sha256']))
        _,_,checks[str(count)] = D.check_sources(manifest,target,read)
    for name in ('rng03','owners'):
        save(BUILDER/(name+'.hepta'),read(PART/'units'/(name+'.hepta'),D.SUPPORT[name]))
    for name,target,wanted in (
        ('portable-image16.py','tools/current_runtime/linker_image16_v1/portable.py','26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c'),
        ('image16-lock.json','tools/current_runtime/linker_image16_v1/native-lock.json','90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'),
        ('portable-input32.py','tools/current_runtime/linker_input32_v1/portable.py','1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e')):
        save(FROZEN/target,read(LIVE/name,wanted))
    transport = HERE/'native-inputs.json'
    if transport.exists():
        for row in json.loads(read(transport))['files']:
            raw = base64.b64decode(row['data_base64'],validate=True)
            need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole fixed native input')
            save(row['destination'],raw,row['mode'])
    for path,row in list(Q.INPUTS.items()):
        read(path,{k:row[k] for k in ('bytes','sha256')})
    report = dict(status='PASS_FIXED_INPUT_RESTORATION_BEFORE_PROJECTOR',source=pin(full),parent3845=pin(parent),
        original_source_checks=checks,inputs=Q.INPUTS,outputs=outputs,historical_physical_identities_transferred=False,
        native_executed=False,compiler_executed=False,original_projector_reexecuted=False,numerical_qualification=False)
    out = HERE/('materialization-with-native.json' if transport.exists() else 'materialization-source.json')
    need(not out.exists(),'fresh actual restoration record')
    Q.save(out,Q.encode(report))
    print(json.dumps(dict(status=report['status'],inputs=len(Q.INPUTS),outputs=len(outputs),original_units=[31,32],
        native_input_transport_present=transport.exists()),sort_keys=True),flush=True)
if __name__=='__main__':
    main()
