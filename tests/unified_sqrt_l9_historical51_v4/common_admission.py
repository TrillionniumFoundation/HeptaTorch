"""Fresh complete20 admission and whole2662-to800 inverse for original51 cases."""
import importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import verify_successor
ROOT=Path('/data/heptatorch-26f138-historical51-original-source-v4/repository')
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
CONFIG=CURRENT/'historical51-source-preflight-v4/admission-config.json'
IMAGE_PATH=CURRENT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
IMAGE_SHA='259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13'
spec=importlib.util.spec_from_file_location('historical51_complete_common2662_image',IMAGE_PATH)
image=importlib.util.module_from_spec(spec);sys.modules[spec.name]=image;spec.loader.exec_module(image)
image.base.read(IMAGE_PATH,IMAGE_SHA)
SOURCE,IMAGE,FUNCTIONS,UNITS=image.SOURCE,image.IMAGE,2662,51
def current():
    verify_successor.verify()
    module=image.install(CONFIG);profile=module.Profile(CONFIG)
    image.base.need(profile.repository==ROOT and profile.build_directory==CURRENT/'paired-v1/native-first','one actual original repository and common2662 build')
    return profile
def admit_build(directory,bind,expected=None):
    profile=current();built=profile.admit_build(directory,bind,expected)
    image.base.need(built['functions']==FUNCTIONS and len(built['units'])==UNITS,'whole actual build census')
    return built
def restore_800(source,bind):
    profile=current();return profile.restore_800(source,bind)
