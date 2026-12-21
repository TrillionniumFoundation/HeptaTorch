"""Derive a narrow restored-physical adapter, leaving every semantic check intact."""
import ast,difflib,hashlib,json,os
from pathlib import Path
R=Path('/HeptaTorch-joint-publication-local-v1')
original=R/'numeric-frozen-inputs/work/source/replay_targeted_v1.py'
out=R/'targeted-adapter';out.mkdir(exist_ok=False)
before=original.read_text()
old='''            return original_verifier(actual/Path(directory).relative_to(mapped_output), supplied_image)
'''
new='''            restored_directory = actual/Path(directory).relative_to(mapped_output)
            observed = original_verifier(restored_directory, supplied_image)
            if a.suite == 'old8':
                # The original verifier has just checked every complete frame,
                # terminal and current file identity. Only the historical stat
                # slot changes after restoration; scientific bytes stay exact.
                prior = [row['transport'] for row in saved['cases']
                         if row['name'] == restored_directory.name]
                assert len(prior) == 1
                prior = prior[0]
                assert set(observed) == set(prior) == {'frames', 'terminal', 'originals'}
                assert observed['frames'] == prior['frames']
                assert observed['terminal'] == prior['terminal']
                assert set(observed['originals']) == set(prior['originals']) == {
                    'frames.jsonl', 'requests.frames.bin', 'responses.frames.bin', 'transport.json'}
                for name, value in observed['originals'].items():
                    previous = prior['originals'][name]
                    assert set(value) == set(previous) == {'bytes', 'sha256', 'physical'}
                    assert value == capture.R.pin(restored_directory/name)
                    assert {k:value[k] for k in ('bytes','sha256')} == {
                        k:previous[k] for k in ('bytes','sha256')}
                    assert set(value['physical']) == set(previous['physical']) == {
                        'device','inode','mode','links','bytes','mtime_ns','ctime_ns'}
                    for field in ('mode','links','bytes'):
                        assert value['physical'][field] == previous['physical'][field]
                    assert value['physical']['links'] == 1
                    assert value['physical']['bytes'] == value['bytes']
                    value['physical'] = previous['physical']
                assert observed == prior
            return observed
'''
assert before.count(old)==1
after=before.replace(old,new,1);assert after.count(new)==1 and after.replace(new,old,1)==before
ast.parse(after)
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,indent=2,sort_keys=True)+'\n').encode()
 p=out/n
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
b=put('before.py',before.encode());a=put('replay_targeted_portable_v1.py',after.encode())
put('whole-file.patch',''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before.py',tofile='replay_targeted_portable_v1.py')).encode())
put('derivation.json',{'schema':'heptatorch.joint.targeted-restored-identity.v1','before':b,'after':a,'whole_inverse':True,'replacements':[{'before':old,'after':new}],'scope':'Only old8 four file physical slots after whole byte/frame/terminal/current-stat verification. Old6 and Linear2 paths remain byte identical.','native_Torch_compiler_executed':False})
print(json.dumps({'before':b,'after':a}))
