"""Unregistered source-owned verifier for two complete native ScalarType contracts.

Only immutable Snapshot bytes are consumed. This module performs no filesystem
or network reads, starts no programs and does not import code from evidence.
build_specs is a source-reviewed registration factory; production registration
and the canonical runtime are deliberately unchanged.
"""
import collections,gzip,hashlib,io,json,re,stat,struct,sys,traceback,zipfile
from pathlib import Path as HostPath, PurePosixPath
from types import SimpleNamespace

SCHEMAS=("can_cast(ScalarType from_, ScalarType to) -> bool",
         "promote_types(ScalarType type1, ScalarType type2) -> ScalarType")
REQUIRED_ROLES=frozenset(("native_image","build","execution","reference","readback"))
MANIFEST="tools/current_runtime/source/manifest.json"
def need(value,message):
    if not value: raise ValueError(message)
def require(value,message): need(value,message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):
    need(isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value),
         "expected a lowercase SHA-256")
    return value
def unique_object(pairs):
    out={}
    for key,value in pairs:
        need(key not in out,"duplicate JSON key: "+key)
        out[key]=value
    return out
def reject_constant(value):raise ValueError("non-finite JSON: "+value)
def strict_json(raw):
    return json.loads(raw,object_pairs_hook=unique_object,parse_constant=reject_constant)
def json_bytes(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def relative(root,value):
    need(isinstance(value,str) and value and "\\" not in value,"invalid source path")
    p=PurePosixPath(value)
    need(not p.is_absolute() and str(p)==value and ".." not in p.parts,
         "canonical relative source path")
    return root/p

class Archive:
    def __init__(self,raw,wanted,manifest,roots=None):
        need(type(raw)is bytes and pin(raw)==wanted,"complete source-owned archive identity")
        self.z=zipfile.ZipFile(io.BytesIO(raw))
        infos=self.z.infolist()
        need(0<len(infos)<=4096 and len({i.filename for i in infos})==len(infos),
             "whole bounded unique archive population")
        need(sum(i.file_size for i in infos)<=512*1024*1024,"bounded expanded archive")
        for i in infos:
            name=i.filename;p=PurePosixPath(name)
            need(not p.is_absolute() and str(p)==name and ".." not in p.parts
                 and "\\" not in name and not i.is_dir() and not i.flag_bits&1
                 and 0<=i.file_size<=64*1024*1024,"ordinary contained complete member")
        self.files={}
        if manifest:
            need("manifest.json" in self.z.namelist(),"complete internal archive manifest")
            m=strict_json(self.z.read("manifest.json"))
            need(m["schema"]=="heptatorch.original48.finished-normal-physical-capture.v1",
                 "original complete-file archive format")
            rows=m["rows"]
            need(len(rows)==m["files"] and len({r["original_path"] for r in rows})==len(rows)
                 and len({r["member"] for r in rows})==len(rows),"unique whole-file manifest")
            need(set(self.z.namelist())=={"manifest.json"}|{r["member"] for r in rows},
                 "all and only declared complete archive members")
            need(sum(r["bytes"] for r in rows)==m["logical_bytes"],"whole logical-byte census")
            for row in rows:
                name=row["original_path"];p=PurePosixPath(name)
                need(p.is_absolute() and str(p)==name and ".." not in p.parts,
                     "canonical original absolute file")
                info=self.z.getinfo(row["member"]);rawfile=self.z.read(info)
                need(pin(rawfile)=={k:row[k] for k in ("bytes","sha256")}
                     and stat.S_IMODE(info.external_attr>>16)==row["mode"],
                     "entire original member bytes and permissions")
                self.files[name]=(rawfile,row["mode"])
        else:
            need(roots is not None and len(infos)==307,"whole native capture archive")
            for info in infos:
                label,rel=info.filename.split("/",1)
                need(label in roots,"source-owned native archive root")
                modeword=info.external_attr>>16
                need(stat.S_ISREG(modeword),"ordinary complete native archive member")
                name=roots[label]+"/"+rel
                need(name not in self.files,"unique original capture path")
                self.files[name]=(self.z.read(info),stat.S_IMODE(modeword))
        need(self.z.testzip() is None,"all archive CRCs")
        self.z.close()

class Bundle:
    def __init__(self,archives):
        self.files={};self.generated={};self.reads={}
        for archive in archives:
            for name,record in archive.files.items():
                need(name not in self.files or self.files[name]==record,
                     "same original path has identical complete bytes and mode")
                self.files[name]=record
        bundle=self
        class MemoryPath:
            def __init__(self,value):
                self.p=PurePosixPath(str(value))
            def __str__(self):return str(self.p)
            def __repr__(self):return "MemoryPath("+repr(str(self))+")"
            def __fspath__(self):return str(self)
            def __hash__(self):return hash(str(self))
            def __eq__(self,other):return str(self)==str(other)
            def __lt__(self,other):return str(self)<str(other)
            def __truediv__(self,other):return MemoryPath(self.p/str(other))
            @property
            def name(self):return self.p.name
            @property
            def parts(self):return self.p.parts
            @property
            def parent(self):return MemoryPath(self.p.parent)
            def is_absolute(self):return self.p.is_absolute()
            def as_posix(self):return str(self.p)
            def relative_to(self,other):return MemoryPath(self.p.relative_to(str(other)))
            def resolve(self,strict=False):
                need(self.is_absolute(),"absolute in-memory evidence path")
                if strict:need(self.exists(),"existing in-memory evidence path")
                return self
            def is_symlink(self):return False
            def is_file(self):return str(self) in bundle.files or str(self) in bundle.generated
            def exists(self):
                prefix=str(self).rstrip("/")+"/"
                return self.is_file() or any(n.startswith(prefix) for n in bundle.files)
            def lstat(self):
                need(str(self) in bundle.files,"ordinary archived file")
                raw,mode=bundle.files[str(self)]
                return SimpleNamespace(st_mode=stat.S_IFREG|mode,st_size=len(raw),st_nlink=1)
            def iterdir(self):
                prefix=str(self).rstrip("/")+"/"
                names={n[len(prefix):].split("/",1)[0] for n in bundle.files if n.startswith(prefix)}
                return iter(MemoryPath(prefix+n) for n in sorted(names))
            def rglob(self,pattern):
                need(pattern=="*","fixed complete-file traversal")
                prefix=str(self).rstrip("/")+"/"
                return iter(MemoryPath(n) for n in sorted(bundle.files) if n.startswith(prefix))
        self.Path=MemoryPath
    def read(self,path,wanted=None):
        name=str(path)
        need(name in self.files or name in self.generated,"missing complete archived input: "+name)
        raw=self.generated[name] if name in self.generated else self.files[name][0]
        got=pin(raw)
        if wanted is not None:
            need(got=={k:wanted[k] for k in ("bytes","sha256")},"whole pinned input: "+name)
        need(name not in self.reads or self.reads[name]==got,"same immutable input")
        self.reads[name]=got
        return raw
    def save(self,path,value):
        name=str(path);need(name not in self.files and name not in self.generated,
                            "unique in-memory result path")
        self.generated[name]=json_bytes(value)

LOCKS=json.loads("{\"source\":{\"bytes\":10890086,\"sha256\":\"bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548\"},\"native\":{\"bytes\":12312576,\"sha256\":\"d28d7c4608dd4bb3f14f668f87d9ce720fd7b81202517818c4bf80ebf8e899aa\"},\"execution\":{\"bytes\":3001805,\"sha256\":\"7db005f9b1158440eb7d33cd9bdfcc959c7ff88775da66ce2ad767e5ba02c638\"},\"build\":{\"bytes\":32783272,\"sha256\":\"e113c176dba7d60ccaee80f654064d9ab2a808d60865f30554ec9e140bc8e728\"},\"reference\":{\"bytes\":11629329,\"sha256\":\"6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0\"},\"readback\":{\"bytes\":1600857,\"sha256\":\"d589aec4798bee70ba65a1f1dc2ea1379e7eedf9d79c4fed9931c2fc6543213e\"}}")
NATIVE_ARCHIVE_ROOTS=json.loads("{\"observer-v1\":\"/data/heptatorch-puretype-native-r130-v1\",\"observer-v2-and-failed3308\":\"/data/heptatorch-puretype-native-r130-v2\",\"native3324\":\"/data/heptatorch-puretype-native3324-r131-v1\",\"compiler-diagnostic\":\"/data/heptatorch-puretype-shift-compiler-r130-v1\",\"outer-owner-trace\":\"/data/heptatorch-puretype-outer-owner-trace-r130-v1\",\"original-owner-basis\":\"/data/heptatorch-f64-rankn-fill3219-native-r126-v1/source-native40-v4\",\"new3324-owner-source\":\"/data/heptatorch-root-scalartype-reply3324-r131-v1/source\",\"raw-replay\":\"/data/heptatorch-puretype-capture-audit-r131-v1\"}")
Q_LOCK=json.loads("{\"native_root\":\"/data/heptatorch-puretype-native3324-r131-v1/run-v1\",\"native_report\":{\"bytes\":3001805,\"sha256\":\"7db005f9b1158440eb7d33cd9bdfcc959c7ff88775da66ce2ad767e5ba02c638\"},\"native_config\":{\"schema\":\"heptatorch.puretype3324.actual-native-config.r131.v1\",\"source_index\":{\"bytes\":2285,\"sha256\":\"0151dc3a9fa614597ac5386f85479255ae6c7bbb91603807e6501b2efe2d6c77\"},\"owner_root\":\"/data/heptatorch-f64-rankn-fill3219-native-r126-v1/source-native40-v4\",\"admission\":\"/data/heptatorch-puretype-native3324-r131-v1/run-v1/admission.py\",\"admission_pin\":{\"bytes\":16634,\"sha256\":\"b9ff4f752017661acab23394bf6103b44a6030ae27632527876698d11acaf43d\"},\"paired\":\"/data/heptatorch-root-scalartype-reply3324-r131-v1\",\"source\":{\"bytes\":10890086,\"sha256\":\"bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548\"},\"native\":{\"bytes\":12312576,\"sha256\":\"d28d7c4608dd4bb3f14f668f87d9ce720fd7b81202517818c4bf80ebf8e899aa\"},\"functions\":3324},\"reference_root\":\"/data/heptatorch-puretype-reference-r129-v2\",\"reference_matrix\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/native-matrix.json\",\"reference_matrix_pin\":{\"bytes\":329509,\"sha256\":\"f2b3832666124ea9ae4ecdf1cbadadad5fcbf7cea106392b79457076f50b2fe4\"},\"reference_analysis\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/report.json\",\"reference_analysis_pin\":{\"bytes\":5627,\"sha256\":\"2df99edebcf821660c69f5c8623274e57355e4be0d827b099c9c28336e402c78\"},\"reference_outer\":{\"bytes\":18308,\"sha256\":\"72b51588336d50c3ffbe7ff96174565bb3e0642b77192aeedd176555551073b7\"},\"native_source\":\"/data/heptatorch-puretype-native-r130-v2/source\"}")
OFFICIAL_BRIDGE=json.loads("{\"schema\":\"heptatorch.puretype-official-source-bridge.r129.v1\",\"repository\":\"pytorch/pytorch\",\"target_commit\":\"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457\",\"reference_wheel_git_version\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"reference_wheel_version\":\"2.15.0+cpu\",\"files\":[{\"path\":\"torch/headeronly/core/ScalarType.h\",\"bytes\":17843,\"sha256\":\"0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2\",\"target_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"reference_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.h\",\"bytes\":9475,\"sha256\":\"0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379\",\"target_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"reference_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.cpp\",\"bytes\":10416,\"sha256\":\"1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d\",\"target_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"reference_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.cpp\"},{\"path\":\"aten/src/ATen/native/TypeProperties.cpp\",\"bytes\":5893,\"sha256\":\"5b37d01b4c8658e18cbcdc122db504564373ee856ca6a9b67e076cd70695ac0e\",\"target_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"reference_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TypeProperties.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TypeProperties.cpp\"},{\"path\":\"torch/csrc/utils/python_arg_parser.h\",\"bytes\":42442,\"sha256\":\"96f337ea15dca376b29dece4a8db13df4c1374a93e6d376fab7159b58fdd78d5\",\"target_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"reference_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.h\"},{\"path\":\"torch/csrc/utils/python_arg_parser.cpp\",\"bytes\":66664,\"sha256\":\"7eeb966319659dd1dad3497b3040c6ddf3746892fa1b613f297ccd1265ef3ae2\",\"target_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"reference_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.cpp\"},{\"path\":\"torch/csrc/utils/tensor_dtypes.cpp\",\"bytes\":1209,\"sha256\":\"6f1ff2ad6391f9da44d9eae92d43a00574be949c57d43ac16bc3f0bfcf620536\",\"target_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"reference_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/tensor_dtypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/tensor_dtypes.cpp\"},{\"path\":\"torch/csrc/Dtype.cpp\",\"bytes\":5991,\"sha256\":\"92094198c51e610da491ff2d1f713b189a8acc9e23d6ab5202f2d6dc2ec90a1e\",\"target_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"reference_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.cpp\"},{\"path\":\"tools/autograd/gen_python_functions.py\",\"bytes\":46586,\"sha256\":\"fe0358cef3af2d10429844ee271e98fb57efbd90db0f0f19ed041d41b4381426\",\"target_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"reference_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/gen_python_functions.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/gen_python_functions.py\"},{\"path\":\"aten/src/ATen/native/native_functions.yaml\",\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\",\"target_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"reference_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/native_functions.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/native_functions.yaml\"},{\"path\":\"tools/autograd/derivatives.yaml\",\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\",\"target_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"reference_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/derivatives.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml\"},{\"path\":\"torchgen/api/python.py\",\"bytes\":58080,\"sha256\":\"b7b71df76c798d1fa50eac90e1c6115a2905ea207fc12e2eff0d5c35f75b4e2b\",\"target_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"reference_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torchgen/api/python.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torchgen/api/python.py\"},{\"path\":\"torch/csrc/utils/python_numbers.h\",\"bytes\":5946,\"sha256\":\"6e49dc680acfcc21596e15806ece9e22a65201b5cbe584c3bc0f678673603893\",\"target_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"reference_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_numbers.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_numbers.h\"},{\"path\":\"torch/csrc/Dtype.h\",\"bytes\":874,\"sha256\":\"c454705d9500c11ab4c6553179a335690960bf540d8e425e5963a43e454437a2\",\"target_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"reference_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.h\"},{\"path\":\"tools/autograd/templates/python_torch_functions.cpp\",\"bytes\":2559,\"sha256\":\"0364be31240219bf4626b548ee68be8c5afa436848979434c4e69fffa346d8b3\",\"target_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"reference_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/templates/python_torch_functions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/templates/python_torch_functions.cpp\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.h\",\"bytes\":45756,\"sha256\":\"eb6e54f30c27e80b4e62f2107248ba96773e40f3c15e720b989e1a2c7c9beeb6\",\"target_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"reference_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.h\"},{\"path\":\"aten/src/ATen/core/ivalue_inl.h\",\"bytes\":89944,\"sha256\":\"7f9d59dbdb7d0bc18ab332fcc519bffbbc7e404546265eb9382466fbe54bd401\",\"target_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"reference_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue_inl.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue_inl.h\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.cpp\",\"bytes\":39242,\"sha256\":\"d44f616f79cc20512c1694a3e40ca907d7299400ab920100e15ec674702c9e15\",\"target_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"reference_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.cpp\"},{\"path\":\"torch/csrc/utils/invalid_arguments.cpp\",\"bytes\":13289,\"sha256\":\"31d6fe246f7ab5ec07e8b65cabee7d48e7d4993194387dcbc2349c9457bc85b5\",\"target_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"reference_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/invalid_arguments.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/invalid_arguments.cpp\"},{\"path\":\"torch/csrc/utils/python_strings.h\",\"bytes\":4745,\"sha256\":\"5d648ebb6b3fda929dbc8caf23c4c5d254173aff4d9e1f50f6b5688806cd2b21\",\"target_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"reference_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_strings.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_strings.h\"},{\"path\":\"torch/csrc/autograd/utils/wrap_outputs.h\",\"bytes\":3778,\"sha256\":\"848b45df7bbdb3596aeef0fb7f87d72e707eccd6548354affe5d497da84a3b20\",\"target_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"reference_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/autograd/utils/wrap_outputs.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/utils/wrap_outputs.h\"},{\"path\":\"torch/csrc/Exceptions.h\",\"bytes\":18307,\"sha256\":\"aeee58797541a9004f8fb544abd5d3f0a288eccf15fcf365d47db83e37b517ca\",\"target_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"reference_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.h\"},{\"path\":\"torch/csrc/Exceptions.cpp\",\"bytes\":11530,\"sha256\":\"a5f0d593deba2d18ebef83dad65068550c43699b5abfa38a2c741f7e4f86d0f8\",\"target_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"reference_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.cpp\"},{\"path\":\"torch/csrc/DynamicTypes.cpp\",\"bytes\":3914,\"sha256\":\"eef056d52af89ef02e207aa7c49a9fc3e0a1e6b85bd4feb2e0cd196131af2247\",\"target_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"reference_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/DynamicTypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/DynamicTypes.cpp\"},{\"path\":\"aten/src/ATen/core/ivalue.h\",\"bytes\":52739,\"sha256\":\"b21dc27d78e481028006cd6bf31d00cd92b23436d3004a05ff3544690146d224\",\"target_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"reference_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue.h\"}],\"whole_named_sources_byte_identical\":true,\"files_count\":25,\"legal_native_enum\":{\"minimum\":0,\"maximum\":47,\"count\":48,\"Undefined\":47,\"NumOptions\":48,\"num_options_is_sentinel\":true},\"whole_commits_equivalent\":false,\"whole_binary_equivalent\":false,\"complete_contract\":false}")
LIMITS=json.loads("{\"blocks\":2560,\"blocks_per_function\":256,\"functions\":256,\"image_bytes\":16777216,\"instructions\":8192,\"link_bytes\":33554432,\"object_bytes\":1048576,\"objects\":64,\"parameters\":16,\"results\":3,\"source_bytes\":1048576,\"stack_bytes\":8388608,\"stack_path_bytes\":8384512,\"stack_reserve_bytes\":4096}")
SUPPORT=json.loads("{\"rng03\":\"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865\",\"owners\":\"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806\"}")
NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
HEADER = re.compile(rb"fn (" + NAME + rb")\(([^\n]*)\) -> \(([^\n]*)\) "
                    rb"effects\(([^\n]*)\) (external\(\)|entry\(" + NAME + rb"\))\n")
CALL = re.compile(rb'\{"function"\s*:\s*"(' + NAME + rb')"\}')


def signature(match):
    parameters = match[2].split(b",") if match[2] else []
    require(all(re.fullmatch(NAME + rb":" + NAME, p) for p in parameters),
            "invalid function parameters")
    results = tuple(match[3].split(b",")) if match[3] else ()
    effects = tuple(match[4].split(b",")) if match[4] else ()
    require(len(parameters) <= LIMITS["parameters"] and len(results) <= LIMITS["results"],
            "function exceeds the pinned parameter/result limits")
    require(len(set(effects)) == len(effects), "duplicate effect")
    return (tuple(p.split(b":")[1] for p in parameters), results, tuple(sorted(effects)))


def parse_source(raw, unit=False):
    """Check the emitted source envelope; native tools still check HIA semantics."""
    first = re.match(rb"hia-asm.v1 hepta.hia.program.v8 " + NAME + rb"\n", raw)
    require(first is not None, "invalid HIA source header")
    cursor = first.end()
    exports = []
    if raw[cursor:].startswith(b"exports("):
        end = raw.find(b")\n", cursor)
        require(end >= 0, "unterminated exports")
        exports = raw[cursor + 8:end].decode("ascii").split(",")
        require(len(set(exports)) == len(exports) and all(re.fullmatch(NAME, n.encode()) for n in exports),
                "invalid or duplicate export")
        cursor = end + 2
    require(bool(exports) == unit, "unit exports required; aggregate runtime must have none")
    definitions, imports, signatures, calls = {}, {}, {}, {}
    while cursor < len(raw):
        match = HEADER.match(raw, cursor)
        require(match is not None, "unparsed HIA top-level bytes at " + str(cursor))
        name = match[1].decode("ascii")
        require(name not in signatures, "duplicate function: " + name)
        signatures[name] = signature(match)
        if match[5] == b"external()":
            imports[name] = signatures[name]
            cursor = match.end()
            continue
        end = raw.find(b"\nend\n", match.end())
        require(end >= 0, "unterminated function: " + name)
        body = raw[cursor:end + 5]
        block_headers = re.findall(rb"^block " + NAME + rb"\(([^\n]*)\)$", body, re.M)
        require(0 < len(block_headers) <= LIMITS["blocks_per_function"],
                "invalid block count: " + name)
        require(all(len(b.split(b",")) <= LIMITS["parameters"] for b in block_headers if b),
                "block exceeds parameter limit: " + name)
        targets = CALL.findall(body)
        require(len(targets) == body.count(b" = call("), "unparsed call: " + name)
        calls[name] = {target.decode("ascii") for target in targets}
        definitions[name] = body
        cursor = end + 5
    require(definitions, "empty HIA source")
    require(set(exports) <= definitions.keys(), "export is not locally defined")
    if not unit:
        require(not imports, "aggregate runtime contains an import declaration")
    result = {"definitions": definitions, "imports": imports, "signatures": signatures,
              "exports": exports, "calls": calls, "functions": len(definitions),
              "blocks": len(re.findall(rb"^block ", raw, re.M)), "instructions": raw.count(b" = ")}
    if unit:
        for key, actual in (("source_bytes", len(raw)), ("functions", len(signatures)),
                            ("blocks", result["blocks"]), ("instructions", result["instructions"])):
            require(actual <= LIMITS[key], "unit exceeds pinned " + key)
        for name, targets in calls.items():
            require(targets <= signatures.keys(), "undeclared callee in " + name)
    return result


def check_sources(manifest, source_root, bind):
    require(manifest.get("schema") == "heptatorch.complete-runtime-source.v1", "unsupported manifest schema")
    require(set(manifest) <= {"schema", "name", "runtime", "units", "expected_native_sha256"},
            "unknown manifest field")
    require(isinstance(manifest.get("name"), str) and manifest["name"], "missing profile name")
    source = manifest["runtime"]
    require(set(source) == {"path", "sha256", "functions", "blocks", "instructions"}, "invalid runtime record")
    raw = bind(relative(source_root, source["path"]), source["sha256"])
    runtime = parse_source(raw)
    for key in ("functions", "blocks", "instructions"):
        require(type(source[key]) is int and source[key] == runtime[key], "runtime count mismatch: " + key)
    entries = manifest["units"]
    require(isinstance(entries, list) and 3 <= len(entries) <= LIMITS["objects"], "invalid unit count")
    require(entries[0]["name"] == "rng03" and entries[-1]["name"] == "owners", "support unit order mismatch")
    units, names, paths, core, providers = [], set(), {source["path"]}, {}, {}
    for entry in entries:
        require(set(entry) <= {"name", "path", "sha256", "expected_object_sha256"}
                and {"name", "path", "sha256"} <= set(entry), "invalid unit record")
        name = entry["name"]
        require(isinstance(name, str) and re.fullmatch(NAME, name.encode()) and name not in names,
                "invalid or duplicate unit name")
        require(name not in {"runtime", "heptatorch", "build", "link", "manifest"}, "reserved unit name")
        require(entry["path"] not in paths, "duplicate source path")
        names.add(name); paths.add(entry["path"])
        unit_raw = bind(relative(source_root, entry["path"]), entry["sha256"])
        unit = parse_source(unit_raw, unit=True)
        if name in SUPPORT:
            require(sha(unit_raw) == SUPPORT[name], "changed pinned support unit: " + name)
        else:
            require(set(unit["exports"]) == unit["definitions"].keys(), "core unit must export all its functions")
            for function, body in unit["definitions"].items():
                require(function not in core, "core function defined in two units: " + function)
                require(runtime["definitions"].get(function) == body, "core function differs from runtime: " + function)
                core[function] = name
        for exported in unit["exports"]:
            require(exported not in providers, "duplicate global export: " + exported)
            providers[exported] = (name, unit["signatures"][exported])
        if "expected_object_sha256" in entry:
            digest(entry["expected_object_sha256"])
        units.append((entry, unit_raw, unit))
    require(core.keys() == runtime["definitions"].keys(), "units do not cover the complete runtime")
    dependencies = {}
    for entry, _, unit in units:
        deps = set()
        for imported, sig in unit["imports"].items():
            require(imported in providers, "unresolved external function: " + imported)
            provider, actual = providers[imported]
            require(actual == sig and provider != entry["name"], "external signature/effect mismatch: " + imported)
            deps.add(provider)
        dependencies[entry["name"]] = deps
    resolved = set()
    while len(resolved) < len(units):
        ready = {name for name, deps in dependencies.items() if name not in resolved and deps <= resolved}
        require(ready, "cyclic module imports")
        resolved |= ready
    if "expected_native_sha256" in manifest:
        digest(manifest["expected_native_sha256"])
    summary = {"source_sha256": sha(raw), "functions": runtime["functions"],
               "blocks": runtime["blocks"], "instructions": runtime["instructions"],
               "units_planned": len(units), "complete_core_bodies_matched": len(core),
               "global_exports": len(providers),
               "module_dependencies": {n: sorted(v) for n, v in dependencies.items()}}
    return raw, units, summary


"""Independent host qualification: source call graph and decoded machine frames."""
import hashlib
import re
import struct
from collections import deque


def inspect(source, raw):
    table=struct.unpack_from('<Q',raw,40)[0]
    count=struct.unpack_from('<H',raw,60)[0]
    assert count==9
    sections=[]
    for i in range(count):
        sections.append(struct.unpack_from('<IIQQQQIIQQ',raw,table+i*64))
    text_at,text_len=sections[1][4:6]
    sym_at,sym_len=sections[2][4:6]
    string_at,string_len=sections[3][4:6]
    meta_at,meta_len=sections[7][4:6]
    stack_at,stack_len=sections[8][4:6]
    assert raw[stack_at:stack_at+8]==b'HIASTK03'
    header=struct.unpack_from('<8Q',raw,stack_at)
    n,width=header[2],header[5]
    functions=[];body={};current=None
    for line in source.decode().splitlines():
        if line.startswith('fn '):
            name=line[3:line.index('(')];functions.append(name)
            current=None if line.endswith('external()') else name
            if current is not None:body[current]=[]
        elif current is not None:
            body[current].append(line)
            if line=='end':current=None
    assert n==len(functions)
    local_ids={name:i for i,name in enumerate(functions)}
    records=[];globals={};imports={}
    for i,name in enumerate(functions):
        at=stack_at+64+i*64
        ordinal,offset,size,declared_frame,symbol,imported,slots,reserved=struct.unpack_from('<8Q',raw,at)
        assert ordinal==i and not reserved
        called=set()
        for target in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', '\n'.join(body.get(name,[]))):
            if target!=name:called.add(local_ids[target])
        matrix=stack_at+64+n*64+i*width
        actual={j for j in range(n) if raw[matrix+j//8] & 1<<(j%8)}
        assert actual==called,(name,actual,called)
        frame=0
        if not imported:
            code=raw[text_at+offset:text_at+offset+size]
            assert code[:4]==bytes.fromhex('55 48 89 e5')
            cursor=4
            while code[cursor:cursor+3]==bytes.fromhex('48 81 ec'):
                amount=struct.unpack_from('<I',code,cursor+3)[0]
                assert 1<=amount<=4096 and code[cursor+7:cursor+11]==bytes.fromhex('48 8b 04 24')
                frame+=amount;cursor+=11
            assert frame==declared_frame==(slots+2)*16+576
        else:
            assert name not in body and declared_frame==offset==size==slots==0
        symbol_name=None
        if symbol:
            name_at=string_at+struct.unpack_from('<I',raw,sym_at+symbol*24)[0]
            symbol_name=raw[name_at:raw.index(0,name_at)].decode()
            assert symbol_name==name
            (imports if imported else globals)[symbol_name]=i
        records.append({'name':name,'ordinal':i,'offset':offset,'size':size,'decoded_frame':frame,
                        'imported':bool(imported),'calls_from_source':sorted(called),'symbol':symbol,
                        'stack_record_offset':at})
    return {'source_sha256':hashlib.sha256(source).hexdigest(),'object_sha256':hashlib.sha256(raw).hexdigest(),
            'text_sha256':hashlib.sha256(raw[text_at:text_at+text_len]).hexdigest(),'text_at':text_at,
            'metadata_at':meta_at,'metadata_bytes':meta_len,'stack_at':stack_at,'stack_bytes':stack_len,
            'function_count':n,'row_bytes':width,'records':records,'exports':globals,'imports':imports}


def longest(units):
    exports={}
    for obj,unit in enumerate(units):
        for name,ordinal in unit['exports'].items():
            assert name not in exports
            exports[name]=(obj,ordinal)
    edges={};weights={};parents={}
    for obj,unit in enumerate(units):
        for ordinal,record in enumerate(unit['records']):
            key=(obj,ordinal)
            edges[key]=({exports[record['name']]} if record['imported'] else
                        {(obj,target) for target in record['calls_from_source']})
            weights[key]=0 if record['imported'] else record['decoded_frame']+16
            for target in edges[key]:parents.setdefault(target,set()).add(key)
    pending={key:len(targets) for key,targets in edges.items()}
    ready=deque(key for key,count in pending.items() if not count)
    results={}
    while ready:
        key=ready.popleft()
        results[key]=weights[key]+max((results[target] for target in edges[key]),default=0)
        for parent in parents.get(key,()):
            pending[parent]-=1
            if pending[parent]==0:ready.append(parent)
    assert len(results)==len(edges),'source call graph cycle'
    maximum=max(results.values())
    return {'maximum_path_bytes':maximum,'reserved_helper_and_startup_bytes':4096,
            'required_stack_bytes':maximum+4096,
            'sum_all_frames_bytes':sum(r['decoded_frame']+16 for u in units for r in u['records'] if not r['imported']),
            'per_function_path_bytes':{f'{obj}:{i}':value for (obj,i),value in sorted(results.items())}}


"""Source-owned comparison of complete ScalarType results and original wire bytes.

This module never computes promotion/cast mathematics. Expected outcomes are
read from the independently captured fixed Torch process, including full errors.
"""
import re,struct
OPS=("can_cast","promote_types")
OPCODES=(61100,61101)
ERROR_PATTERNS={
 257:r"Promotion from [A-Za-z0-9_]+ and [A-Za-z0-9_]+ is unsupported\.",
 258:r"promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: [A-Za-z0-9_]+ [A-Za-z0-9_]+",
 259:r"Promotion for Float8 Types is not supported, attempted to promote [A-Za-z0-9_]+ and [A-Za-z0-9_]+",
 260:r"Promotion for uint16, uint32, uint64 types is not supported, attempted to promote [A-Za-z0-9_]+ and [A-Za-z0-9_]+",
 261:r'ix_a != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType\.cpp":103, please report a bug to PyTorch\. ',
 262:r'ix_b != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType\.cpp":105, please report a bug to PyTorch\. ',
}
def need(value,message):
 if not value:raise ValueError(message)
def diagnostic(exception):
 need(set(exception)=={"module","type","message"} and exception["module"]=="builtins" and exception["type"]=="RuntimeError","full fixed Torch exception class")
 matches=[code for code,pattern in ERROR_PATTERNS.items() if re.fullmatch(pattern,exception["message"])]
 need(len(matches)==1,"one complete source-declared diagnostic class")
 return matches[0]
def expected_matrix(reference):
 need(reference["operations"]==list(OPS) and reference["enum_values"]==list(range(48)) and reference["Undefined"]==47 and reference["NumOptions"]==48,"all and only native enum domain")
 need(reference["row_format"]==["operation_index","left","right","outcome_0_return_1_exception","returned_value_or_exception_index"],"exact actual matrix encoding")
 rows=reference["rows"];errors=reference["exceptions"];need(len(rows)==4608 and len(errors)==1697,"whole observed matrix and full error dictionary")
 diagnostics=[diagnostic(x) for x in errors];need(len({(x["module"],x["type"],x["message"]) for x in errors})==len(errors),"no collapsed or duplicate exception texts")
 output={};used=set()
 for index,row in enumerate(rows):
  need(type(row)is list and len(row)==5,"complete actual outcome row")
  oi,a,b,raised,value=row
  need([oi,a,b]==[index//2304,(index%2304)//48,index%48] and type(raised)is int and raised in (0,1),"all 4608 ordered identities exactly once")
  if raised:
   need(oi==1 and type(value)is int and 0<=value<len(errors),"actual promotion exception index");used.add(value);error=7;native_value=diagnostics[value]
  else:
   need(type(value)is bool if oi==0 else type(value)is int and 0<=value<47,"actual return type and domain");error=0;native_value=int(value)
  output[OPCODES[oi],a,b]=dict(opcode=OPCODES[oi],error=error,value=native_value,payload_hex="")
 need(used==set(range(len(errors))),"every full captured error is actually referenced")
 return output
def split_owner_stream(raw,magic):
 at=0;rows=[]
 while at<len(raw):
  need(at+16<=len(raw),"whole Owner envelope header");actual,size=struct.unpack_from("<8sQ",raw,at);at+=16
  need(actual==magic and 32<=size<=1<<20 and at+size<=len(raw),"whole Owner envelope size and magic")
  rows.append(raw[at:at+size]);at+=size
 need(at==len(raw),"whole Owner stream EOF");return rows
def response(raw):
 need(len(raw)>=32,"whole response header")
 magic,version,count,status=struct.unpack_from("<8s3Q",raw)
 need(magic==b"HTORSP03" and version==3,"whole response magic and version")
 if len(raw)==32:
  need(count==0,"empty or legacy refused frame has no records");return status,count,[]
 need(status in (0,7),"diagnostic record permitted only for new pure type refusal")
 at=32;rows=[]
 for i in range(count+bool(status)):
  need(at+32<=len(raw),"whole response record");opcode,error,value,length=struct.unpack_from("<4Q",raw,at);at+=32
  need(at+length<=len(raw),"whole response payload");payload=raw[at:at+length];at+=length
  need(error==(7 if status and i==count else 0),"exact successful prefix and final failure record")
  if opcode in OPCODES:need(length==0,"pure types have no tensor payload")
  if error:need(opcode in OPCODES and (value==0 or 257<=value<=263),"declared pure type failure diagnostic")
  rows.append(dict(opcode=opcode,error=error,value=value,payload_hex=payload.hex()))
 need(at==len(raw),"whole response EOF")
 return status,count,rows
def packet(words):
 need(all(type(x)is list and len(x)==8 and all(type(w)is int and 0<=w<1<<64 for w in x) for x in words),"literal u64 command words")
 return b"HTORCH03"+struct.pack("<3Q",len(words),32+64*len(words),0)+b"".join(struct.pack("<8Q",*x) for x in words)
def single_expected(expected,opcode,a,b):
 record=expected[opcode,a,b];status=record["error"]
 return status,0 if status else 1,[record]
def check_observation(observation,frame,expected,words):
 opcode,version,a,b,*pad=words
 need(version==1 and pad==[0]*4 and opcode in OPCODES and 0<=a<48 and 0<=b<48,"literal legal type signature")
 want=single_expected(expected,opcode,a,b)
 actual=(observation["status"],observation["header_record_count"],observation["records"])
 need(actual==(frame["status"],frame["header_record_count"],frame["records"]),"complete observation/raw response agreement")
 return actual==want,want

def admit_archived_build(bundle):
 Path=bundle.Path;read=bundle.read
 SOURCE=dict(bytes=10890086,sha256='bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548')
 NATIVE=dict(bytes=12312576,sha256='d28d7c4608dd4bb3f14f668f87d9ce720fd7b81202517818c4bf80ebf8e899aa')
 PAIR=dict(bytes=87896,sha256='b11ce9659ee1ae370150ae4c4512890085c7c5e26ebe3acd42abaeec497b759a')
 # Both whole build-report pins are read from the SHA-bound complete PAIR below.
 LOCK=dict(bytes=5819,sha256='fd5573ad38ecd7f858d8f986a3f78b6ca267aa640905830cffe0431818749a9f')
 BUILDER=dict(bytes=6401,sha256='470fe31163eb26abe52727d887cd3210e8efbaa39f037aac352215d8e4c487da')
 SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 REPO=Path('/data/heptatorch-root-scalartype-reply3324-r131-v1')
 paired=Path(Q_LOCK['native_config']['paired']);ledger={}
 def bind(p,w=None):
  p=Path(p);b=read(p);v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire expected input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same bound input unchanged')
  ledger[str(p)]=v;return b
 bind(Path(Q_LOCK['native_config']['admission']),Q_LOCK['native_config']['admission_pin'])
 p=json.loads(bind(paired/'report.json',PAIR))
 BUILDS={label:p['builds'][label]['build'] for label in ('native-first','native-second')}
 need(p['schema']=='heptatorch.scalartype-reply3324.paired-cold.r131.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and p['functions']==3324 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['actual_native_application_executed'] is False and p['numerical_qualification_transferred'] is False and p['error'] is None,'exact new3324 cold pair')
 need(paired.resolve()==REPO,'exact3324 capture root')
 bind(paired/'controller.py',BUILDER)
 lock=json.loads(bind(paired/'inputs.json',LOCK));need(len(lock)==29,'complete29 actual producer builder parent toolchain inputs')
 need(sum(w==SUPERVISOR for w in lock.values())==1,'one whole original supervisor in exact input map')
 for name,w in lock.items():
  rel=Path(name);need(rel.is_absolute() and '..' not in rel.parts,'explicit complete bound source input');bind(rel,w)
 bind(paired/'request.json')
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/report.json',p['source_admission']))
 PARENT=dict(bytes=10883846,sha256='8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c')
 OWNERS=dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806')
 ORIGINAL_OWNERS=dict(bytes=19708,sha256='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e')
 need(a['schema']=='heptatorch.scalartype-owner-reply3324.source.r131.v1' and a['status']=='PASS_COMPLETE_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3324 and a['parent']==PARENT and a['whole_parent_inverse'] is True,'whole complete3324 source gate')
 index=json.loads(bind(paired/'source/source-index.json',a['source_index']))
 need(index==a['source_inputs'] and len(index['files'])==16 and {x.name for x in (paired/'source').iterdir()}==set(index['files'])|{'source-index.json'},'whole seventeen-file producer source census')
 for name,w in index['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained source package input');bind(paired/'source'/rel,w)
 need(a['changed']==[] and a['added']==['scalartypereply3323_valid_size'] and a['all_original3323_function_bodies_unchanged'] is True and a['all3324_function_SSA_checked'] is True and a['complete_call_arities_and_DAG_checked'] is True,'one read-only helper appended and every previous body unchanged')
 request=json.loads(bind(paired/'request.json'));parent=bind(request['parent'],PARENT);current=bind(paired/'composed/aggregate.hepta',SOURCE)
 def functions(raw):
  found=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));out={m[1].decode():m[0] for m in found};need(len(out)==len(found),'unique complete function names');return out
 before=functions(parent);after=functions(current);kernel=bind(paired/'source/kernels.hepta')
 need(len(before)==3323 and len(after)==3324 and set(after)==set(before)|set(a['added']) and all(after[n]==body for n,body in before.items()) and current==parent+kernel and kernel==after[a['added'][0]],'entire ordered3323 parent and all function bytes recovered')
 original=bind(paired/'source/owners-original.hepta',ORIGINAL_OWNERS);owners=bind(paired/'source/owners.hepta',OWNERS)
 need(a['owners_original']==ORIGINAL_OWNERS and a['owners']==OWNERS and p['owners']==OWNERS and a['owners_changed_functions']==['step_impl'] and a['owners_whole_inverse'] is True and a['owner_exports_and_old_imports_unchanged'] is True and a['new_error_branch_drops_trial_and_returns_original'] is True and a['original_refusal_retry_failed_commit_semantic_blocks_preserved'] is True,'declared narrow new Owner branch and unchanged previous branches')
 def inverse(original,derived,proof):
  need(pin(original)==proof['original'] and pin(derived)==proof['generated'] and proof['whole_original_inverse'] is True,'complete exact source derivation identities')
  rev=derived
  for e in reversed(proof['edits']):
   at=e['offset'];old=e['before'].encode();new=e['after'].encode();need(rev[at:at+len(new)]==new,'whole source exact inverse offset')
   rev=rev[:at]+old+rev[at+len(new):]
  need(rev==original,'every full original source byte recovered')
 op=json.loads(bind(paired/'source/owners-inverse.json'));inverse(original,owners,op)
 need(len(op['edits'])==2 and op['changed_functions']==['step_impl'] and op['new_external_function']=='scalartypereply3323_valid_size' and op['failed_retry_commit_semantic_blocks_unchanged'] is True and op['new_error_branch_drops_trial_and_retains_original'] is True,'only extra import and exact ordinary error branch derivation')
 G=SimpleNamespace(parse_source=parse_source)
 old_owner=G.parse_source(original,unit=True);new_owner=G.parse_source(owners,unit=True)
 need(len(old_owner['definitions'])==10 and set(old_owner['definitions'])==set(new_owner['definitions']) and old_owner['exports']==new_owner['exports'] and [n for n in old_owner['definitions'] if old_owner['definitions'][n]!=new_owner['definitions'][n]]==['step_impl'],'entire ten-function Owner inventory and old exports')
 need(set(new_owner['imports'])==set(old_owner['imports'])|set(a['added']) and all(new_owner['imports'][n]==v for n,v in old_owner['imports'].items()),'all original Owner imports unchanged')
 step=new_owner['definitions']['step_impl']
 need(b'block scalar_error_rollback(roriginal:buffer,rtrial:buffer,rreturned:u32,rrw:mutbuf)\n  _ = owner.drop(rtrial)\n  ret(roriginal,rreturned)\n' in step,'actual branch drops only trial and returns original mapping')
 for marker in (b'block refusal(',b'block failed(',b'block commit(',b'block semantic_commit('):
  need(marker in old_owner['definitions']['step_impl'] and marker in step,'original transaction blocks retained')
 todo=['scalartypereply3323_valid_size'];found=set()
 while todo:
  name=todo.pop()
  if name in found:continue
  need(name in after,'complete read-only diagnostic helper closure');found.add(name);body=after[name]
  need(not any(token in body for token in (b'buffer.store(',b'buffer.fill',b'buffer.copy',b'buffer.try_new(',b'buffer.new(',b'owner.',b'borrow.',b'loan.')),'no state or ownership write in helper closure')
  todo.extend(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
 need({name:pin(after[name]) for name in sorted(found)}==a['helper_read_only_complete_closure'],'all and only complete helper closure')
 # Independent unchanged type semantics are bound back to the prior complete source, not the failed native result.
 type_root=Path('/data/heptatorch-root-scalartype3308-r130-v2')
 type_raw=bind(type_root/'composed/aggregate.hepta',dict(bytes=10834921,sha256='3f252d5aa12663bce8b3bdb633729c503a80365473fb117cda432ecba1eb7022'));type_functions=functions(type_raw)
 type_gate=json.loads(bind(type_root/'composed/report.json',dict(bytes=5649,sha256='6fe8ddb7d964e2df44a56c75a0b1587500f2dabfb3b8570723dd9374ce3ddfef')))
 need(type_gate['functions']==3308 and len(type_gate['added'])==14 and all(after[n]==type_functions[n] for n in type_gate['added']) and after['command']==type_functions['command'],'all previous type bodies and dispatcher byte-identical')
 for root,want in type_gate['pure_semantic_closures'].items():
  pending=[root];closure=set()
  while pending:
   n=pending.pop()
   if n in closure:continue
   need(n.startswith('scalartype3294_') and n in after,'complete pure type call closure');closure.add(n);body=after[n]
   need(b'mutbuf' not in body and b'readbuf' not in body and not re.search(rb'\b(?:buffer\.|owner\.|syscall|memory\.)',body),'pure type semantics retain no state or host access')
   pending.extend(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
  need({n:pin(after[n]) for n in sorted(closure)}==want,'every original pure semantic body preserved')
 contracts=json.loads(bind(type_root/'source/original-dispatch.json',type_gate['inputs']['original-dispatch.json']))
 for name,body in contracts.items():
  if name!='command':need(after[name]==body.encode(),'entire original17 entry/family contracts')
 oldkernel=bind(type_root/'source/kernels.hepta',type_gate['inputs']['kernels.hepta']);old_op=b'int.shr(choice12,shift)';new_op=b'int.shr.checked(choice12,shift)'
 need(oldkernel.count(new_op)==1 and not oldkernel.count(old_op) and pin(oldkernel.replace(new_op,old_op,1))==dict(bytes=19184,sha256='3629b1cd73aa8f6b91c2f7f050ee3b9126bc79b9f8179489b66e19d06298562a'),'whole original failed-kernel one-operation inverse retained')
 need(type_gate['valid_native_enum_domain']==[0,47] and type_gate['opcodes']==dict(can_cast=61100,promote_types=61101) and type_gate['semantic_errors']==dict(float8=259,index_a=261,index_b=262,invalid_enum=263,quantized=258,unsigned=260,unsupported=257),'identical declared type protocol')
 deps=json.loads(bind(paired/'source/builder-dependencies.json'));proofs=json.loads(bind(paired/'source/builder-inverses.json'))
 need(len(deps)==8 and deps==a['original_builder']==request['builder_pins'] and len(proofs)==3 and proofs==a['builder_derivations'],'complete original eight-input builder and three literal derivations')
 derived=a['derived_builder'];need(len(derived)==8 and p['derived_builder']==derived,'entire exact derived builder')
 dlock=json.loads(bind(paired/'derived-inputs.json',dict(bytes=1909,sha256='98775e4ccbb4ead75017350602cff0d30dbf49341388b06f878c2f5140eb57e9')))
 need(dlock=={str(paired/'composed/builder'/rel):w for rel,w in derived.items()},'all and only derived-input lock entries')
 replacements={'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta':owners}
 for proof in proofs:
  orig=bind(paired/'source'/proof['original_name'],proof['original']);new=bind(paired/'source'/proof['derived_name'],proof['generated']);inverse(orig,new,proof)
  need(len(proof['edits'])==1 and bind(Path(request['builder'])/proof['path'])==orig,'exact entire original builder and one dependency identity change')
  replacements[proof['path']]=new
 need(len(replacements)==4,'only owner and three dependency identities changed')
 for rel,want in deps.items():
  orig=bind(Path(request['builder'])/rel,want);new=bind(paired/'composed/builder'/rel,derived[rel])
  need(new==replacements.get(rel,orig),'every original builder byte retained except declared source inverses')
 need({x.relative_to(paired/'composed/builder').as_posix() for x in (paired/'composed/builder').rglob('*') if x.is_file()}==set(derived),'exact full new builder census')
 need(a['original_compiler_linker_stack_limits_and_process_checks_preserved'] is True and a['original_source_inputs_unchanged'] is True,'unchanged strict original toolchain and process gates')
 part=json.loads(bind(paired/'partition/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3324 and part['units_planned']==63,'exact complete63 partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==63 and len(record['products'])==196,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3324 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==63 and len(b['processes'])==64 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual63-unit cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
  need(b['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e' and b['units'][-1]['name']=='owners' and b['units'][-1]['source_sha256']==OWNERS['sha256'],'exact new support profile actually compiled')
  bind(root/'owners.hepta',OWNERS)
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'all63 complete successful compile units')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0,'all64 actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  need(actual==record['products'],'all and only196 complete cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all196 products and modes identical')
 need([x['phase'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['phase'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL196_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=63,products=196,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=196,units_per_build=63,inputs=ledger,comparison=comparison,cold_builds_repeated=False)


def check_backend(snapshot,bundle):
    need(__debug__,"original native stack assertions must be enabled")
    admitted=admit_archived_build(bundle)
    root=bundle.Path(Q_LOCK["native_config"]["paired"])
    pair=strict_json(bundle.read(root/"report.json"))
    first=strict_json(bundle.read(root/"native-first/build.json"))
    original_manifest=strict_json(bundle.read(root/"native-first/manifest.json"))
    current_manifest=strict_json(snapshot.source_files[MANIFEST])
    expected_manifest=strict_json(json_bytes(original_manifest))
    expected_manifest["expected_native_sha256"]=LOCKS["native"]["sha256"]
    object_pins={r["name"]:r["object_sha256"] for r in first["units"]}
    need(len(object_pins)==63,"complete unique object identities")
    for row in expected_manifest["units"]:
        row["expected_object_sha256"]=object_pins[row["name"]]
    need(snapshot.source_files[MANIFEST]==json_bytes(expected_manifest)
         and current_manifest==expected_manifest,
         "entire explicit candidate source manifest and derived expected identities")
    need(snapshot.runtime_manifest_sha256==sha(snapshot.source_files[MANIFEST])
         and snapshot.native_sha256==LOCKS["native"]["sha256"],
         "current source manifest and native identity")
    wanted_paths={MANIFEST}|{
        "tools/current_runtime/source/"+r["path"]
        for r in [expected_manifest["runtime"]]+expected_manifest["units"]}
    need(set(snapshot.source_files)==wanted_paths,"all and only current manifest source closure")
    need(snapshot.files["native_image"]==bundle.read(root/"native-first/heptatorch")
         and pin(snapshot.files["native_image"])==LOCKS["native"],
         "actual current executable is the fully observed image")
    def source_bind(path,wanted):
        raw=snapshot.source_files[str(path)]
        need(sha(raw)==wanted,"whole current HIA source")
        return raw
    aggregate,units,source_summary=check_sources(
        current_manifest,PurePosixPath("tools/current_runtime/source"),source_bind)
    need(pin(aggregate)==LOCKS["source"],"whole actually observed HIA aggregate")
    need(len(units)==63 and source_summary["functions"]==3324,
         "entire exact candidate partition")
    views=[];objects=[]
    for entry,source,parsed in units:
        name=entry["name"]
        need(source==bundle.read(root/("native-first/"+name+".hepta")),
             "current source equals the actual compiler input")
        obj=bundle.read(root/("native-first/"+name+".o"))
        need(len(obj)<=LIMITS["object_bytes"] and len(obj)>=64
             and obj[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",obj,16)[0]==1
             and struct.unpack_from("<H",obj,18)[0]==62,
             "complete bounded x86-64 relocatable object")
        need(sha(obj)==entry["expected_object_sha256"],"actual whole object identity")
        views.append(inspect(source,obj));objects.append(obj)
    stack=longest(views);stack={k:v for k,v in stack.items() if k!="per_function_path_bytes"}
    need(stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
         and stack["reserved_helper_and_startup_bytes"]==LIMITS["stack_reserve_bytes"],
         "decoded entire native call-graph stack budget")
    link_request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"
    link_request+=b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
    need(len(link_request)<=LIMITS["link_bytes"],"actual complete linker input bound")
    image=snapshot.files["native_image"]
    need(len(image)<=LIMITS["image_bytes"] and image[:6]==b"\x7fELF\x02\x01"
         and struct.unpack_from("<H",image,16)[0]==2
         and struct.unpack_from("<H",image,18)[0]==62,"whole bounded native image")
    for label in ("native-first","native-second"):
        buildroot=root/label;b=strict_json(bundle.read(buildroot/"build.json"))
        need(b["limits"]==LIMITS,"all source, object, function, block, instruction and stack limits")
        for key,value in source_summary.items():
            need(b[key]==value,"complete source-derived build statistic: "+key)
        need(b["stack"]==stack,"entire stack report equals decoded actual machine frames")
        need(bundle.read(buildroot/"link.request.bin")==link_request,
             "complete ordered linker request is derived from every actual object")
        need(len(b["processes"])==len(units)+1
             and [r["name"] for r in b["processes"]]==[e["name"] for e,_,_ in units]+["link"],
             "all and only actual compile/link process receipts")
        for (entry,source,parsed),receipt,compiled,obj in zip(
                units,b["processes"][:-1],b["units"],objects):
            name=entry["name"]
            need(receipt["input_bytes"]==len(source) and receipt["input_sha256"]==sha(source)
                 and receipt["stdout_bytes"]==len(obj) and receipt["stdout_sha256"]==sha(obj)
                 and receipt["stderr_bytes"]==0
                 and receipt["stderr_sha256"]==sha(b"")
                 and bundle.read(buildroot/(name+".stderr"))==b"",
                 "full actual compiler input, output and empty stderr")
            need(compiled==dict(name=name,source_sha256=sha(source),object_sha256=sha(obj),
                    object_bytes=len(obj),functions=parsed["functions"],blocks=parsed["blocks"],
                    instructions=parsed["instructions"],compiler_exit=0,compiler_stderr_bytes=0),
                 "each original complete object/compiler record")
        receipt=b["processes"][-1]
        need(receipt["input_bytes"]==len(link_request) and receipt["input_sha256"]==sha(link_request)
             and receipt["stdout_bytes"]==len(image) and receipt["stdout_sha256"]==sha(image)
             and receipt["stderr_bytes"]==0 and receipt["stderr_sha256"]==sha(b"")
             and bundle.read(buildroot/"link.stderr")==b"",
             "entire actual linker input, image and empty stderr")
    admitted["independent_decoded_stack"]=stack
    admitted["current_source_manifest"]=pin(snapshot.source_files[MANIFEST])
    return admitted

CORE_RESPONSE=response

def check_behaviour(bundle,backend):
 Path=bundle.Path;read=bundle.read;bind=bundle.read;save=bundle.save
 out=Path("/verified-in-memory/puretype");ledger=bundle.reads
 q=Q_LOCK
 C=SimpleNamespace(OPS=OPS,OPCODES=OPCODES,ERROR_PATTERNS=ERROR_PATTERNS,
     expected_matrix=expected_matrix,split_owner_stream=split_owner_stream,
     response=CORE_RESPONSE,packet=packet,check_observation=check_observation,diagnostic=diagnostic)
 result=dict(schema="heptatorch.puretype4608.strict-actual-torch.r131.v1",status="FAIL",error=None,global_counts_changed=False,full_contract_qualified=False,canonical_runtime_promoted=False,new_native_execution=False,new_Torch_execution=False,Owner_full_byte_replay=False)
 try:
  native_root=Path(q["native_root"]);ref_root=Path(q["reference_root"])
  native=json.loads(bind(native_root/"actual/report.json",q["native_report"]))
  config=json.loads(bind(native_root/"config.json"));need(config==q["native_config"],"actual frozen native configuration")
  need(native["schema"]=="heptatorch.native-puretype48x48-and-live-families.r130.v2" and native["status"]=="PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS" and native["error"] is None,"complete original observer success")
  need(native["source"]==config["source"] and native["native"]==config["native"] and native["functions"]==3324 and native["native_executed"] is True and native["Torch_executed"] is False and native["strict_Torch_qualified"] is False,"native observation bound to exact3324 identity")
  actual_inputs=json.loads(bind(native_root/"actual/inputs.json",native["inputs"]))
  for path,w in actual_inputs.items():bind(path,w)
  bind(Path(config["admission"]),config["admission_pin"])
  admitted=backend;need(admitted["source"]==native["source"] and admitted["native"]==native["native"],"actual full native cold identity")
  for path,w in admitted["inputs"].items():bind(path,w)
  terminal=json.loads(bind(native_root/"process/terminal.json"))
  need(terminal["started"] is True and terminal["exit_code"]==0 and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","error","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole actual original supervisor terminal")
  for ch in ("stdout","stderr"):bind(native_root/"process"/("runner."+ch),dict(bytes=terminal[ch+"_bytes"],sha256=terminal[ch+"_sha256"]))
  matrix=json.loads(bind(q["reference_matrix"],q["reference_matrix_pin"]));expected=C.expected_matrix(matrix)
  analysis=json.loads(bind(q["reference_analysis"],q["reference_analysis_pin"]))
  need(analysis["status"]=="PASS_ACTUAL_COMPLETE_NATIVE_ENUM_AND_PUBLIC_CROSSCHECK" and analysis["derived_cells_complete_inverse"] is True and analysis["cases"]==16554 and analysis["all_inputs_unchanged"] is True,"complete original reference analysis")
  for path,w in analysis["inputs"].items():bind(path,w)
  reference=json.loads(bind(Path(matrix["actual_reference"]["path"]),matrix["actual_reference"]))
  outer=json.loads(bind(ref_root/"actual-v2/report.json",q["reference_outer"]))
  provenance=json.loads(bind(ref_root/"actual-v2/actual-provenance/report.json",outer["actual_eleven_report"]))
  full=json.loads(bind(ref_root/"actual-v2/actual-provenance/types-report.json",outer["actual_type_report"]))
  need(outer["status"]=="PASS_COMPLETE_SCALARTYPE_FIXED_TORCH_AND_FULL_CUSTODY" and outer["cases"]==16554 and outer["entire_before_after_custody_equal"],"whole actual reference supervisor")
  need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES","all original eleven")
  need(all(provenance["actual_process"][k]==full["actual_process"][k]==reference["actual_process"][k]==matrix["actual_process"][k] for k in ("pid","argv","cwd","flags")),"same actual original provenance process")
  need(reference["rows"]==full["rows"] and len(reference["rows"])==16554 and reference["native_enum_values"]==list(range(48)) and full["rng_unchanged"] and full["audit"]==full["original_audit"]=={"process_attempts":0} and full["all_inputs_unchanged"],"complete actual reference and unchanged child state")
  before=bind(outer["before"]["path"],outer["before"]);after=bind(outer["after"]["path"],outer["after"]);need(before==after,"entire private17467 and official12567 file custody bytes")
  actual={}
  for row in reference["rows"]:
   need(row["actual_pid"]==matrix["actual_process"]["pid"],"every original observation has the same actual PID")
   if row["surface"]!="aten.native-enum":continue
   key=(row["operation"],row["identity"]["left"],row["identity"]["right"]);need(key not in actual,"unique actual native reference");actual[key]=row
  need(set(actual)=={(op,a,b) for op in C.OPS for a in range(48) for b in range(48)},"complete native reference identities")
  for oi,a,b,raised,value in matrix["rows"]:
   row=actual[C.OPS[oi],a,b]
   if raised:need(row["status"]=="RAISED" and row["exception"]==matrix["exceptions"][value],"full exception inverse without text normalization")
   else:
    r=row["result"];need(row["status"]=="RETURNED" and r["kind"]==("bool" if oi==0 else "int") and type(r["value"]) is type(value) and r["value"]==value,"full actual return inverse")
  bridge=json.loads(bind(ref_root/"source/official-source-bridge.json"));need(bridge==OFFICIAL_BRIDGE,"whole source-owned official semantic bridge")
  need(bridge["target_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457" and bridge["reference_wheel_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and bridge["files_count"]==25 and bridge["whole_named_sources_byte_identical"] is True,"exact target/reference named semantic bridge")
  observer=Path(q["native_source"]);idx=json.loads(bind(observer/"source-index.json",config["source_index"]))
  for name,w in idx["files"].items():bind(observer/name,w)
  plan=json.loads(bind(observer/"cases.json",native["case_source"]))
  need(plan["matrix"]==[[op,a,b] for op in C.OPCODES for a in range(48) for b in range(48)] and plan["host_expected_type_results_computed"] is False and plan["oracle_results_embedded"] is False,"literal independent input plan")
  sessions=[native["matrix"]]+native["families"];need(len(sessions)==3 and [x["name"] for x in native["families"]]==["dtype5-rank5-family217","dtype5-rank5-family220"],"whole original live-family scopes")
  frames_by_name={};raw_by_name={};complete_frame_count=0
  for scope in sessions:
   name=scope["name"];directory=native_root/"actual"/("matrix" if name=="all48x48x2" else name)
   frames=json.loads(bind(directory/"capture/frames.json"))
   transport_directory=directory/("raw" if name=="all48x48x2" else "transport")
   requests=C.split_owner_stream(bind(transport_directory/"requests.frames.bin"),b"HTOWNR01")
   responses=C.split_owner_stream(bind(transport_directory/"responses.frames.bin"),b"HTOWNS01")
   transport=json.loads(bind(transport_directory/"transport.json"))
   need(len(frames)==len(requests)==len(responses)==scope["frames"]==transport["frames"] and transport["exit_code"]==scope["native_exit_code"]==0 and transport["pid"]==scope["actual_native_pid"] and transport["executable_sha256"]==native["native"]["sha256"] and transport["responses_before_stdin_eof"] is True,"all complete actual wire frames and successful child EOF")
   for i,(frame,request,response) in enumerate(zip(frames,requests,responses),1):
    need(frame["frame"]==i and frame["request"]==pin(request) and frame["response"]==pin(response) and "observation_error" not in frame,"whole frame census and raw binding")
    status,count,records=C.response(response)
    need((status,count,records)==(frame["status"],frame["header_record_count"],frame["records"]),"independent complete response parsing")
    for endpoint in (frame["before"],frame["after"]):
     need(endpoint["live"]==1 and endpoint["length"]==endpoint["raw"]["bytes"] and ((endpoint["pointer"]==0)==(endpoint["length"]==0)) and endpoint["family"] in (None,0,217,220),"whole declared Owner endpoint")
   frames_by_name[name]=frames;raw_by_name[name]=requests;complete_frame_count+=len(frames)
  need(complete_frame_count==native["frames"]==4961 and native["complete_Owner_endpoints"]==9922,"whole native frame/Owner population")
  differences=[];joined=[];counts=collections.Counter();owners=0
  def frame_for(scope,observation):
   frames=frames_by_name[scope["name"]];n=observation["frame"];need(type(n)is int and 1<=n<=len(frames),"literal complete frame id")
   return frames[n-1],raw_by_name[scope["name"]][n-1]
  def unchanged(frame,mode,refused=False):
   nonlocal owners
   a,b=frame["before"],frame["after"]
   need(a["family"]==b["family"]==mode and a["raw"]==b["raw"] and a["length"]==b["length"] and a["live"]==b["live"]==1,"pure observation full Owner identity and family unchanged")
   if refused:need(a["pointer"]==b["pointer"],"refusal retains the original Owner mapping")
   owners+=2
  observations=native["matrix"]["observations"];need(len(observations)==4608,"complete actual native matrix")
  for i,(row,spec) in enumerate(zip(observations,plan["matrix"])):
   op,a,b=spec;need(row["operation"]==C.OPS[i//2304] and [row["left"],row["right"]]==[a,b] and row["words"]==[op,1,a,b,0,0,0,0] and row["family"]==0 and row["complete_Owner_bytes_unchanged"] is True,"exact literal native matrix observation")
   frame,raw=frame_for(native["matrix"],row);need(raw==C.packet([row["words"]]),"whole literal request matches the reference identity")
   same,want=C.check_observation(row,frame,expected,row["words"]);unchanged(frame,0,bool(row["status"]))
   if not same:differences.append(dict(scope="matrix",operation=row["operation"],left=a,right=b,expected=want,actual=[row["status"],row["header_record_count"],row["records"]]))
   got=row["records"][0];joined.append([i,op,a,b,row["frame"],want[0],want[1],want[2][0]["value"],row["status"],row["header_record_count"],got["value"],same])
   counts[row["operation"]+"/"+("RAISED:"+str(want[2][0]["value"]) if want[0] else "RETURNED")]+=1
  repeated=0;protocol=0;framing=0;foreign=0
  for scope in sessions:
   mode=0 if scope is native["matrix"] else int(scope["name"].rsplit("family",1)[1])
   for row in scope.get("pure_observations",[]):
    frame,raw=frame_for(scope,row);need(raw==C.packet([row["words"]]),"whole interleaved pure request")
    same,want=C.check_observation(row,frame,expected,row["words"]);unchanged(frame,row["family"],bool(row["status"]))
    if not same:differences.append(dict(scope=scope["name"],label=row["label"],expected=want,actual=row["records"]))
    repeated+=1
   for row,spec in zip(scope["protocol_boundaries"],plan["protocol_boundaries"]):
    boundary_words=[int(w) for w in spec["words"]];need([str(w) for w in boundary_words]==spec["words"],"whole canonical decimal u64 source plan")
    frame,raw=frame_for(scope,row);need(row["words"]==boundary_words and raw==C.packet([boundary_words]),"exact declared protocol boundary")
    want=spec["declared_protocol"];need(frame["status"]==row["status"]==want["status"] and row["records"]==frame["records"] and row["header_record_count"]==frame["header_record_count"],"entire protocol boundary result")
    if "records" in want:need(want["records"]==0 and not frame["records"],"complete frame refusal")
    else:need(frame["records"]==[dict(opcode=boundary_words[0],error=want["error"],value=want["value"],payload_hex="")] and want["payload_bytes"]==0,"exact protocol diagnostic")
    unchanged(frame,row["family"],bool(row["status"]));protocol+=1
   need(len(scope["protocol_boundaries"])==len(plan["protocol_boundaries"])==39,"whole protocol boundary population")
   for row,spec in zip(scope["frame_boundaries"],plan["frame_boundaries"]):
    frame,raw=frame_for(scope,row);want=bytearray(C.packet([[61100,1,6,6,0,0,0,0]]))
    if spec["mutation"]=="magic_first_byte":want[0]^=1
    elif spec["mutation"]=="declared_size_plus8":struct.pack_into("<Q",want,16,len(want)+8)
    elif spec["mutation"]=="frame_padding_one":struct.pack_into("<Q",want,24,1)
    elif spec["mutation"]=="count_two_for_one":struct.pack_into("<Q",want,8,2)
    else:raise ValueError("unknown original frame boundary")
    need(raw==bytes(want) and frame["status"]==row["status"]==spec["expected_status"] and frame["header_record_count"]==0 and not frame["records"],"whole exact framing boundary")
    unchanged(frame,row["family"],True);framing+=1
   need(len(scope["frame_boundaries"])==len(plan["frame_boundaries"])==4,"whole framing boundary population")
   for row in scope["mixed_frames"]:
    frame,raw=frame_for(scope,row);inputs=row.get("type_inputs",row.get("inputs"));records=row.get("type_records",row.get("records"))
    need(records==[x for x in frame["records"] if x["opcode"] in C.OPCODES],"every complete mixed type record from raw frame")
    magic,ncmd,size,pad=struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORCH03" and size==len(raw) and pad==0 and 32+64*ncmd<=len(raw),"entire original mixed request geometry")
    commands=[list(struct.unpack_from("<8Q",raw,32+64*i)) for i in range(ncmd)]
    executed=commands[:len(frame["records"])];actual_type_inputs=[]
    for command in executed:
     if command[0] in C.OPCODES:
      need(command[1]==1 and command[4:]==[0]*4 and 0<=command[2]<48 and 0<=command[3]<48,"whole literal mixed type arguments")
      actual_type_inputs.append([command[0],command[2],command[3]])
    need(actual_type_inputs==inputs and len(executed)==len(frame["records"]) and [x[0] for x in executed]==[r["opcode"] for r in frame["records"]],"all mixed type identities derived from whole raw request")
    need(len(frame["records"])==(frame["header_record_count"]+bool(frame["status"])) and (len(frame["records"])==ncmd if not frame["status"] else len(frame["records"])<=ncmd),"whole successful prefix and aborted tail")
    want=[expected[tuple(x)] for x in inputs]
    if records!=want:differences.append(dict(scope=scope["name"],label=row["label"],expected=want,actual=records))
    need(frame["status"]==row["status"],"whole mixed frame status")
    if "header_record_count" in row:need(frame["header_record_count"]==row["header_record_count"],"mixed successful prefix count")
    unchanged(frame,row["family"],bool(row["status"]));repeated+=len(inputs)
   for row in scope.get("foreign_preflight",[]):
    frame,raw=frame_for(scope,row);need(frame["status"]==row["status"]==7 and frame["header_record_count"]==0 and not frame["records"],"whole original foreign-family refusal wins")
    unchanged(frame,mode,True);foreign+=1
  need(repeated==native["repeated_semantics"]==108 and protocol==native["protocol_boundaries"]==117 and framing==native["frame_boundaries"]==12 and foreign==native["foreign_interleaved_refusals"]==4,"all actual controls and repeated semantics retained")
  comparison=dict(schema="heptatorch.puretype4608.complete-join-rows.r131.v1",row_format=["ordinal","opcode","left","right","frame","expected_status","expected_header_count","expected_value","actual_status","actual_header_count","actual_value","equal"],rows=joined,reference_matrix=q["reference_matrix_pin"],reference_exceptions_preserved=1697,differences=differences)
  save(out/"complete-join.json",comparison);save(out/"diagnostic-classes.json",dict(exception_dictionary=q["reference_matrix_pin"],full_exception_texts_preserved=True,classes=[C.diagnostic(e) for e in matrix["exceptions"]],patterns=C.ERROR_PATTERNS))
  result.update(status="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH" if not differences else "FAIL_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH",source=native["source"],native=native["native"],functions=3324,actual_native_processes=[x["actual_native_pid"] for x in sessions],actual_Torch_process=matrix["actual_process"],matrix_cases=4608,per_operation_cases=2304,reference_calls=16554,reference_full_exception_texts=1697,return_and_exception_counts=dict(counts),Undefined_pairs_per_operator=95,NumOptions_in_primary_matrix=False,controls=dict(repeated_semantics=repeated,protocol=protocol,framing=framing,foreign=foreign),complete_raw_frames=complete_frame_count,complete_reported_Owner_endpoints=9922,pure_Owner_identities_checked=owners,whole_raw_request_response_reparsed=True,differences=len(differences),complete_join=pin(read(out/"complete-join.json")),diagnostic_classes=pin(read(out/"diagnostic-classes.json")),native_cold_pair=admitted["report"],original_eleven=True,whole17467_12567_custody_equal=True)
 except BaseException:result["error"]=traceback.format_exc()
 try:
  for path,w in ledger.items():need(pin(read(path))==w,"every whole input unchanged at strict exit")
  result["all_inputs_unchanged"]=True
 except BaseException:result["status"]="FAIL";result["input_error"]=traceback.format_exc()
 save(out/"inputs.json",ledger);result["inputs"]=pin(read(out/"inputs.json"));result["complete_inputs"]=len(ledger);save(out/"report.json",result)
 need(result["status"]=="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH" and result.get("all_inputs_unchanged") is True,"complete original strict actual comparison: "+str(result.get("error"))+" / "+str(result.get("input_error")))
 return result
def check_complete_owner_replay(bundle,native):
 Path=bundle.Path;read=bundle.read
 def frames(raw,magic):
  out=[];at=0
  while at<len(raw):
   need(at+16<=len(raw),'whole outer envelope');tag,size=struct.unpack_from('<8sQ',raw,at);at+=16
   need(tag==magic and 32<=size<=1048576 and at+size<=len(raw),'exact transport envelope and complete bounded body')
   out.append(raw[at:at+size]);at+=size
  need(at==len(raw),'whole transport EOF');return out
 def parse_request(raw):
  need(len(raw)>=32,'whole request header')
  magic,count,size,reserved=struct.unpack_from('<8s3Q',raw)
  valid=(magic==b'HTORCH03' and size==len(raw) and reserved==0 and count<=(len(raw)-32)//64)
  commands=[list(struct.unpack_from('<8Q',raw,32+64*i)) for i in range(count)] if valid else []
  return dict(valid=valid,commands=commands,count=count,bytes=size,reserved=reserved,magic_hex=magic.hex())
 def parse_reply(raw):
  need(len(raw)>=32,'whole response header');magic,version,count,status=struct.unpack_from('<8s3Q',raw)
  need(magic==b'HTORSP03' and version==3,'complete original response magic and version')
  if status and len(raw)==32:
   need(count==0,'whole original refusal has zero count');return dict(status=status,header_record_count=count,records=[])
  need(status in (0,7),'only successful or diagnostic error response');at=32;records=[]
  for i in range(count+int(bool(status))):
   need(at+32<=len(raw),'complete record header');op,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
   need(at+size<=len(raw),'full record payload');payload=raw[at:at+size];at+=size
   need(error==(7 if status and i==count else 0),'exact successful prefix and final error')
   if op in (61100,61101):
    need(size==0,'pure type has no payload')
    if error:need(value==0 or 257<=value<=263,'declared diagnostic domain')
    else:need(value in (0,1) if op==61100 else value<=46,'declared type result encoding')
   if status and i==count:need(op in (61100,61101) and size==0,'complete final type diagnostic')
   records.append(dict(opcode=op,error=error,value=value,payload_hex=payload.hex()))
  need(at==len(raw),'whole response payload EOF');return dict(status=status,header_record_count=count,records=records)
 def scope_audit(root,name,row,expected_success,native):
  directory=root/name;trace=json.loads(read(directory/'capture/frames.json'));transport=directory/('raw' if name=='matrix' else 'transport')
  requests=frames(read(transport/'requests.frames.bin'),b'HTOWNR01');responses=frames(read(transport/'responses.frames.bin'),b'HTOWNS01')
  t=json.loads(read(transport/'transport.json'))
  need(t['pid']==row['actual_native_pid'] and t['exit_code']==row['native_exit_code']==0 and t['executable_sha256']==native['sha256'] and t['responses_before_stdin_eof'] is True,'complete actual original native transport identity and EOF')
  need(len(trace)==len(requests)==len(responses)==t['frames']==row['frames'] and row['complete_Owner_endpoints']==2*len(trace) and len(t['rows'])==len(trace),'all and only frames and Owner endpoints')
  owners={};decoded=[];legacy_type_diagnostic_losses=[];refusals=0;pure_frames=0;diagnostics={}
  def owner(q):
   need(q['live']==1 and q['length']==q['raw']['bytes'] and (q['pointer']==0)==(q['length']==0),'complete original Owner slot')
   rel=Path(q['archive']['path']);need(not rel.is_absolute() and '..' not in rel.parts and len(rel.parts)==2 and rel.parts[0]=='owners','contained complete Owner archive')
   if str(rel) not in owners:
    compressed=read(directory/'capture'/rel,q['archive']);raw=gzip.decompress(compressed);need(pin(raw)==q['raw'],'complete raw Owner gzip inverse');owners[str(rel)]=(raw,q['archive'])
   raw,archive=owners[str(rel)];need(pin(raw)==q['raw'] and archive==q['archive'],'same whole Owner archive')
   need(not raw or len(raw)>=4096,'whole Owner header before family read')
   family=struct.unpack_from('<Q',raw,4088)[0] if raw else None
   need(family in (None,0,217,220) and q['family']==family,'complete committed family word from actual Owner bytes')
   return (q['pointer'],q['length'],q['live'],q['raw']['sha256'],family)
  previous=None
  for index,(entry,request,response,receipt) in enumerate(zip(trace,requests,responses,t['rows']),1):
   need(entry['frame']==receipt['frame']==index and receipt['pid']==t['pid'] and receipt['stdin_open'] is True and receipt['response_bytes']==len(response),'whole original per-frame transport receipt')
   need(pin(request)==entry['request'] and pin(response)==entry['response'],'whole request and response coupled to actual frame')
   before=owner(entry['before']);after=owner(entry['after'])
   if previous is not None:need(previous==before,'entire adjacent Owner chain')
   previous=after;req=parse_request(request);reply=parse_reply(response)
   for key in ('status','header_record_count','records'):need(entry[key]==reply[key],'whole captured response independently parsed')
   need('observation_error' not in entry,'all stored parse observations complete')
   if reply['status']:need(before==after,'every refused frame retains the exact original Owner mapping and bytes');refusals+=1
   if not req['valid']:need(reply==dict(status=100,header_record_count=0,records=[]),'original malformed entry refuses completely')
   else:
    commands=req['commands'];records=reply['records']
    if records:need(len(records)<=len(commands) and [r['opcode'] for r in records]==[c[0] for c in commands[:len(records)]],'complete executed prefix corresponds to literal command words')
    if not reply['status']:need(len(records)==len(commands),'successful frame executes every command')
    if commands and all(c[0] in (61100,61101) for c in commands):
     pure_frames+=1;need(before[1:]==after[1:],'every pure frame retains every Owner byte, extent, live flag and family')
     if not records:
      legacy_type_diagnostic_losses.append(dict(frame=index,commands=commands,response=pin(response),status=reply['status']))
      need(not expected_success and reply['status']==7 and len(response)==32,'only preserved historical diagnostic loss')
    if records and reply['status']==7:
     error=records[-1];diagnostics[str(error['value'])]=diagnostics.get(str(error['value']),0)+1
     need(error['opcode'] in (61100,61101) and error['error']==7 and error['payload_hex']=='','final complete error diagnostic')
   decoded.append(dict(request=req,response=reply,before=before,after=after))
  need({str(Path('owners')/p.name) for p in (directory/'capture/owners').iterdir()}==set(owners),'all and only complete captured Owner archives')
  linked=0
  def link(observation,kind):
   nonlocal linked
   need(1<=observation['frame']<=len(decoded),'observation frame bound');v=decoded[observation['frame']-1];res=v['response'];commands=v['request']['commands'];records=res['records']
   need(observation['status']==res['status'] and observation['family']==v['after'][4],'reported status/family are actual')
   if 'header_record_count' in observation:need(observation['header_record_count']==res['header_record_count'],'whole header count coupled')
   if 'words' in observation:need(commands==[observation['words']],'all eight literal command words coupled')
   if 'records' in observation:need(observation['records']==records,'all original record fields and payload coupled')
   if 'type_records' in observation:need(observation['type_records']==[r for r in records if r['opcode'] in (61100,61101)],'all mixed type records coupled')
   if 'type_inputs' in observation:need(observation['type_inputs']==[[c[0],c[2],c[3]] for c in commands[:len(records)] if c[0] in (61100,61101)],'all mixed type operands coupled')
   if 'inputs' in observation:need(observation['inputs']==[[c[0],c[2],c[3]] for c in commands[:len(records)]],'all pure executed input words')
   if 'attempted_inputs' in observation:need(observation['attempted_inputs']==[[c[0],c[2],c[3]] for c in commands],'whole attempted sequence including aborted tail')
   if 'original_read_records' in observation:need(observation['original_read_records']==[r for r in records if r['opcode'] not in (61100,61101)],'complete original live Tensor records and payload retained')
   if 'mutation_record' in observation:need(records[0]==observation['mutation_record'] and v['before']==v['after'],'actual mutation acknowledgment and exact rollback')
   for key in ('unexecuted_commands','unexecuted_after_failure'):
    if key in observation:need(observation[key]==len(commands)-len(records),'whole aborted tail census')
   if observation.get('complete_Owner_rollback'):need(v['before']==v['after'],'recorded exact rollback')
   if observation.get('complete_Owner_bytes_unchanged'):need(v['before'][1:]==v['after'][1:],'recorded whole Owner equality')
   if 'Owner_mapping_unchanged' in observation:need(observation['Owner_mapping_unchanged']==(v['before'][0]==v['after'][0]),'recorded exact mapping comparison')
   linked+=1
  for field in ('observations','pure_observations','protocol_boundaries','frame_boundaries','mixed_frames','foreign_preflight'):
   for observation in row.get(field,[]):link(observation,field)
  legacy_owner_count=0
  if (directory/'owners').exists():
   for p in sorted((directory/'owners').iterdir()):
    raw=gzip.decompress(read(p));need(p.name==hashlib.sha256(raw).hexdigest()+'.bin.gz','complete original fixture Owner archive inverse');legacy_owner_count+=1
  return dict(name=name,frames=len(trace),Owner_endpoints=2*len(trace),actual_pid=t['pid'],native_exit_code=t['exit_code'],transport=pin(read(transport/'transport.json')),frames_index=pin(read(directory/'capture/frames.json')),Owner_archives=len(owners),original_fixture_Owner_archives=legacy_owner_count,pure_frames=pure_frames,refused_frames=refusals,diagnostic_codes=diagnostics,linked_observations=linked,historical_lost_diagnostics=legacy_type_diagnostic_losses)
 root=Path(Q_LOCK["native_root"])/"actual"
 groups=[scope_audit(root,"matrix",native["matrix"],True,LOCKS["native"])]
 groups += [scope_audit(root,r["name"],r,True,LOCKS["native"]) for r in native["families"]]
 need(sum(g["frames"] for g in groups)==4961
      and sum(g["Owner_endpoints"] for g in groups)==9922
      and not any(g["historical_lost_diagnostics"] for g in groups),
      "all original actual frames and entire Owner byte inverses")
 return groups

def check_reference_provenance(bundle):
    root=bundle.Path(Q_LOCK["reference_root"])
    outer=strict_json(bundle.read(root/"actual-v2/report.json",Q_LOCK["reference_outer"]))
    report=strict_json(bundle.read(root/"actual-v2/actual-provenance/report.json",
                                  outer["actual_eleven_report"]))
    evidence=report["oracle_provenance"]
    lock=strict_json(bundle.read(evidence["lock_path"],
        {"bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"}))
    expected=lock["oracle"];observed=evidence["observed"]
    need(lock["inventory_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and expected==evidence["expected"] and evidence["metadata_error"] is None,
         "actual original source-owned oracle lock")
    need(expected["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and expected["version"]=="2.15.0+cpu"
         and expected["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
         "exact actual fixed wheel, version and build commit")
    checks={
        "direct_url_archive_sha256_matches":
            observed["direct_url"]["archive_info"]["hashes"]["sha256"]==expected["wheel"]["sha256"],
        "direct_url_matches":observed["direct_url"]["url"]==expected["wheel"]["url"],
        "distribution_version_matches":observed["distribution_version"]==expected["version"],
        "git_matches_oracle_build_pin":observed["git_commit"]==expected["git_commit"],
        "pip_report_archive_sha256_matches":
            observed["install_report"]["download_info"]["archive_info"]["hashes"]["sha256"]==expected["wheel"]["sha256"],
        "pip_report_requested":observed["install_report"]["requested"] is True,
        "pip_report_url_matches":
            observed["install_report"]["download_info"]["url"]==expected["wheel"]["url"],
        "pip_report_version_matches":
            observed["install_report"]["metadata_name"]==expected["distribution"]
            and observed["install_report"]["metadata_version"]==expected["version"],
        "platform_matches":observed["platform"]==expected["platform"],
        "python_matches":all(observed["python"][k]==v for k,v in expected["python"].items()),
        "version_backend_matches":
            observed["version"]==expected["version"]
            and observed["backend_versions"]==expected["backend_versions"],
    }
    need(len(checks)==11 and all(checks.values()) and evidence["checks"]==checks,
         "all eleven original independent predicates recomputed from captured observations")
    need(report["actual_cpu_capability"]=="AVX2" and report["torch_threads"]==1
         and report["audit"]=={"process_attempts":0}
         and report["actual_process"]["pid"]==outer["process"]["pid"]==3875264
         and report["actual_process"]["argv"]==outer["process"]["argv"]==outer["request_intent"]["argv"]
         and report["actual_process"]["cwd"]==outer["request_intent"]["cwd"],
         "same actual original worker process and controlled reference state")
    for collection in (report["inputs"],outer["inputs"],outer["fixed_sources"]):
        for name,wanted in collection.items():bundle.read(name,wanted)
    before=bundle.read(outer["before"]["path"],outer["before"])
    after=bundle.read(outer["after"]["path"],outer["after"])
    need(before==after and outer["private_files"]==17467 and outer["official_members"]==12567,
         "all original private and official installation custody records unchanged")
    terminal=outer["process"]
    need(terminal["started"] is True and terminal["exit_code"]==0
         and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
         and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in
             ("timed_out","error","execution_error","forced_cleanup","cleanup_errors",
              "terminated_process_groups","running_descendants_after_cleanup")),
         "complete actual independent reference process termination")
    bridge=strict_json(bundle.read(root/"source/official-source-bridge.json"))
    need(bridge==OFFICIAL_BRIDGE and len(bridge["files"])==25
         and len({f["path"] for f in bridge["files"]})==25
         and all(f["target_git_blob"]==f["reference_git_blob"] and f["byte_identical"] is True
                 for f in bridge["files"]),
         "all declared official source identities match target and actual build")
    aliases={
        "torch/headeronly/core/ScalarType.h":"official-ScalarType-headeronly.h",
        "c10/core/ScalarType.h":"official-ScalarType.h",
        "c10/core/ScalarType.cpp":"official-ScalarType.cpp",
        "aten/src/ATen/native/TypeProperties.cpp":"official-TypeProperties.cpp"}
    for record in bridge["files"]:
        if record["path"] in aliases:
            raw=bundle.read(root/"source"/aliases[record["path"]],record)
            need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
                 ==record["target_git_blob"],"whole official semantic source and Git identity")
    return {"original_eleven":checks,"same_actual_pid":3875264,
            "private_files":17467,"official_members":12567,"official_source_bridge":25}

def check_snapshot(snapshot):
    need(snapshot.kind=="native" and snapshot.name in SCHEMAS,
         "only the two complete source-reviewed native declarations")
    need(set(snapshot.files)==REQUIRED_ROLES,"all and only five immutable evidence roles")
    need(type(snapshot.files["native_image"])is bytes
         and pin(snapshot.files["native_image"])==LOCKS["native"]
         and pin(snapshot.files["execution"])==LOCKS["execution"],
         "source-owned actual native image and complete execution identity")
    archives=[Archive(snapshot.files["build"],LOCKS["build"],True),
              Archive(snapshot.files["reference"],LOCKS["reference"],True),
              Archive(snapshot.files["readback"],LOCKS["readback"],False,NATIVE_ARCHIVE_ROOTS)]
    bundle=Bundle(archives)
    need(snapshot.files["execution"]==bundle.read(
        Q_LOCK["native_root"]+"/actual/report.json"),"exact original execution report")
    backend=check_backend(snapshot,bundle)
    provenance=check_reference_provenance(bundle)
    strict=check_behaviour(bundle,backend)
    native=strict_json(snapshot.files["execution"])
    owners=check_complete_owner_replay(bundle,native)
    need(strict["matrix_cases"]==4608 and strict["differences"]==0,
         "every legal native enum pair matches actual independent Torch")
    return {"schema":"heptatorch.puretype-source-owned-contract-check.r131.v1",
            "kind":snapshot.kind,"name":snapshot.name,
            "native":LOCKS["native"],"source":LOCKS["source"],
            "runtime_manifest_sha256":snapshot.runtime_manifest_sha256,
            "complete_legal_native_enum_domain":[0,47],"Undefined":47,"NumOptions_sentinel":48,
            "matrix_cases":4608,"exceptions_preserved":1697,
            "native_return_and_exception_counts":strict["return_and_exception_counts"],
            "controls":strict["controls"],"frames":4961,"Owner_endpoints":9922,
            "provenance":provenance,"full_Owner_replay":owners,
            "cold_builds":2,"products_per_build":196,
            "decoded_native_stack":backend["independent_decoded_stack"],
            "consumed_complete_files":len(bundle.reads),
            "checked_roles":sorted(REQUIRED_ROLES),
            "whole_contract_predicates_verified":True,
            "registered_in_production":False,"canonical_runtime_promoted":False}

def build_specs(api):
    """Return reviewed code registrations; never install or mutate a registry."""
    def verify(snapshot):
        check_snapshot(snapshot)
        return api.Verdict(True,True,REQUIRED_ROLES)
    return {("native",name):api.Verifier(
        "heptatorch.puretype48-complete-native3324.r131.v1",
        REQUIRED_ROLES,HostPath(__file__),verify,64*1024*1024,256*1024*1024)
        for name in SCHEMAS}
