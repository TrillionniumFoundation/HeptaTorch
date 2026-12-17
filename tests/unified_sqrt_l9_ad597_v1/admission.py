"""Read all new paired products and reconstruct all twenty source stages."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
READER=HERE.parent/'unified_sqrt_l9_build_v1'
PINS={'README.md': {'bytes': 828, 'sha256': 'abee662c05590ab00af1dc1f51465845bd64600dcf41ddeb6012aa3939ea7614'}, 'basis-build-reader.py': {'bytes': 8186, 'sha256': '58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c'}, 'basis-source-replay.py': {'bytes': 10595, 'sha256': 'a0bbf31eb26e68c6d6c7391e7ee2a538de26933a9ee281ba8cff625d4136ecd0'}, 'build-reader-edits.json': {'bytes': 6709, 'sha256': 'ab42f1e15531963627704d77ddaf82d9980b024e16b296ba0bee4818f82eb065'}, 'recheck-wrapper-inverse.json': {'bytes': 10850, 'sha256': '938fd01554b28a0abd7fc033a5ce9685c0ea977489c8974033ad0bffe1d0c324'}, 'recheck.py': {'bytes': 6345, 'sha256': '7e8ce04c71d4a041c1f2cb5138edb89acce8f3da4837dbe99ba7c87699e23cd5'}, 'source-replay-edits.json': {'bytes': 2675, 'sha256': '809ec5653ff6dd983c3d1616365ab48029bc109d90708de2483cad0aa1f6f243'}, 'source_replay.py': {'bytes': 10592, 'sha256': '5eec5057c38ad98defa8a03b9c457138cb28f485dd3bbdeb5fe5a5f205170ab2'}}
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def recheck(build_report,source_package):
    assert {p.name for p in READER.iterdir()}==set(PINS)
    for name,pin in PINS.items():
        path=READER/name;assert path.is_file() and not path.is_symlink()
        assert identity(path.read_bytes())==pin
    spec=importlib.util.spec_from_file_location('unified_l9_complete_actual_build_reader',READER/'recheck.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    proof=module.recheck(build_report,source_package)
    for name,pin in PINS.items():assert identity((READER/name).read_bytes())==pin
    return proof
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--build-report',type=Path,required=True)
    p.add_argument('--source-package',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();proof=recheck(a.build_report,a.source_package)
    with a.output.open('x') as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ('status','source_sha256','native_sha256','counts',
        'complete_files_rechecked','complete_reports_rechecked')},sort_keys=True),flush=True)
if __name__=='__main__':main()
