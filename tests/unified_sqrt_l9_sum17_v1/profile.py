"""Complete actual common2662 build admission for the unchanged original Sum gate."""
import hashlib,importlib.util,json,sys,types
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-historical51-original-source-v4/repository')
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
FUNCTIONS,UNITS=2662,51
READER_SHA='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78'
def need(ok,message):
    if not ok:raise ValueError(message)
def context(bind):
    bind(Path(__file__).resolve())
    path=CURRENT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
    raw=bind(path,'259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13')
    image=types.ModuleType('sum17_complete_common2662_image');image.__file__=str(path)
    sys.modules[image.__name__]=image;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),image.__dict__)
    config=CURRENT/'sum17-source-preflight-v1/admission-config.json'
    bind(config);module=image.install(config);profile=module.Profile(config)
    need(profile.repository==ROOT and profile.build_directory==CURRENT/'paired-v1/native-first','explicit complete current image and original source repository')
    return image,profile
def complete_binding(directory,bind,expected=None):
    directory=Path(directory).resolve(strict=True);image,profile=context(bind)
    build=profile.admit_build(directory,bind,expected)
    proof_path=Path(profile.config['derivations_directory'])/'common2662-fresh-complete20-proof.json'
    proof=json.loads(bind(proof_path))
    image.validate(proof,CURRENT/'paired-v1/report.json',bind)
    need(build['functions']==FUNCTIONS and len(build['units'])==UNITS and len(build['processes'])==52,
        'every actual51 compiler, linker and160 products in the full20 proof')
    return build,proof
def admit_build(directory,bind,expected=None):
    build,bound=complete_binding(directory,bind,expected)
    build['common2662_complete_binding']=bound
    return build
def source_inverse(source,bind):
    image,profile=context(bind)
    return profile.restore_800(source,bind)
