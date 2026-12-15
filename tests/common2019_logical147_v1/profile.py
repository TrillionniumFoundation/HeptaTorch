"""Expose the complete current2019 admission through the original76 interface."""
import importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BINDING=ROOT/"tests/common2019_original35_v1/binding.py"
BINDING_SHA="20b4cd09a61762d81fcee61868288f4d73b50db3907ea6303188d9748f5508c6"
spec=importlib.util.spec_from_file_location("original76_complete2019_binding",BINDING)
binding=importlib.util.module_from_spec(spec)
raw=BINDING.read_bytes()
import hashlib
assert hashlib.sha256(raw).hexdigest()==BINDING_SHA
exec(compile(raw,str(BINDING),"exec",dont_inherit=True,optimize=0),binding.__dict__)
SOURCE,IMAGE=binding.SOURCE,binding.IMAGE
FUNCTIONS,UNITS=2019,37

def admit_build(directory,bind,expected=None):
    binding.require(not sys.flags.optimize and isinstance(expected,str) and len(expected)==64,
                    "enabled assertions and the exact actual build digest")
    directory=Path(directory).resolve(strict=True)
    inputs=binding.Inputs()
    inputs.bind(Path(__file__))
    inputs.bind(BINDING,BINDING_SHA)
    admitted,bodies=binding.bind_build(directory,expected,inputs)
    original=inputs.bind(directory/"build.json",expected)
    built=json.loads(original)
    binding.require(built["functions"]==len(bodies)==FUNCTIONS and len(built["units"])==UNITS
                    and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE,
                    "the complete actual build receipt is returned unchanged")
    artifacts=admitted["complete_native_artifacts"]
    binding.require(len(artifacts["artifacts"])==117,"all117 native artifacts")
    for name,row in artifacts["artifacts"].items():
        relative=Path(name)
        binding.require(not relative.is_absolute() and ".." not in relative.parts,
                        "exact relative native artifact path")
        data=inputs.bind(directory/relative,row["sha256"])
        binding.require(len(data)==row["bytes"],"complete native artifact size")
    for path,row in ((directory/"manifest.json",artifacts["manifest"]),
                     (directory.parent/"candidate.json",admitted["candidate"])):
        binding.require(len(inputs.bind(path,row["sha256"]))==row["bytes"],"entire manifest and candidate receipt")
    for path,row in admitted["source_files"].items():
        binding.require(len(inputs.bind(Path(path),row["sha256"]))==row["bytes"],"all actual build producer inputs")
    binding.require(not inputs.recheck(),"complete inputs unchanged around build admission")
    for path,row in inputs.records.items():
        data=bind(Path(path),row["sha256"])
        binding.require(len(data)==row["bytes"],"all complete build inputs enter the original caller custody")
    return built
