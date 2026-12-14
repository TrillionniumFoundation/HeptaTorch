"""Use the unchanged complete clone1888 production build reader."""
import hashlib,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
READER=ROOT/'tools/current_runtime/rankn_clone_common_v1/check_build.py'
READER_SHA256='c7f53ca67983c8e98dae7d6209d30b07037b9bfb1d5797f86c9650051156ba44'
PROFILE_SHA256='8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2'
def module():
    assert hashlib.sha256(READER.read_bytes()).hexdigest()==READER_SHA256
    assert hashlib.sha256(READER.with_name('profile.json').read_bytes()).hexdigest()==PROFILE_SHA256
    spec=importlib.util.spec_from_file_location('frozen_clone1888_build_reader',READER)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value
def bind_build(report_path,binary):
    result=module().bind_build(Path(report_path),Path(binary))
    assert result['complete_common1877_inverse'] is True
    assert result['parent_native_acceptance_inherited'] is False
    return result
def check_cold_pair(first,second):
    return module().reader().check_cold_pair(Path(first),Path(second))
