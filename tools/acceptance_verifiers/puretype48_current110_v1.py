"""Source-owned R53 candidate verifier for two complete native ScalarType contracts.

Only immutable Snapshot bytes are consumed. This module performs no filesystem
or network reads, starts no programs and does not import code from evidence.
build_specs is a source-reviewed registration factory; production registration
and canonical runtime activation remain explicit reviewed operations.
"""
import ast,collections,gzip,hashlib,io,json,re,stat,struct,sys,traceback,zipfile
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
            need(roots is not None and len(infos)==323,"whole native capture archive")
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
            def read_bytes(self):return bundle.read(self)
            def read_text(self,encoding="utf-8"):return bundle.read(self).decode(encoding)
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

LOCKS=json.loads("{\"source\":{\"bytes\":15699801,\"sha256\":\"cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63\"},\"native\":{\"bytes\":16764928,\"sha256\":\"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6\"},\"execution\":{\"bytes\":3001806,\"sha256\":\"2c2eddcaa7806d3b4fbd0e4f0212a5404cd076c884e6605501bf1fcad74b1a85\"},\"reference\":{\"bytes\":11629329,\"sha256\":\"6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0\"},\"build\":{\"bytes\":51152768,\"sha256\":\"06867c28ded242d6a7444b8926304ec2e9ba5488d9ec677405dd4bf68cde5a3e\"},\"readback\":{\"bytes\":658903,\"sha256\":\"dc5f7f5a48f06bd2ce73a61c97e9ad8fd413719d8ff8df4421aa1775d93144ac\"}}")
Q_LOCK=json.loads("{\"native_root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/puretype-r53-observation-v1\",\"native_report\":{\"bytes\":3001806,\"sha256\":\"2c2eddcaa7806d3b4fbd0e4f0212a5404cd076c884e6605501bf1fcad74b1a85\"},\"native_config\":{\"schema\":\"heptatorch.puretype4463.actual-native-config.r53.v1\",\"source_index\":{\"bytes\":2285,\"sha256\":\"af0020952028e89c1c0a0940cc5570c53dcf054a3fce0779c35d72328d48032b\"},\"owner_root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/tests/f64_rankn_fill_cross40_v4\",\"admission\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/tools/current_runtime/puretype_contract_r53_v1/admission.py\",\"admission_pin\":{\"bytes\":10846,\"sha256\":\"490c1a5296b4c54a59f489df4ffe92de2a0458e95caaf93a9d2e1c29b7a6a8b5\"},\"paired\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/puretype-native-r53-v1/paired\",\"source\":{\"bytes\":15699801,\"sha256\":\"cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63\"},\"native\":{\"bytes\":16764928,\"sha256\":\"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6\"},\"functions\":4463},\"reference_root\":\"/data/heptatorch-puretype-reference-r129-v2\",\"reference_matrix\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/native-matrix.json\",\"reference_matrix_pin\":{\"bytes\":329509,\"sha256\":\"f2b3832666124ea9ae4ecdf1cbadadad5fcbf7cea106392b79457076f50b2fe4\"},\"reference_analysis\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/report.json\",\"reference_analysis_pin\":{\"bytes\":5627,\"sha256\":\"2df99edebcf821660c69f5c8623274e57355e4be0d827b099c9c28336e402c78\"},\"reference_outer\":{\"bytes\":18308,\"sha256\":\"72b51588336d50c3ffbe7ff96174565bb3e0642b77192aeedd176555551073b7\"},\"native_source\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/observer-r53-v1\"}")
OFFICIAL_BRIDGE=json.loads("{\"schema\":\"heptatorch.puretype-official-source-bridge.r129.v1\",\"repository\":\"pytorch/pytorch\",\"target_commit\":\"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457\",\"reference_wheel_git_version\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"reference_wheel_version\":\"2.15.0+cpu\",\"files\":[{\"path\":\"torch/headeronly/core/ScalarType.h\",\"bytes\":17843,\"sha256\":\"0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2\",\"target_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"reference_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.h\",\"bytes\":9475,\"sha256\":\"0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379\",\"target_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"reference_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.cpp\",\"bytes\":10416,\"sha256\":\"1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d\",\"target_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"reference_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.cpp\"},{\"path\":\"aten/src/ATen/native/TypeProperties.cpp\",\"bytes\":5893,\"sha256\":\"5b37d01b4c8658e18cbcdc122db504564373ee856ca6a9b67e076cd70695ac0e\",\"target_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"reference_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TypeProperties.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TypeProperties.cpp\"},{\"path\":\"torch/csrc/utils/python_arg_parser.h\",\"bytes\":42442,\"sha256\":\"96f337ea15dca376b29dece4a8db13df4c1374a93e6d376fab7159b58fdd78d5\",\"target_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"reference_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.h\"},{\"path\":\"torch/csrc/utils/python_arg_parser.cpp\",\"bytes\":66664,\"sha256\":\"7eeb966319659dd1dad3497b3040c6ddf3746892fa1b613f297ccd1265ef3ae2\",\"target_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"reference_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.cpp\"},{\"path\":\"torch/csrc/utils/tensor_dtypes.cpp\",\"bytes\":1209,\"sha256\":\"6f1ff2ad6391f9da44d9eae92d43a00574be949c57d43ac16bc3f0bfcf620536\",\"target_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"reference_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/tensor_dtypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/tensor_dtypes.cpp\"},{\"path\":\"torch/csrc/Dtype.cpp\",\"bytes\":5991,\"sha256\":\"92094198c51e610da491ff2d1f713b189a8acc9e23d6ab5202f2d6dc2ec90a1e\",\"target_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"reference_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.cpp\"},{\"path\":\"tools/autograd/gen_python_functions.py\",\"bytes\":46586,\"sha256\":\"fe0358cef3af2d10429844ee271e98fb57efbd90db0f0f19ed041d41b4381426\",\"target_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"reference_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/gen_python_functions.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/gen_python_functions.py\"},{\"path\":\"aten/src/ATen/native/native_functions.yaml\",\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\",\"target_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"reference_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/native_functions.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/native_functions.yaml\"},{\"path\":\"tools/autograd/derivatives.yaml\",\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\",\"target_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"reference_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/derivatives.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml\"},{\"path\":\"torchgen/api/python.py\",\"bytes\":58080,\"sha256\":\"b7b71df76c798d1fa50eac90e1c6115a2905ea207fc12e2eff0d5c35f75b4e2b\",\"target_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"reference_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torchgen/api/python.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torchgen/api/python.py\"},{\"path\":\"torch/csrc/utils/python_numbers.h\",\"bytes\":5946,\"sha256\":\"6e49dc680acfcc21596e15806ece9e22a65201b5cbe584c3bc0f678673603893\",\"target_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"reference_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_numbers.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_numbers.h\"},{\"path\":\"torch/csrc/Dtype.h\",\"bytes\":874,\"sha256\":\"c454705d9500c11ab4c6553179a335690960bf540d8e425e5963a43e454437a2\",\"target_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"reference_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.h\"},{\"path\":\"tools/autograd/templates/python_torch_functions.cpp\",\"bytes\":2559,\"sha256\":\"0364be31240219bf4626b548ee68be8c5afa436848979434c4e69fffa346d8b3\",\"target_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"reference_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/templates/python_torch_functions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/templates/python_torch_functions.cpp\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.h\",\"bytes\":45756,\"sha256\":\"eb6e54f30c27e80b4e62f2107248ba96773e40f3c15e720b989e1a2c7c9beeb6\",\"target_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"reference_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.h\"},{\"path\":\"aten/src/ATen/core/ivalue_inl.h\",\"bytes\":89944,\"sha256\":\"7f9d59dbdb7d0bc18ab332fcc519bffbbc7e404546265eb9382466fbe54bd401\",\"target_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"reference_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue_inl.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue_inl.h\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.cpp\",\"bytes\":39242,\"sha256\":\"d44f616f79cc20512c1694a3e40ca907d7299400ab920100e15ec674702c9e15\",\"target_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"reference_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.cpp\"},{\"path\":\"torch/csrc/utils/invalid_arguments.cpp\",\"bytes\":13289,\"sha256\":\"31d6fe246f7ab5ec07e8b65cabee7d48e7d4993194387dcbc2349c9457bc85b5\",\"target_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"reference_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/invalid_arguments.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/invalid_arguments.cpp\"},{\"path\":\"torch/csrc/utils/python_strings.h\",\"bytes\":4745,\"sha256\":\"5d648ebb6b3fda929dbc8caf23c4c5d254173aff4d9e1f50f6b5688806cd2b21\",\"target_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"reference_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_strings.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_strings.h\"},{\"path\":\"torch/csrc/autograd/utils/wrap_outputs.h\",\"bytes\":3778,\"sha256\":\"848b45df7bbdb3596aeef0fb7f87d72e707eccd6548354affe5d497da84a3b20\",\"target_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"reference_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/autograd/utils/wrap_outputs.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/utils/wrap_outputs.h\"},{\"path\":\"torch/csrc/Exceptions.h\",\"bytes\":18307,\"sha256\":\"aeee58797541a9004f8fb544abd5d3f0a288eccf15fcf365d47db83e37b517ca\",\"target_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"reference_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.h\"},{\"path\":\"torch/csrc/Exceptions.cpp\",\"bytes\":11530,\"sha256\":\"a5f0d593deba2d18ebef83dad65068550c43699b5abfa38a2c741f7e4f86d0f8\",\"target_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"reference_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.cpp\"},{\"path\":\"torch/csrc/DynamicTypes.cpp\",\"bytes\":3914,\"sha256\":\"eef056d52af89ef02e207aa7c49a9fc3e0a1e6b85bd4feb2e0cd196131af2247\",\"target_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"reference_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/DynamicTypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/DynamicTypes.cpp\"},{\"path\":\"aten/src/ATen/core/ivalue.h\",\"bytes\":52739,\"sha256\":\"b21dc27d78e481028006cd6bf31d00cd92b23436d3004a05ff3544690146d224\",\"target_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"reference_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue.h\"}],\"whole_named_sources_byte_identical\":true,\"files_count\":25,\"legal_native_enum\":{\"minimum\":0,\"maximum\":47,\"count\":48,\"Undefined\":47,\"NumOptions\":48,\"num_options_is_sentinel\":true},\"whole_commits_equivalent\":false,\"whole_binary_equivalent\":false,\"complete_contract\":false}")
R53_PROFILE=json.loads("{\"schema\":\"heptatorch.puretype.current-r53.cold-pair-profile.v1\",\"base_commit\":\"e33cc7505f59275b27297608208ecd9434c588f7\",\"repository\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository\",\"paired\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/puretype-native-r53-v1/paired\",\"composition_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/runtime/integrated_compat_r53/COMPOSITION_INDEX.json\",\"bytes\":23205,\"sha256\":\"6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5\"},\"portable_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/runtime/integrated_compat_r53/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"e951acc9303f80f7c3de9d4d7c521e88c9e1b353d74ba4929743a6a600b4e93d\"},\"source\":{\"bytes\":15699801,\"sha256\":\"cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63\"},\"native\":{\"bytes\":16764928,\"sha256\":\"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6\"},\"functions\":4463,\"first\":{\"root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-first-r53-v1\",\"build\":{\"bytes\":107522,\"sha256\":\"055a1dc855907db7df69e0b854269759616ab135717c0ca10e364b3cf84e1614\"}},\"second\":{\"root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-second-r53-v1\",\"build\":{\"bytes\":107588,\"sha256\":\"d6e40b1cc88cce5ec1e894add28e9156faaa2bbff874bb7b1920beb28bd5644a\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false}}")
R53_BINDING=json.loads("{\"original_observer\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/tests/puretype_native48_r130_v2\",\"original_index\":{\"bytes\":2285,\"sha256\":\"0151dc3a9fa614597ac5386f85479255ae6c7bbb91603807e6501b2efe2d6c77\"},\"original_entry\":{\"bytes\":45073,\"sha256\":\"c0a25fb82efe986e5d9936c9596b844c047ddc7bc3075a81f1b644204ac423ee\"},\"native_observer\":{\"bytes\":16222,\"sha256\":\"4ac1d9cf4f0f42a60a45cd6c16c2b9d8e458a2c83a96b8169f0ccd5360e12979\"},\"owner_index\":{\"bytes\":3773,\"sha256\":\"8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21\"},\"inverse\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/puretype-native-r53-v1/OBSERVER_BINDING_WHOLE_INVERSE.json\",\"bytes\":115024,\"sha256\":\"dd17c59b6e13c4eb36f35b91ad1b86c2c9938aea84a1ec91f8574eb5ffb70340\"}}")
R53_MACHINE=json.loads("{\"linker\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/tools/current_runtime/integrated_machine_readback_r53_v1/original/image16-linker.hepta\",\"bytes\":307129,\"sha256\":\"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c\"},\"lock\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/tools/current_runtime/integrated_machine_readback_r53_v1/original/native-lock.json\",\"bytes\":1029,\"sha256\":\"90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38\"},\"linker_native_sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\",\"compute\":{\"original_file\":{\"bytes\":16691,\"sha256\":\"a274bff032a1b1d16cea9d07a69ff849fa2ba942716811e4592625eb745994c7\"},\"region\":{\"bytes\":5603,\"sha256\":\"6910ae9b20381d44d0c9abeb664a8fa8800b172af174a09b1a0b295ceab6dfb3\"},\"complete_calculation_body_unchanged\":true},\"full_control_origins\":[[\"R53_MACHINE\",{\"bytes\":16691,\"sha256\":\"a274bff032a1b1d16cea9d07a69ff849fa2ba942716811e4592625eb745994c7\"}],[\"ELF_READER\",{\"bytes\":13381,\"sha256\":\"bc59e434017c8135bc4e48d301bdc1b31971593bd3313ce6d6963a04315e4265\"}],[\"STACK_READER\",{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"}]],\"source_identity\":{\"bytes\":15699801,\"sha256\":\"cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63\"}}")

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

def string(raw, offset):
    need(0 <= offset < len(raw), "string-table offset")
    end = raw.find(b"\0", offset)
    need(end >= offset, "terminated string-table entry")
    return raw[offset:end].decode("ascii")


def parse_elf(raw, name):
    h = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    need(h[0][:7] == b"\x7fELF\x02\x01\x01" and h[1:4] == (1, 62, 1), "ELF64 LE AMD64 ET_REL")
    need(h[8] == 64 and h[11] == 64 and h[6] + h[11] * h[12] <= len(raw), "complete section table")
    need(0 < h[13] < h[12], "section name table index")
    fields = ("name_offset", "type", "flags", "address", "offset", "size", "link", "info", "alignment", "entry_bytes")
    sections = [dict(zip(fields, struct.unpack_from("<IIQQQQIIQQ", raw, h[6] + i * 64)), index=i)
                for i in range(h[12])]
    names = sections[h[13]]
    names_raw = raw[names["offset"]:names["offset"] + names["size"]]
    for section in sections:
        section["name"] = string(names_raw, section["name_offset"])
        need(section["type"] == 8 or section["offset"] + section["size"] <= len(raw), "section file extent")
        alignment = section["alignment"] or 1
        need(alignment <= 4096 and alignment & (alignment - 1) == 0, "linker section alignment")
    tables = {}
    for section in sections:
        if section["type"] != 2:
            continue
        need(section["entry_bytes"] == 24 and section["size"] % 24 == 0, "complete symbol table")
        need(0 < section["link"] < len(sections), "symbol string table index")
        strings = sections[section["link"]]
        need(strings["type"] == 3, "symbol strings are STRTAB")
        values = raw[strings["offset"]:strings["offset"] + strings["size"]]
        table = []
        for i, offset in enumerate(range(section["offset"], section["offset"] + section["size"], 24)):
            n, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", raw, offset)
            row = dict(index=i, name=string(values, n), binding=info >> 4, type=info & 15,
                       visibility=other, section=shndx, value=value, size=size)
            need(shndx < len(sections), "ordinary symbol section index")
            if shndx:
                need(value + size <= sections[shndx]["size"], "complete symbol extent")
            table.append(row)
        tables[section["index"]] = table
    relocs = []
    for section in sections:
        if section["type"] != 4:
            continue
        need(section["entry_bytes"] == 24 and section["size"] % 24 == 0, "complete RELA table")
        need(section["link"] in tables and 0 < section["info"] < len(sections), "RELA links")
        for offset in range(section["offset"], section["offset"] + section["size"], 24):
            at, info, addend = struct.unpack_from("<QQq", raw, offset)
            symbol, kind = info >> 32, info & 0xffffffff
            need(symbol < len(tables[section["link"]]), "relocation symbol index")
            need(kind == 4, "this complete object set uses only R_X86_64_PLT32")
            need(at + 4 <= sections[section["info"]]["size"], "relocation patch extent")
            relocs.append(dict(section=section["info"], offset=at, type=kind, addend=addend,
                               table=section["link"], symbol=symbol))
    return dict(name=name, pin=pin(raw), sections=sections, symbol_tables=tables, relocations=relocs)


def prefix(source, image_bytes, step, close, maximum_stack):
    """Evaluate the complete pinned straight-line f6 and its byte-access helpers."""
    functions = {m[1]: m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M)}
    body = functions["f6"]
    need(hashlib.sha256(body.encode()).hexdigest() == "fc7dd39224b7f8c0c3e69f4a306a61342836d15aebf9e1ebcde0567f92ca1ed3", "complete exact startup function")
    output, workspace = bytearray(4096), bytearray(112)
    for offset, value in ((64, image_bytes), (88, step), (96, close), (104, maximum_stack)):
        struct.pack_into("<Q", workspace, offset, value)
    values, writes, reads = {"v0": output, "v1": workspace}, [], []
    statements = body.splitlines()
    need(statements[1] == "block b0(v0:mutbuf,v1:mutbuf)" and statements[-1] == "end", "single complete startup block")
    for line in statements[2:-1]:
        if line.startswith("  ret("):
            need(line == "  ret(v2)" and values["v2"] == 0, "original startup success return")
            continue
        match = re.fullmatch(r"  (v\d+):u64 = ([a-z.]+)\(([^)]*)\)(.*)", line)
        need(match is not None, "every original startup instruction")
        name, operation, operands, attrs = match.groups()
        need(name not in values, "unique startup SSA definition")
        args = [values[item] for item in operands.split(",")] if operands else []
        attributes = json.loads(attrs) if attrs.strip() else {}
        if operation == "const":
            need(not args and set(attributes) == {"value"}, "exact constant")
            result = attributes["value"]
        elif operation in ("int.add.wrap", "int.sub.wrap"):
            need(len(args) == 2 and not attrs, "exact wrapping arithmetic")
            result = (args[0] + args[1] if operation == "int.add.wrap" else args[0] - args[1]) & ((1 << 64) - 1)
        else:
            need(operation == "call" and set(attributes) == {"function"}, "exact helper call")
            helper = attributes["function"]
            if helper == "f13":
                need(len(args) == 2 and args[0] is workspace and args[1] in (64, 88, 96, 104), "complete startup workspace read")
                result = struct.unpack_from("<Q", workspace, args[1])[0]
                reads.append({"offset": args[1], "value": result})
            else:
                need(helper in ("f14", "f15") and args[0] is output, "original byte store helper")
                width = args[3] if helper == "f14" else 8
                need(len(args) == (4 if helper == "f14" else 3) and 0 <= width <= 8
                     and 0 <= args[1] <= 4096 - width, "full byte-store extent")
                output[args[1]:args[1] + width] = args[2].to_bytes(8, "little")[:width]
                writes.append({"offset": args[1], "bytes": width, "value": args[2]})
                result = 0
        need(isinstance(result, int) and 0 <= result < 1 << 64, "u64 startup result")
        values[name] = result
    need(len(writes) == 191 and len(reads) == 5, "all original startup writes and reads")
    return bytes(output), {"function": pin(body.encode()), "writes": writes, "reads": reads,
                           "helpers": {name: pin(functions[name].encode()) for name in ("f13", "f14", "f15")}}


def stack_paths(units):
    exports = {}
    for number, unit in enumerate(units):
        for name, ordinal in unit["exports"].items():
            need(name not in exports, "unique graph export")
            exports[name] = (number, ordinal)
    edges, weights = {}, {}
    for number, unit in enumerate(units):
        for ordinal, record in enumerate(unit["records"]):
            node = (number, ordinal)
            edges[node] = ({exports[record["name"]]} if record["imported"] else {(number, target) for target in record["calls_from_source"]})
            weights[node] = 0 if record["imported"] else record["decoded_frame"] + 16
    done, active = {}, set()
    for first in sorted(edges):
        if first in done:
            continue
        active.add(first)
        work = [(first, iter(sorted(edges[first])))]
        while work:
            node, children = work[-1]
            target = next(children, None)
            if target is None:
                done[node] = weights[node] + max((done[t] for t in edges[node]), default=0)
                active.remove(node)
                work.pop()
            elif target not in done:
                need(target not in active, "acyclic complete stack graph")
                active.add(target)
                work.append((target, iter(sorted(edges[target]))))
    need(len(done) == len(edges), "all original graph nodes")
    return {"maximum_path_bytes": max(done.values()), "reserved_helper_and_startup_bytes": 4096,
            "required_stack_bytes": max(done.values()) + 4096, "sum_all_frames_bytes": sum(weights.values()),
            "per_function_path_bytes": {str(a) + ":" + str(b): value for (a, b), value in sorted(done.items())}}, {
            "nodes": len(edges), "edges": sum(map(len, edges.values())),
            "adjacency": {str(a) + ":" + str(b): [str(x) + ":" + str(y) for x, y in sorted(targets)] for (a, b), targets in sorted(edges.items())}}


def replay_current_machine(bundle,candidate,binary,build_path,custody):
    C=SimpleNamespace(read=lambda p:strict_json(bundle.read(p)))
    bound={}
    original={"limits":LIMITS}
    build=strict_json(bundle.read(build_path))
    stack_reader=SimpleNamespace(inspect=inspect,longest=longest)
    elf_reader=SimpleNamespace(parse_elf=parse_elf)
    linker_source=bundle.read(R53_MACHINE["linker"]["path"],R53_MACHINE["linker"]).decode()
    lock=strict_json(bundle.read(R53_MACHINE["lock"]["path"],R53_MACHINE["lock"]))
    need(lock["entropy_source_sha256"]==sha(linker_source.encode())
         and lock["native"]["sha256"]==R53_MACHINE["linker_native_sha256"]==build["linker_sha256"],
         "published exact source/native linker binding")
    request_path = build_path.parent / "link.request.bin"
    request = request_path.read_bytes()
    bound[str(request_path)] = pin(request)
    process = build["processes"][-1]
    need(pin(request) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}, "actual complete linker input")
    need(request[:8] == b"HIACGS01" and struct.unpack_from("<3Q", request, 8) == (64, 4, 0)
         and request[32:36] == b"step", "unchanged 64-object session request")
    manifest = C.read(candidate / "source82/tools/current_runtime/source/manifest.json")
    objects, stacks, layout, raw_objects = [], [], [], []
    offset, cursor = 36, 4096
    for number, unit in enumerate(manifest["units"]):
        raw = (build_path.parent / (unit["name"] + ".o")).read_bytes()
        size = struct.unpack_from("<Q", request, offset)[0]
        offset += 8
        need(size == len(raw) and request[offset:offset + size] == raw, "all complete ordered object frames")
        offset += size
        source = (candidate / "source82/tools/current_runtime/source" / unit["path"]).read_bytes()
        current = None
        for line in source.decode().splitlines():
            if line.startswith("fn "):
                current = None if line.endswith("external()") else line[3:line.index("(")]
            elif line == "end":
                current = None
            elif current is not None:
                calls = re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', line)
                need(current not in calls, "direct self-call requires a separate verified tail-call rule")
        decoded = stack_reader.inspect(source, raw)
        obj = elf_reader.parse_elf(raw, unit["name"])
        for section in obj["sections"]:
            if not section["flags"] & 2:
                continue
            need(section["name"] == ".text" and section["type"] == 1 and section["flags"] == 6, "original RX text-only objects")
            alignment = section["alignment"] or 1
            start = (cursor + alignment - 1) & -alignment
            section["image_offset"] = start
            layout.append({"object": unit["name"], "object_index": number, "start": start, "bytes": section["size"], "padding": start - cursor})
            cursor = start + section["size"]
        objects.append(obj)
        stacks.append(decoded)
        raw_objects.append(raw)
    need(offset == len(request) and len(objects) == 64, "complete original link request consumed")
    stack, graph = stack_paths(stacks)
    need(stack == stack_reader.longest(stacks), "every independent DFS path equals the complete original queue result")
    need(set(build["stack"]) == {"maximum_path_bytes", "required_stack_bytes", "reserved_helper_and_startup_bytes", "sum_all_frames_bytes"}
         and {key: stack[key] for key in build["stack"]} == build["stack"], "all four original cold stack aggregates")
    need(stack["required_stack_bytes"] <= original["limits"]["stack_bytes"], "original complete stack limit")
    image_bytes = (cursor + 4095) & -4096
    need(image_bytes == custody["native"]["bytes"] <= original["limits"]["image_bytes"], "original complete image extent")
    globals_ = {}
    for obj in objects:
        for table in obj["symbol_tables"].values():
            for symbol in table:
                if symbol["binding"] == 1 and symbol["section"]:
                    need(symbol["name"] not in globals_, "unique original global symbols")
                    globals_[symbol["name"]] = obj["sections"][symbol["section"]]["image_offset"] + symbol["value"]
    need("step" in globals_ and "close" in globals_, "both original session exports")
    header, header_proof = prefix(linker_source, image_bytes, globals_["step"], globals_["close"], stack["maximum_path_bytes"])
    reconstructed = bytearray(image_bytes)
    reconstructed[:4096] = header
    for raw, obj in zip(raw_objects, objects):
        for section in obj["sections"]:
            if "image_offset" in section:
                at, source_at, size = section["image_offset"], section["offset"], section["size"]
                reconstructed[at:at + size] = raw[source_at:source_at + size]
    relocations, patch_ranges = [], []
    for obj in objects:
        for table in obj["symbol_tables"].values():
            need(all(symbol["name"] in globals_ for symbol in table if symbol["binding"] == 1 and not symbol["section"]), "all external symbols resolved")
        for relocation in obj["relocations"]:
            symbol = obj["symbol_tables"][relocation["table"]][relocation["symbol"]]
            target = (obj["sections"][symbol["section"]]["image_offset"] + symbol["value"]
                      if symbol["section"] else globals_[symbol["name"]])
            place = obj["sections"][relocation["section"]]["image_offset"] + relocation["offset"]
            displacement = target + relocation["addend"] - place
            need(-(1 << 31) <= displacement < 1 << 31, "signed PLT32 displacement")
            struct.pack_into("<i", reconstructed, place, displacement)
            patch_ranges.append((place, place + 4))
            relocations.append({"object": obj["name"], "symbol": symbol["name"], "place": place,
                                "target": target, "addend": relocation["addend"], "displacement": displacement})
    patch_ranges.sort()
    need(all(a[1] <= b[0] for a, b in zip(patch_ranges, patch_ranges[1:])), "all relocation writes disjoint")
    actual = binary.read_bytes()
    need(bytes(reconstructed) == actual, "every byte of the actual linked image equals its independent source/object reconstruction")
    return {"objects":objects,"source_machine_stack_tables":stacks,
            "layout":layout,"global_symbols":globals_,"relocations":relocations,
            "stack":stack,"graph":graph,"complete_prefix":header_proof,
            "prefix":pin(header),"reconstructed_image":pin(reconstructed),
            "all_image_bytes_equal":True,"all_function_stack_paths_equal":True,
            "all_source_direct_self_calls":0,"complete_request":pin(request),
            "original_source_compute":R53_MACHINE["compute"]}

def check_backend(snapshot,bundle):
    need(__debug__,"original native stack assertions enabled")
    Path=bundle.Path;read=bundle.read;q=R53_PROFILE
    composition_raw=read(q["composition_index"]["path"],q["composition_index"])
    portable_raw=read(q["portable_index"]["path"],q["portable_index"])
    index=strict_json(composition_raw);portable=strict_json(portable_raw)
    need(index["schema"]=="heptatorch.integrated-compat.source110.r53.v1"
         and index["status"]=="PASS_INTEGRATED_SOURCE_ONLY" and index["actual_source"] is True
         and index["unit_count"]==64 and index["limits"]==LIMITS and len(LIMITS)==14,
         "exact original current R53 source composition")
    need(index["files"]==portable["files"] and len(index["files"])==110,
         "distinct complete source indices bind the same 110 files")
    for role,count in (("source82",82),("client14",14),("canonical-client14",14)):
        need(sum(n.startswith(role+"/") for n in index["files"])==count,
             "complete source82 and both original client14 populations")
    for name,wanted in q["controls"].items():
        read(Path(q["repository"])/name,wanted)
    original=strict_json(read(Path(q["repository"])/"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json"))
    need(original["limits"]==LIMITS and len(original["toolchain"])==2,
         "original frozen toolchain and fourteen limits")
    for name,wanted in original["files"].items():read(Path(q["repository"])/name,wanted)
    expected_manifest=strict_json(read(Path(q["first"]["root"])/"candidate/source82/tools/current_runtime/source/manifest.json"))
    first=strict_json(read(Path(q["first"]["root"])/"native/build.json",q["first"]["build"]))
    first_objects={u["name"]:u["object_sha256"] for u in first["units"]}
    need(len(first_objects)==64,"whole first actual cold compiler product set")
    expected_manifest["expected_native_sha256"]=LOCKS["native"]["sha256"]
    for entry in expected_manifest["units"]:
        need(entry["name"] in first_objects,"every qualified unit has actual original object")
        entry["expected_object_sha256"]=first_objects[entry["name"]]
    need(snapshot.source_files[MANIFEST]==json_bytes(expected_manifest)
         and snapshot.runtime_manifest_sha256==sha(snapshot.source_files[MANIFEST])
         and snapshot.native_sha256==LOCKS["native"]["sha256"],
         "explicit complete manifest augmentation from actual64 objects and native")
    current_manifest=strict_json(snapshot.source_files[MANIFEST])
    wanted_paths={MANIFEST}|{"tools/current_runtime/source/"+r["path"]
                            for r in [current_manifest["runtime"]]+current_manifest["units"]}
    need(set(snapshot.source_files)==wanted_paths,"complete current canonical source closure")
    def source_bind(path,wanted):
        raw=snapshot.source_files[str(path)]
        need(sha(raw)==wanted,"whole canonical HIA source")
        return raw
    aggregate,units,shape=check_sources(current_manifest,PurePosixPath("tools/current_runtime/source"),source_bind)
    need(pin(aggregate)==LOCKS["source"]==q["source"]
         and len(units)==64 and shape["functions"]==4463,
         "all original source gate predicates on the current full physical partition")
    image=snapshot.files["native_image"]
    need(pin(image)==LOCKS["native"]==q["native"] and len(image)<=LIMITS["image_bytes"]
         and image[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",image,16)[0]==2
         and struct.unpack_from("<H",image,18)[0]==62,"bounded actual current ELF")
    compiled_objects=[];views=[]
    first_root=Path(q["first"]["root"])/"native"
    for entry,source,parsed in units:
        obj=read(first_root/(entry["name"]+".o"))
        need(sha(obj)==entry["expected_object_sha256"] and 64<=len(obj)<=LIMITS["object_bytes"]
             and obj[:6]==b"\x7fELF\x02\x01"
             and struct.unpack_from("<H",obj,16)[0]==1
             and struct.unpack_from("<H",obj,18)[0]==62,"complete original x86-64 relocatable")
        compiled_objects.append(obj);views.append(inspect(source,obj))
    decoded=longest(views);stack={k:v for k,v in decoded.items() if k!="per_function_path_bytes"}
    need(stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"]<=LIMITS["stack_bytes"]
         and stack["reserved_helper_and_startup_bytes"]==LIMITS["stack_reserve_bytes"],
         "all decoded current stack limits")
    link_request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"
    link_request+=b"".join(struct.pack("<Q",len(obj))+obj for obj in compiled_objects)
    need(len(link_request)<=LIMITS["link_bytes"],"original full link request limit")
    cold=[]
    for label in ("first","second"):
        root=Path(q[label]["root"]);candidate=root/"candidate";buildroot=root/"native"
        b=strict_json(read(buildroot/"build.json",q[label]["build"]))
        need(b["schema"]=="heptatorch.complete-runtime-build.v1"
             and b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["objects_reused"] is False
             and b["all_inputs_unchanged"] is True and b["limits"]==LIMITS,
             "actual independent fresh original cold build and limits")
        actual_files={str(p.relative_to(candidate)):pin(read(p)) for p in candidate.rglob("*") if p.is_file()}
        need(actual_files==index["files"],"entire actual110 source census and all full bytes")
        need(read(root/"SOURCE_INDEX.json")==portable_raw,"actual original portable source index retained")
        prefix="source82/tools/current_runtime/source/"
        source_inputs={"source82/tools/current_runtime/build.py",
                       "source82/tools/stack_budget/inspect_stack.py",
                       prefix+"manifest.json",prefix+"runtime.hepta",
                       *(prefix+e["path"] for e in current_manifest["units"])}
        got_sources={};got_tools={}
        for name,wanted in b["inputs"].items():
            read(name,wanted)
            if "/source82/" in name:
                rel="source82/"+name.rsplit("/source82/",1)[1]
                need(rel in source_inputs and wanted==index["files"][rel]
                     and rel not in got_sources and str(candidate/rel)==name,
                     "every original compiler source path and identity")
                got_sources[rel]=wanted
            else:
                tool=Path(name).name
                need(tool in original["toolchain"] and wanted==original["toolchain"][tool]
                     and tool not in got_tools and str(root/"toolchain"/tool)==name,
                     "exact original compiler and linker actual path and full bytes")
                got_tools[tool]=wanted
        need(set(got_sources)==source_inputs and len(got_tools)==2,
             "all seventy original build inputs")
        need(b["compiler_sha256"]==got_tools["stack-module-compiler"]["sha256"]
             and b["linker_sha256"]==got_tools["stack-linker-session"]["sha256"]
             and b["stack_inspector_sha256"]==q["stack_reader"]["sha256"],
             "original compiler/linker/stack-reader identities")
        need(read(candidate/"source82/tools/current_runtime/build.py",q["builder"])
             and read(candidate/"source82/tools/stack_budget/inspect_stack.py",q["stack_reader"]),
             "complete original current builder and stack-reader code")
        physical_raw=read(candidate/prefix/"manifest.json")
        physical=strict_json(physical_raw)
        need(b["manifest_sha256"]==sha(physical_raw)==index["files"][prefix+"manifest.json"]["sha256"]
             and b["source_sha256"]==q["source"]["sha256"]
             and physical["runtime"]==current_manifest["runtime"],
             "actual physical manifest and current complete runtime identity")
        unqualified=strict_json(snapshot.source_files[MANIFEST])
        del unqualified["expected_native_sha256"]
        for entry in unqualified["units"]:del entry["expected_object_sha256"]
        need(physical==unqualified,"only explicit image/object qualification metadata added")
        for key,value in shape.items():need(b[key]==value,"full original source statistic: "+key)
        need(b["stack"]==stack and len(b["units"])==64 and len(b["processes"])==65
             and [r["name"] for r in b["processes"]]==[e["name"] for e,_,_ in units]+["link"],
             "all original current compile/link processes and decoded stack")
        for receipt in b["processes"]:
            need(receipt["started"] is True and receipt["exit_code"]==0
                 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                 and receipt["stderr_bytes"]==0 and receipt["stderr_sha256"]==sha(b"")
                 and not receipt.get("timed_out"),"every original process clean terminal")
        need(read(buildroot/"heptatorch")==image and read(buildroot/"link.request.bin")==link_request
             and b["native_basename"]=="heptatorch" and b["native_bytes"]==len(image)
             and b["native_sha256"]==sha(image) and b["link_exit"]==0,
             "whole actual current ELF and ordered linker input from both cold builds")
        for (entry,source,parsed),receipt,compiled,obj in zip(units,b["processes"][:-1],b["units"],compiled_objects):
            name=entry["name"]
            need(read(candidate/prefix/entry["path"])==source
                 and read(buildroot/(name+".o"))==obj,
                 "both cold products and all64 current source files equal whole bytes")
            need(receipt["input_bytes"]==len(source) and receipt["input_sha256"]==sha(source)
                 and receipt["stdout_bytes"]==len(obj) and receipt["stdout_sha256"]==sha(obj)
                 and read(buildroot/(name+".stderr"))==b"",
                 "whole actual compiler input, product and empty stderr")
            need(compiled==dict(name=name,source_sha256=sha(source),object_sha256=sha(obj),
                     object_bytes=len(obj),functions=parsed["functions"],blocks=parsed["blocks"],
                     instructions=parsed["instructions"],compiler_exit=0,compiler_stderr_bytes=0),
                 "each complete original compiler record")
        receipt=b["processes"][-1]
        need(receipt["input_bytes"]==len(link_request) and receipt["input_sha256"]==sha(link_request)
             and receipt["stdout_bytes"]==len(image) and receipt["stdout_sha256"]==sha(image)
             and read(buildroot/"link.stderr")==b"","whole original linker input/output/stderr")
        cold.append({"role":label,"build":q[label]["build"],"source_inputs":got_sources,
                     "toolchain_inputs":got_tools,"objects":64,"processes":b["processes"],
                     "stack":stack,"complete_native":pin(image),"link_request":pin(link_request)})
    paired=Path(q["paired"])
    need(read(paired/"composed/aggregate.hepta")==aggregate
         and read(paired/"native-first/heptatorch")==image,
         "original observer points to exact new complete source and ELF bytes")
    observer=Path(Q_LOCK["native_source"]);previous=Path(R53_BINDING["original_observer"])
    old_index_raw=read(previous/"source-index.json",R53_BINDING["original_index"])
    new_index_raw=read(observer/"source-index.json",Q_LOCK["native_config"]["source_index"])
    old_index,new_index=strict_json(old_index_raw),strict_json(new_index_raw)
    need(old_index["schema"]==new_index["schema"]
         and set(old_index["files"])==set(new_index["files"])
         and [n for n in old_index["files"] if old_index["files"][n]!=new_index["files"][n]]
              ==["basis-entry-contracts.json"],"original observer implementation and full population unchanged")
    for directory,source_index in ((previous,old_index),(observer,new_index)):
        actual_names={str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}
        need(actual_names==set(source_index["files"])|{"source-index.json"},
             "complete original and current observer source census")
        for name,wanted in source_index["files"].items():read(directory/name,wanted)
    for name in old_index["files"]:
        if name!="basis-entry-contracts.json":
            need(read(previous/name)==read(observer/name),"each original observer source byte unchanged")
    native_code=read(observer/"native.py",R53_BINDING["native_observer"])
    need(pin(native_code)==R53_BINDING["native_observer"],"complete unchanged original native observer")
    old_entry_raw=read(previous/"basis-entry-contracts.json",R53_BINDING["original_entry"])
    new_entry_raw=read(observer/"basis-entry-contracts.json",new_index["files"]["basis-entry-contracts.json"])
    old_entry,new_entry=strict_json(old_entry_raw),strict_json(new_entry_raw)
    need(set(old_entry)==set(new_entry) and len(new_entry)==17,
         "all seventeen whole original/current entry bindings")
    functions={m[1].decode():m[0] for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",aggregate,re.M)}
    for name,body in new_entry.items():
        need(functions[name]==body.encode(),"entire actual R53 entry binding: "+name)
    inverse=strict_json(read(R53_BINDING["inverse"]["path"],R53_BINDING["inverse"]))
    need(inverse["source"]==LOCKS["source"] and inverse["full_contract_qualified"] is False
         and inverse["original_observer_implementation_unchanged"] is True
         and inverse["original_owner25_unchanged"] is True
         and len(inverse["rows"])==2,"explicit source-only relationship does not inherit qualification")
    for row,name,old_raw,new_raw in zip(inverse["rows"],("basis-entry-contracts.json","source-index.json"),
                                      (old_entry_raw,old_index_raw),(new_entry_raw,new_index_raw)):
        need(row["relative"]==name and row["before"]==dict(**pin(old_raw),utf8=old_raw.decode())
             and row["after"]==dict(**pin(new_raw),utf8=new_raw.decode()),"complete observer binding inverse")
    owner=Path(Q_LOCK["native_config"]["owner_root"])
    owner_index=strict_json(read(owner/"source-index.json",R53_BINDING["owner_index"]))
    need({str(p.relative_to(owner)) for p in owner.rglob("*") if p.is_file()}
         ==set(owner_index["files"])|{"source-index.json"},"complete original25 Owner source census")
    for name,wanted in owner_index["files"].items():read(owner/name,wanted)
    read(Q_LOCK["native_config"]["admission"],Q_LOCK["native_config"]["admission_pin"])
    machine=replay_current_machine(bundle,Path(q["first"]["root"])/"candidate",
             Path(q["first"]["root"])/"native/heptatorch",first_root/"build.json",
             {"native":LOCKS["native"]})
    need(machine["stack"]==decoded and machine["reconstructed_image"]==LOCKS["native"],
         "independent complete machine DFS and every linked byte")
    fact={"schema":"heptatorch.r53.puretype.complete-current-backend.v1",
          "status":"PASS_COMPLETE_CURRENT64_COLD_PAIR_SOURCE_AND_MACHINE",
          "source":LOCKS["source"],"native":LOCKS["native"],"physical_sources":110,
          "current_functions":4463,"cold_builds":cold,"original_limits":LIMITS,
          "current_manifest":pin(snapshot.source_files[MANIFEST]),"source_summary":shape,
          "machine":machine,"observer_binding":R53_BINDING["inverse"],
          "original_observer_unchanged":True,"original_Owner25_unchanged":True,
          "full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
    bundle.save("/verified-in-memory/current-r53/complete-backend.json",fact)
    return {"source":LOCKS["source"],"native":LOCKS["native"],"inputs":dict(bundle.reads),
            "report":pin(bundle.read("/verified-in-memory/current-r53/complete-backend.json")),
            "independent_decoded_stack":stack,"current_source_manifest":pin(snapshot.source_files[MANIFEST]),
            "machine":machine}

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
  need(native["source"]==config["source"] and native["native"]==config["native"] and native["functions"]==4470 and native["native_executed"] is True and native["Torch_executed"] is False and native["strict_Torch_qualified"] is False,"native observation bound to exact current R53 identity")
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
  result.update(status="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH" if not differences else "FAIL_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH",source=native["source"],native=native["native"],functions=4470,actual_native_processes=[x["actual_native_pid"] for x in sessions],actual_Torch_process=matrix["actual_process"],matrix_cases=4608,per_operation_cases=2304,reference_calls=16554,reference_full_exception_texts=1697,return_and_exception_counts=dict(counts),Undefined_pairs_per_operator=95,NumOptions_in_primary_matrix=False,controls=dict(repeated_semantics=repeated,protocol=protocol,framing=framing,foreign=foreign),complete_raw_frames=complete_frame_count,complete_reported_Owner_endpoints=9922,pure_Owner_identities_checked=owners,whole_raw_request_response_reparsed=True,differences=len(differences),complete_join=pin(read(out/"complete-join.json")),diagnostic_classes=pin(read(out/"diagnostic-classes.json")),native_cold_pair=admitted["report"],original_eleven=True,whole17467_12567_custody_equal=True)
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
    need(LOCKS["build"] is not None and LOCKS["readback"] is not None,
         "complete current evidence archive identities must be frozen before admission")
    need(snapshot.kind=="native" and snapshot.name in SCHEMAS,
         "only two complete source-reviewed native ScalarType declarations")
    need(set(snapshot.files)==REQUIRED_ROLES,"all and only five immutable evidence roles")
    need(type(snapshot.files["native_image"])is bytes
         and pin(snapshot.files["native_image"])==LOCKS["native"]
         and pin(snapshot.files["execution"])==LOCKS["execution"],
         "source-owned current native image and complete actual observation report")
    archives=[Archive(snapshot.files["build"],LOCKS["build"],True),
              Archive(snapshot.files["reference"],LOCKS["reference"],True),
              Archive(snapshot.files["readback"],LOCKS["readback"],True)]
    bundle=Bundle(archives)
    need(snapshot.files["execution"]==bundle.read(Q_LOCK["native_root"]+"/actual/report.json"),
         "exact current full execution report")
    backend=check_backend(snapshot,bundle)
    provenance=check_reference_provenance(bundle)
    strict=check_behaviour(bundle,backend)
    native=strict_json(snapshot.files["execution"])
    owners=check_complete_owner_replay(bundle,native)
    need(strict["matrix_cases"]==4608 and strict["differences"]==0,
         "every legal native enum pair matches actual independent fixed Torch")
    proof={"schema":"heptatorch.puretype.current-r53.full-contract-check.v1",
           "kind":snapshot.kind,"name":snapshot.name,"native":LOCKS["native"],"source":LOCKS["source"],
           "runtime_manifest_sha256":snapshot.runtime_manifest_sha256,
           "complete_legal_native_enum_domain":[0,47],"Undefined":47,"NumOptions_sentinel":48,
           "matrix_cases":4608,"exceptions_preserved":1697,
           "native_return_and_exception_counts":strict["return_and_exception_counts"],
           "controls":strict["controls"],"frames":4961,"Owner_endpoints":9922,
           "provenance":provenance,"full_Owner_replay":owners,"cold_builds":2,
           "original_objects_per_build":64,"original_processes_per_build":65,
           "decoded_native_stack":backend["independent_decoded_stack"],
           "complete_machine_readback":backend["machine"],
           "consumed_complete_files":len(bundle.reads),"checked_roles":sorted(REQUIRED_ROLES),
           "whole_contract_predicates_verified":True,"factory_available":True,
           "default_registry_modified":False,"canonical_runtime_promoted":False,
           "full_SOURCE_admission":False,"full_pytorch_rewrite_complete":False}
    return proof

def build_specs(api):
    """Return exactly two reviewed R53 registrations; evidence selects no code."""
    def verify(snapshot):
        check_snapshot(snapshot)
        return api.Verdict(True,True,REQUIRED_ROLES)
    return {("native",name):api.Verifier(
        "heptatorch.puretype48-complete-native-r53.v1",
        REQUIRED_ROLES,HostPath(__file__),verify,128*1024*1024,256*1024*1024)
        for name in SCHEMAS}


# Complete source-owned component boundary.

"""Immutable complete current110 cold-pair admission for ScalarType.

The two inputs are the unchanged complete CI artifacts, not rewritten reports.
Source parsing, every object frame, both stack algorithms, ELF relocation, and
the original startup evaluator are supplied by the unchanged source-owned R53
verifier. The new page-stack header is accepted only after its whole-source
forward/reverse relation to the old header has been independently recomputed.
This module's verification entry points perform no filesystem or process I/O.
"""
import hashlib, io, json, re, stat, struct, zipfile, zlib
from pathlib import PurePosixPath

ARCHIVES = (
    {'run_id':52901716347, 'artifact_id':18303779201, 'prefix':'', 'members':12075,
     'bytes':73749709, 'sha256':'aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd'},
    {'run_id':52918443892, 'artifact_id':18312311335, 'prefix':'native-root/', 'members':36263,
     'bytes':79945722, 'sha256':'d46967aafd187d70e5dce54da837367f9c5f7970bdc0f82099e545bfb6d81ac4'},
)
PROFILE = {'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}
NATIVE = {'bytes':16756736,'sha256':'8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}
SOURCE_SHA = '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'
LINKER_SOURCE = {'bytes':309879,'sha256':'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'}
PARENT_LINKER = {'bytes':307129,'sha256':'cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'}
PAGE_SOURCE = {'bytes':7824,'sha256':'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'}
BUILDER = {'bytes':18797,'sha256':'1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717'}
OLD_BUILDER = {'bytes':18797,'sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}
INSPECTOR = {'bytes':4962,'sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'}
COUNTS = {'functions':4470,'blocks':44441,'instructions':210404,'external_calls':26562,'unit_count':64}
def cold_need(value, message):
    if not value: raise ValueError(message)
def cold_pin(raw): return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def ident(row): return {k:row[k] for k in ('bytes','sha256')}
def encode(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

class CapturedCI:
    def __init__(self, raw, specification, parse):
        cold_need(type(raw) is bytes and cold_pin(raw)==ident(specification),'entire fixed independent CI archive')
        self.spec=specification; self.z=zipfile.ZipFile(io.BytesIO(raw)); self.reads={}; self.parse=parse
        infos=self.z.infolist()
        cold_need(len(infos)==specification['members'] and len({i.filename for i in infos})==len(infos),'complete unique fixed CI member population')
        cold_need(sum(i.file_size for i in infos)<=1024*1024*1024,'bounded entire CI expansion')
        for i in infos:
            p=PurePosixPath(i.filename)
            cold_need(not p.is_absolute() and str(p)==i.filename and '..' not in p.parts and '\\' not in i.filename
                 and not i.is_dir() and not i.flag_bits&1 and stat.S_ISREG(i.external_attr>>16)
                 and 0<=i.file_size<=128*1024*1024,'ordinary complete CI archive member')
            self.z.read(i)  # Full decompression and CRC of every original member.
        self.logical_bytes=sum(i.file_size for i in infos)
    def read(self, name, wanted=None):
        member=self.spec['prefix']+name; raw=self.z.read(member); got=cold_pin(raw)
        if wanted is not None: cold_need(got==ident(wanted),'whole original member identity: '+member)
        cold_need(member not in self.reads or self.reads[member]==got,'immutable captured member')
        self.reads[member]=got
        return raw
    def document(self,name,wanted=None): return self.parse(self.read(name,wanted))

def header(V, page, parent, candidate, image_bytes, step, close, maximum_stack):
    cold_need(cold_pin(parent)==PARENT_LINKER and cold_pin(candidate)==LINKER_SOURCE,'complete parent/current linker source')
    derived, relation=page.derive(parent)
    cold_need(derived==candidate and relation['complete_original_whole_source_inverse'] is True
         and relation['unchanged_complete_functions']==42,'all44 complete linker bodies and exact two-function inverse')
    old, original=V.prefix(parent.decode(),image_bytes,step,close,maximum_stack)
    cold_need(0<=maximum_stack<=8384512,'unchanged full stack-path bound')
    exact=maximum_stack+4096; rounded=(exact+4095)&~4095
    cold_need(rounded>=exact and rounded<=8388608,'source page-stack guards')
    result=bytearray(old); patches=[]
    for offset,value in ((248,rounded+8192),(305,rounded+8192),(317,rounded),(353,rounded+4096)):
        previous=bytes(result[offset:offset+4]); struct.pack_into('<I',result,offset,value)
        patches.append({'offset':offset,'before_hex':previous.hex(),'after_hex':bytes(result[offset:offset+4]).hex(),'value':value})
    cold_need(struct.unpack_from('<Q',result,372)[0]==exact,'unchanged exact whole-path plus reserve')
    return bytes(result),{'original_complete_prefix':original,'parent_source':cold_pin(parent),'current_source':cold_pin(candidate),
                         'whole_source_relation':relation,'page_stack_writes':patches,'required_stack_bytes':exact,
                         'usable_stack_bytes':rounded,'all_original_header_bytes_retained_except_four_proved_fields':True}

def reconstruct(V,page,parent,candidate,entries,objects,sources,views,image):
    parsed=[];cursor=4096;layout=[]
    for index,(entry,raw,source) in enumerate(zip(entries,objects,sources)):
        current=None
        for line in source.decode().splitlines():
            if line.startswith('fn '): current=None if line.endswith('external()') else line[3:line.index('(')]
            elif line=='end': current=None
            elif current is not None:
                cold_need(current not in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',line),'original direct-self-call exclusion')
        obj=V.parse_elf(raw,entry['name'])
        for section in obj['sections']:
            if not section['flags']&2: continue
            cold_need(section['name']=='.text' and section['type']==1 and section['flags']==6,'all original RX text-only sections')
            alignment=section['alignment'] or 1;start=(cursor+alignment-1)&-alignment;section['image_offset']=start
            layout.append({'object':entry['name'],'object_index':index,'start':start,'bytes':section['size'],'padding':start-cursor})
            cursor=start+section['size']
        parsed.append(obj)
    stack,graph=V.stack_paths(views)
    cold_need(stack==V.longest(views),'independent DFS and queue stack values for every function')
    extent=(cursor+4095)&-4096
    cold_need(extent==len(image)<=V.LIMITS['image_bytes'],'whole image section extent')
    globals_={}
    for obj in parsed:
        for table in obj['symbol_tables'].values():
            for symbol in table:
                if symbol['binding']==1 and symbol['section']:
                    cold_need(symbol['name'] not in globals_,'unique global export')
                    globals_[symbol['name']]=obj['sections'][symbol['section']]['image_offset']+symbol['value']
    cold_need('step' in globals_ and 'close' in globals_,'both original native session exports')
    prefix,proof=header(V,page,parent,candidate,extent,globals_['step'],globals_['close'],stack['maximum_path_bytes'])
    result=bytearray(extent);result[:4096]=prefix
    for raw,obj in zip(objects,parsed):
        for section in obj['sections']:
            if 'image_offset' in section:
                at,source_at,size=section['image_offset'],section['offset'],section['size']
                result[at:at+size]=raw[source_at:source_at+size]
    relocations=[];patches=[]
    for obj in parsed:
        for table in obj['symbol_tables'].values():
            cold_need(all(s['name'] in globals_ for s in table if s['binding']==1 and not s['section']),'all external symbols resolved')
        for relocation in obj['relocations']:
            symbol=obj['symbol_tables'][relocation['table']][relocation['symbol']]
            target=(obj['sections'][symbol['section']]['image_offset']+symbol['value'] if symbol['section'] else globals_[symbol['name']])
            place=obj['sections'][relocation['section']]['image_offset']+relocation['offset'];displacement=target+relocation['addend']-place
            cold_need(-(1<<31)<=displacement<1<<31,'original signed PLT32 displacement')
            struct.pack_into('<i',result,place,displacement);patches.append((place,place+4))
            relocations.append({'object':obj['name'],'symbol':symbol['name'],'place':place,'target':target,'addend':relocation['addend'],'displacement':displacement})
    patches.sort();cold_need(all(a[1]<=b[0] for a,b in zip(patches,patches[1:])),'all relocation writes disjoint')
    cold_need(bytes(result)==image,'every linked image byte independently reconstructed')
    return {'objects':parsed,'source_machine_stack_tables':views,'layout':layout,'global_symbols':globals_,
            'relocations':relocations,'stack':stack,'graph':graph,'complete_prefix':proof,'prefix':cold_pin(prefix),
            'reconstructed_image':cold_pin(image),'all_image_bytes_equal':True,'all_function_stack_paths_equal':True,
            'all_source_direct_self_calls':0}

def check_cold(V,page,c):
    profile=c.document('restored/PROFILE.json',PROFILE)
    cold_need(profile['schema']=='heptatorch.current110.production-source.v1' and profile['original14_limits']==V.LIMITS
         and len(V.LIMITS)==14 and profile['source_counts']=={'functions':4470,'blocks':44441,'instructions':210404,'units_planned':64}
         and profile['expected_native_sha256'] is None,'fixed whole current110 canonical profile without inherited native')
    index=c.document('machine/result/CANONICAL_SOURCE_INDEX.json')
    cold_need(index['counts']==COUNTS and index['original_limits']==V.LIMITS
         and index['historical_H_source_index_fabricated'] is False,'actual canonical source projection and limits')
    files={};physical={}
    for group,prefix,count in (('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)):
        cold_need(len(index[group])==count,'complete original source82/client14/canonical-client14 population')
        for name,row in index[group].items():
            logical=prefix+'/'+name;cold_need(logical in profile['files'] and ident(row)==profile['files'][logical],'whole original source/profile identity')
            raw=c.read('restored/'+logical,row);files[logical]=raw;physical[row['path']]=raw
    cold_need(set(files)==set(profile['files']) and len(files)==110,'all and only canonical110 files')
    actual_names={n[len(c.spec['prefix']+'restored/'):] for n in c.z.namelist() if any(n.startswith(c.spec['prefix']+'restored/'+p+'/') for p in ('source82','client14','canonical-client14'))}
    cold_need(actual_names==set(files),'closed canonical source archive population')
    request=c.document('native/result/REQUEST.json');report=c.document('native/result/REPORT.json')
    build=c.document('native/result/cold/build.json',report['build']);cold=PurePosixPath(report['build']['path']).parent
    package=PurePosixPath(request['package'])
    for logical,raw in files.items():
        cold_need(str(package/logical) in physical and physical[str(package/logical)]==raw,'every canonical source path exact')
    cold_need(report['schema']=='heptatorch.current110.ci-original65-build.v1' and report['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'
         and report['error'] is None and report['preserved_build_status']=='PASS_NATIVE_BUILD_ONLY'
         and report['execution_origin']=='new-independent-CI-execution' and report['historical_H_job_completion_claimed'] is False,'actual independently executed CI65 record')
    cold_need(build['schema']=='heptatorch.complete-runtime-build.v1' and build['status']=='PASS_NATIVE_BUILD_ONLY'
         and build['objects_reused'] is False and build['all_inputs_unchanged'] is True and build['limits']==V.LIMITS,'original cold build and all14 limits')
    cold_need(build['processes']==report['preserved_original_process_records'] and len(build['processes'])==65
         and len(build['units'])==build['units_planned']==64,'whole original65 process records unchanged')
    children=[]
    for i in range(65):
        tool=str(cold/'toolchain'/('stack-module-compiler' if i<64 else 'stack-linker-session'))
        children.append({'argv':[tool],'executable':tool,'cwd':str(cold),'env':{'PATH':''}})
    cold_need(report['children']==children and report['original65_child_argv_cwd_env_runtime_observed'] is True,'all65 actual argv/cwd/env/executable observations')
    old=files['source82/tools/current_runtime/build.py'];new=c.read('restored/tools/current_runtime/build.py',BUILDER)
    cold_need(cold_pin(old)==OLD_BUILDER,'whole original source-owned builder')
    before=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    cold_need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old,'complete exact executed-builder forward and reverse inverse')
    inspector=c.read('restored/tools/stack_budget/inspect_stack.py',INSPECTOR)
    cold_need(inspector==files['source82/tools/stack_budget/inspect_stack.py'],'whole unchanged original stack inspector')
    physical[str(package/'tools/current_runtime/build.py')]=new;physical[str(package/'tools/stack_budget/inspect_stack.py')]=inspector
    for role,member in (('compiler','toolchain/build/inputs/stack-module-compiler'),('linker','toolchain/build/candidate-linker')):
        tool=c.read(member,profile['toolchain'][role]);physical[request[role]]=tool
        cold_need(c.read('native/result/cold/toolchain/'+('stack-module-compiler' if role=='compiler' else 'stack-linker-session'))==tool,'whole original cold tool snapshots')
    mpath='source82/tools/current_runtime/source/';mraw=files[mpath+'manifest.json'];manifest=V.strict_json(mraw)
    selected={mpath+'manifest.json',mpath+'runtime.hepta'}|{mpath+e['path'] for e in manifest['units']}
    expected={str(package/n):cold_pin(files[n]) for n in selected}
    expected.update({str(package/'tools/current_runtime/build.py'):cold_pin(new),str(package/'tools/stack_budget/inspect_stack.py'):cold_pin(inspector)})
    expected.update({request[role]:profile['toolchain'][role] for role in ('compiler','linker')})
    cold_need(len(expected)==70 and build['inputs']==expected,'all70 actual source/builder/inspector/tool inputs exact')
    for name,wanted in expected.items(): cold_need(cold_pin(physical[name])==wanted,'every actual input fully read')
    source_root=package/mpath
    def bind(path,wanted=None):
        raw=physical[str(path)]
        if wanted is not None:cold_need(cold_pin(raw)['sha256']==wanted,'whole source manifest pin')
        return raw
    aggregate,units,shape=V.check_sources(manifest,source_root,bind)
    cold_need(cold_pin(aggregate)['sha256']==SOURCE_SHA and len(units)==64 and shape['functions']==4470,'complete current4470 aggregate')
    cold_need(all(build[k]==v for k,v in shape.items()) and build['manifest_sha256']==cold_pin(mraw)['sha256']
         and build['source_sha256']==SOURCE_SHA,'all original source summary and full manifest predicates')
    cold_need(c.read('native/result/cold/runtime.hepta')==aggregate and c.read('native/result/cold/manifest.json')==mraw,'whole actual cold runtime/manifest snapshots')
    cold_need(build['compiler_sha256']==profile['toolchain']['compiler']['sha256'] and build['linker_sha256']==profile['toolchain']['linker']['sha256']
         and build['stack_inspector_sha256']==INSPECTOR['sha256'],'actual compiler/linker/inspector identities')
    views=[];objects=[];sources=[];imported=0
    for (entry,source,parsed),compiled,process in zip(units,build['units'],build['processes'][:64]):
        name=entry['name'];cold_need(process['name']==name,'original ordered compiler process')
        obj=c.read('native/result/cold/'+name+'.o')
        cold_need(c.read('native/result/cold/'+name+'.hepta')==source,'whole original cold unit source')
        cold_need(compiled==dict(name=name,source_sha256=cold_pin(source)['sha256'],object_sha256=cold_pin(obj)['sha256'],object_bytes=len(obj),
             functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'],compiler_exit=0,compiler_stderr_bytes=0),'entire original compiler product record')
        cold_need(cold_pin(source)=={'bytes':process['input_bytes'],'sha256':process['input_sha256']}
             and cold_pin(obj)=={'bytes':process['stdout_bytes'],'sha256':process['stdout_sha256']}
             and c.read('native/result/cold/'+name+'.stderr')==b'','whole compiler input/output/empty stderr')
        cold_need(64<=len(obj)<=V.LIMITS['object_bytes'] and obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',obj,16)==(1,62),'complete bounded original ELF object')
        views.append(V.inspect(source,obj));objects.append(obj);sources.append(source)
        imported+=sum(target.decode() in set(parsed['imports']) for target in V.CALL.findall(source))
    cold_need(imported==26562,'all imported source calls')
    for p in build['processes']:
        cold_need(p['started'] is True and type(p['exit_code']) is int and p['exit_code']==0 and p['stdout_EOF'] is True and p['stderr_EOF'] is True
             and p['stderr_bytes']==0 and p['stderr_sha256']==cold_pin(b'')['sha256'] and not p.get('timed_out'),'every actual original65 clean terminal')
    budget=V.longest(views);stack={k:v for k,v in budget.items() if k!='per_function_path_bytes'}
    cold_need(stack==build['stack'] and stack['maximum_path_bytes']<=V.LIMITS['stack_path_bytes']
         and stack['required_stack_bytes']<=V.LIMITS['stack_bytes'] and stack['reserved_helper_and_startup_bytes']==4096,'all original decoded stack limits')
    link=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(o))+o for o in objects)
    image=c.read('native/result/cold/heptatorch',NATIVE);lp=build['processes'][-1]
    cold_need(lp['name']=='link' and len(link)<=V.LIMITS['link_bytes'] and c.read('native/result/cold/link.request.bin')==link
         and cold_pin(link)=={'bytes':lp['input_bytes'],'sha256':lp['input_sha256']} and cold_pin(image)=={'bytes':lp['stdout_bytes'],'sha256':lp['stdout_sha256']}
         and c.read('native/result/cold/link.stderr')==b'','entire original link request, output and stderr')
    cold_need(image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',image,16)==(2,62) and build['native_basename']=='heptatorch'
         and build['native_bytes']==len(image) and build['native_sha256']==cold_pin(image)['sha256'] and build['link_exit']==0,'whole actual native image record')
    machine=c.document('machine/result/REPORT.json')
    cold_need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['error'] is None
         and ident(machine['actual_ci65_report'])==cold_pin(c.read('native/result/REPORT.json')),'actual independent complete machine64 record')
    proofraw=zlib.decompress(c.read('machine/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib',machine['complete_machine_proof']['compressed']))
    cold_need(cold_pin(proofraw)==machine['complete_machine_proof']['decoded'],'whole original machine proof inverse')
    proof=V.strict_json(proofraw)
    cold_need(proof['complete_stack']==budget and proof['original_processes']==build['processes']
         and [r['decoded'] for r in proof['units']]==views and proof['runtime_observed_children']==children,'every actual machine unit/stack/process independently recomputed')
    outer=c.document('native/REPORT.json');child=c.document('native/CHILD.json');limits=c.document('native/OBSERVED_LIMITS.json')
    cold_need(outer['native_result']==report and outer['limits']==limits and outer['all_watched_inputs_unchanged'] is True,'actual original outer origin and limits')
    cold_need(limits['aggregate_memory_max_bytes']==4294967296 and limits['runtime_max_seconds']==600
         and limits['service_CPU_quota'] is None and limits['nice']==0 and limits['properties']['KillMode']=='control-group'
         and limits['properties']['MemoryMax']=='4294967296' and all(x['quota']=='max' for x in limits['ancestor_CPU_limits']),'real original aggregate cgroup memory, timeout and CPU policy')
    cold_need(child['exit_code']==0 and child['stdout_EOF'] is True and child['stderr_EOF'] is True and child['child_reaped'] is True
         and child['all_child_processes_terminated'] is True and not child['child_cgroups'],'whole actual outer child EOF and no descendants')
    for channel in ('stdout','stderr'): c.read('native/child.'+channel,child[channel])
    cold_need(child['stderr']['bytes']==0,'original outer empty stderr')
    parent=c.read('toolchain/build/sources/parent-linker.hepta',PARENT_LINKER)
    candidate=c.read('toolchain/build/sources/candidate-linker.hepta',LINKER_SOURCE)
    c.read('toolchain/build/sources/page_stack_source.py',PAGE_SOURCE)
    full_machine=reconstruct(V,page,parent,candidate,[e for e,_,_ in units],objects,sources,views,image)
    cold_need(full_machine['stack']==budget,'whole current machine reconstruction shares exact original stack result')
    facts={'run_id':c.spec['run_id'],'archive':ident(c.spec),'whole_archive_members':c.spec['members'],
           'whole_archive_logical_bytes':c.logical_bytes,'all_original_archive_CRCs':True,'physical_sources':110,
           'source':cold_pin(aggregate),'native':cold_pin(image),'source_summary':shape,'build':cold_pin(c.read('native/result/cold/build.json')),
           'source_inputs':expected,'toolchain':profile['toolchain'],'objects':64,'processes':build['processes'],
           'observed_children':children,'stack':stack,'link_request':cold_pin(link),'complete_machine':full_machine,
           'outer_resource_observation':limits,'outer_child':child,'all_read_members':dict(c.reads)}
    return {'facts':facts,'source_files':files,'objects':objects,'link':link,'native':image,'aggregate':aggregate}

def verify_pair(V,page,first_raw,second_raw):
    first=check_cold(V,page,CapturedCI(first_raw,ARCHIVES[0],V.strict_json))
    second=check_cold(V,page,CapturedCI(second_raw,ARCHIVES[1],V.strict_json))
    for key in ('source_files','objects','link','native','aggregate'):
        cold_need(first[key]==second[key],'both independently cold original products whole-byte equal: '+key)
    cold_need(first['facts']['run_id']!=second['facts']['run_id'],'two independent original CI executions')
    report={'schema':'heptatorch.current110.scalartype.complete-cold-pair.v1','status':'PASS_COMPLETE_CURRENT110_INDEPENDENT_COLD_PAIR',
            'source':cold_pin(first['aggregate']),'native':NATIVE,'current_functions':4470,'physical_sources':110,
            'cold_builds':[first['facts'],second['facts']],'original14_limits':V.LIMITS,
            'all64_objects_whole_bytes_equal':True,'whole_link_requests_equal':True,'whole_native_images_equal':True,
            'all_image_bytes_independently_reconstructed_twice':True,'all_original65_process_records_verified_twice':True,
            'full_contract_qualified':False,'full_SOURCE_admission':False,'whole_pytorch_rewrite_complete':False}
    return report, first


# Complete source-owned component boundary.

"""Derive a source-level Image16 session linker with a proved page-sized stack.

The original linker still checks every ABI, object, machine call and stack path.
Only its header emitter and the caller's handling of that emitter's refusal
change.  This module performs no compilation, linking, native execution or I/O.
"""
import hashlib
import re

ORIGINAL = {"bytes": 307129, "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
PAGE = 4096
MAXIMUM_STACK = 8388608
RESERVE = 4096
MAXIMUM_PATH = 8384512
PATCH_FIELDS = (
    (248, 4, 8396800, "stack_mapping_bytes"),
    (305, 4, 8396800, "stack_mapping_bytes"),
    (317, 4, 8388608, "usable_stack_bytes"),
    (353, 4, 8392704, "stack_top_offset"),
)


def page_need(ok, message):
    if not ok:
        raise AssertionError(message)


def page_pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


HEADER_BEFORE = b'''  v560:u64 = const() {"value":372}
  v561:u64 = call(v1,v35) {"function":"f13"}
  v562:u64 = int.add.wrap(v561,v38)
  v563:u64 = call(v0,v560,v562) {"function":"f15"}
  ret(v2)
end
'''

HEADER_AFTER = b'''  v560:u64 = const() {"value":372}
  v561:u64 = call(v1,v35) {"function":"f13"}
  page_stack_path_limit:u64 = const() {"value":8384512}
  page_stack_path_ok:bool = compare.le(v561,page_stack_path_limit)
  branch page_stack_path_ok page_stack_layout(v0,v561) page_stack_refuse()
block page_stack_layout(page_stack_out:mutbuf,page_stack_path:u64)
  page_stack_page:u64 = const() {"value":4096}
  page_stack_page_minus_one:u64 = const() {"value":4095}
  page_stack_page_mask:u64 = const() {"value":18446744073709547520}
  page_stack_limit:u64 = const() {"value":8388608}
  page_stack_required:u64 = int.add.wrap(page_stack_path,page_stack_page)
  page_stack_round_input:u64 = int.add.wrap(page_stack_required,page_stack_page_minus_one)
  page_stack_usable:u64 = bit.and(page_stack_round_input,page_stack_page_mask)
  page_stack_covers:bool = compare.ge(page_stack_usable,page_stack_required)
  page_stack_within:bool = compare.le(page_stack_usable,page_stack_limit)
  page_stack_valid:bool = bool.and(page_stack_covers,page_stack_within)
  branch page_stack_valid page_stack_emit(page_stack_out,page_stack_required,page_stack_usable) page_stack_refuse()
block page_stack_emit(page_stack_output:mutbuf,page_stack_exact:u64,page_stack_rounded:u64)
  page_stack_guard:u64 = const() {"value":4096}
  page_stack_guards:u64 = const() {"value":8192}
  page_stack_map:u64 = int.add.wrap(page_stack_rounded,page_stack_guards)
  page_stack_top:u64 = int.add.wrap(page_stack_rounded,page_stack_guard)
  page_stack_budget_at:u64 = const() {"value":372}
  page_stack_budget_write:u64 = call(page_stack_output,page_stack_budget_at,page_stack_exact) {"function":"f15"}
  page_stack_word:u64 = const() {"value":4}
  page_stack_mmap_at:u64 = const() {"value":248}
  page_stack_mmap_write:u64 = call(page_stack_output,page_stack_mmap_at,page_stack_map,page_stack_word) {"function":"f14"}
  page_stack_saved_length_at:u64 = const() {"value":305}
  page_stack_saved_length_write:u64 = call(page_stack_output,page_stack_saved_length_at,page_stack_map,page_stack_word) {"function":"f14"}
  page_stack_mprotect_at:u64 = const() {"value":317}
  page_stack_mprotect_write:u64 = call(page_stack_output,page_stack_mprotect_at,page_stack_rounded,page_stack_word) {"function":"f14"}
  page_stack_top_at:u64 = const() {"value":353}
  page_stack_top_write:u64 = call(page_stack_output,page_stack_top_at,page_stack_top,page_stack_word) {"function":"f14"}
  page_stack_success:u64 = const() {"value":0}
  ret(page_stack_success)
block page_stack_refuse()
  page_stack_failure:u64 = const() {"value":1}
  ret(page_stack_failure)
end
'''

CALLER_BEFORE = b'''  v589:u64 = call(v573,v574) {"function":"f6"}
  jump b57(v572,v573,v574,v578,v585)
block b57'''

CALLER_AFTER = b'''  v589:u64 = call(v573,v574) {"function":"f6"}
  page_stack_header_refused:bool = compare.ne(v589,v585)
  branch page_stack_header_refused page_stack_header_error() b57(v572,v573,v574,v578,v585)
block page_stack_header_error()
  page_stack_header_error_word:u64 = const() {"value":4294967295}
  page_stack_header_error_u32:u32 = int.cast(page_stack_header_error_word) {"mode":"wrap"}
  ret(page_stack_header_error_u32)
block b57'''


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    found = {m[1].decode(): m[0] for m in matches}
    page_need(len(found) == len(matches) == 44, "complete original44 linker functions")
    page_need(list(found) == ["f" + str(i) for i in range(44)], "exact original function order")
    page_need(raw[:matches[0].start()] == b"hia-asm.v1 hepta.hia.program.v8 cpu_generator_entropy_linker\nexports(f0)\n",
         "complete original exported entry header")
    page_need(all(not raw[a.end():b.start()] for a, b in zip(matches, matches[1:])), "no unparsed between functions")
    page_need(not raw[matches[-1].end():], "no unparsed final bytes")
    return found


def derive(original):
    page_need(page_pin(original) == ORIGINAL, "complete fixed Image16 linker source")
    before = functions(original)
    result = original
    edits = []
    for name, old, new, purpose in (
        ("f6", HEADER_BEFORE, HEADER_AFTER, "page-round native-checked whole-path bound; preserve all guards and cleanup"),
        ("f0", CALLER_BEFORE, CALLER_AFTER, "propagate header refusal through the original u32 linker rejection"),
    ):
        body = functions(result)[name]
        page_need(body.count(old) == 1 and result.count(old) == 1 and new not in result,
             "one exact source edit: " + name)
        next_value = result.replace(old, new, 1)
        edits.append({"function": name, "purpose": purpose, "before": page_pin(result), "after": page_pin(next_value),
                      "old_utf8": old.decode(), "new_utf8": new.decode()})
        result = next_value
    after = functions(result)
    page_need([name for name in before if before[name] != after[name]] == ["f0", "f6"],
         "only header emitter and its caller change")
    recovered = result
    for row in reversed(edits):
        old, new = row["old_utf8"].encode(), row["new_utf8"].encode()
        page_need(page_pin(recovered) == row["after"] and recovered.count(new) == 1, "exact inverse source endpoint")
        recovered = recovered.replace(new, old, 1)
        page_need(page_pin(recovered) == row["before"], "exact inverse whole source")
    page_need(recovered == original, "whole original linker source restored")
    abi = lambda body: body.split(b"\n", 1)[0]
    page_need(all(abi(before[n]) == abi(after[n]) for n in before), "all44 complete function ABI headers unchanged")
    return result, {
        "schema": "r54.image16.proved-page-stack.source-relation.v1",
        "original": dict(page_pin(original), whole_utf8=original.decode()),
        "candidate": dict(page_pin(result), whole_utf8=result.decode()),
        "changes": edits,
        "complete_original_whole_source_inverse": True,
        "functions": [{"name": n, "before": page_pin(before[n]), "after": page_pin(after[n]),
                       "changed": before[n] != after[n], "abi_unchanged": True} for n in before],
        "unchanged_complete_functions": 42,
        "maximum_stack_bytes": MAXIMUM_STACK,
        "maximum_path_bytes": MAXIMUM_PATH,
        "reserve_bytes": RESERVE,
        "guard_bytes_each": PAGE,
        "output_immediates": [{"offset": o, "width": w, "original": v, "derived": k} for o, w, v, k in PATCH_FIELDS],
        "source_not_binary_patch": True,
        "compiler_changed": False,
        "original_linker_object_ABI_DAG_machine_call_and_stack_admission_unchanged": True,
        "native_tool_rebuilt": False,
        "application_native_built": False,
        "numerical_qualification": None,
        "SOURCE_qualification": None,
    }

def duration_seconds(value):
    units = {"us": Decimal("0.000001"), "ms": Decimal("0.001"), "s": Decimal(1),
             "min": Decimal(60), "h": Decimal(3600), "d": Decimal(86400)}
    position, total = 0, Decimal(0)
    for match in re.finditer(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", value):
        need(not value[position:match.start()].strip(), "unsupported systemd duration")
        total += Decimal(match[1]) * units[match[2]]
        position = match.end()
    need(position and not value[position:].strip(), "incomplete systemd duration")
    return total

CURRENT110_ACTUAL = {
  "archive": {
    "bytes": 34318526,
    "sha256": "377897e1cf03ef3c526b24e27a3a95558a8a198893057547788d1e9082708318"
  },
  "artifact_id": 18319448807,
  "attempt": "1",
  "capture_prefix": "heptatorch-current110-scalartype-52939468252-1",
  "control_count": 72,
  "execution": {
    "bytes": 3001797,
    "sha256": "ac34dcb1ef4bf9913bc8221b916ba294f04fa546264c812873cbe67f9a69e9b1"
  },
  "execution_group": "runner",
  "execution_owner": "runner",
  "head": "678cc0012729111dfd42278304b4b1a4f1b8e88c",
  "job_id": 163901753800,
  "logical_bytes": 85898644,
  "members": 336,
  "outer_report": {
    "bytes": 960,
    "sha256": "37800cbd43da87b34164e185bb8f8e7d1a92d2e5f7e9d8d91f11e04073097f74"
  },
  "output_root": "/home/runner/work/_temp/heptatorch-current110-scalartype-52939468252-1",
  "python": "/usr/bin/python3",
  "qualification_manifest": {
    "bytes": 18762,
    "sha256": "403a5891535c1ba9eec8bce913876e5f1d6afb08f2c8c2b0eff6a621786c27ca"
  },
  "repository_root": "/home/runner/work/HeptaTorch/HeptaTorch",
  "request": {
    "bytes": 31361,
    "sha256": "b264d1e674c8f7bd454919ae5c35d341b47efc3654a75282d66bd40d9da9cb4e"
  },
  "run_id": "52939468252",
  "source_inputs": {
    "bytes": 26820,
    "sha256": "49cac73112d54c00959db72fa1d94b5b49c352654acc65927f2ed392d4213388"
  }
}
Q_LOCK = dict(Q_LOCK, native_root='/home/runner/work/_temp/heptatorch-current110-scalartype-52939468252-1/prepared/native-observation', native_report=CURRENT110_ACTUAL["execution"], native_source='/home/runner/work/_temp/heptatorch-current110-scalartype-52939468252-1/prepared/observer', native_config={'admission': '/home/runner/work/HeptaTorch/HeptaTorch/tools/current_runtime/current110_scalartype_v1/ADMISSION.py', 'admission_pin': {'bytes': 3929, 'sha256': '2d08c5dd5209e52862c1cf52f17c24317d9d4b415f046839773c69797ce020b4'}, 'functions': 4470, 'native': {'bytes': 16756736, 'sha256': '8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}, 'owner_root': '/home/runner/work/_temp/heptatorch-current110-scalartype-52939468252-1/prepared/original-assets/repository/tests/f64_rankn_fill_cross40_v4', 'paired': '/home/runner/work/_temp/heptatorch-current110-scalartype-52939468252-1/prepared/paired', 'schema': 'heptatorch.current110.scalartype.actual-native-config.v1', 'source': {'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}, 'source_index': {'bytes': 2285, 'sha256': 'a63ff76b1b28ab9179c8e3d8f7f2b2a11e554c6eb483a51b64335757c8fb4c9e'}})
LOCKS = dict(LOCKS, source={'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}, native=NATIVE, execution=CURRENT110_ACTUAL["execution"])

# This source fragment is installed only after CURRENT110_ACTUAL is frozen
# from a successful complete actual CI artifact. It is never a registry entry
# by itself. All functions below consume immutable Snapshot bytes only.
import base64
from decimal import Decimal

PROFILE_NAME = "current110-scalartype"
CURRENT110_ROLES = frozenset(("native_image", "build", "build_second", "execution", "reference", "readback"))
CURRENT110_COLD_PROOF = {"bytes": 41945143, "sha256": "55ee71f0b0a15fa680ce0cdca8c4086e7c9937773c82bc8590ab20bfd7cafab9"}
CURRENT110_ORIGINAL_ASSETS = {"bytes": 429745, "sha256": "9eb341a306fb9331349d7be8a6d561221ff1711bf51ecbaed16ee0674b11ea04"}
CURRENT110_ASSET_INDEX = {"bytes": 15694, "sha256": "e65191f899fac723bfa4823da27a331ed5b1e397374345b09942ee0eb98301d5"}


def current110_original_backend_api():
    return SimpleNamespace(LIMITS=LIMITS, CALL=CALL, check_sources=check_sources,
                           parse_elf=parse_elf, inspect=inspect, prefix=prefix,
                           stack_paths=stack_paths, longest=longest, strict_json=strict_json)


def current110_capture(raw):
    fixed = CURRENT110_ACTUAL
    need(type(raw) is bytes and pin(raw) == fixed["archive"], "complete frozen actual current110 observation archive")
    archive = zipfile.ZipFile(io.BytesIO(raw))
    infos = archive.infolist()
    need(len(infos) == fixed["members"] and len({i.filename for i in infos}) == len(infos),
         "all and only complete actual observation members")
    need(sum(i.file_size for i in infos) == fixed["logical_bytes"] <= 512 * 1024 * 1024,
         "complete bounded actual observation expansion")
    files, consumed = {}, {}
    prefix = fixed["capture_prefix"] + "/"
    for info in infos:
        name = info.filename
        path = PurePosixPath(name)
        need(not path.is_absolute() and str(path) == name and ".." not in path.parts
             and "\\" not in name and not info.is_dir() and not info.flag_bits & 1
             and stat.S_ISREG(info.external_attr >> 16) and 0 <= info.file_size <= 128 * 1024 * 1024,
             "ordinary complete actual CI member")
        member = archive.read(info)
        consumed[name] = pin(member)
        if name.startswith(prefix):
            physical = fixed["output_root"] + "/" + name[len(prefix):]
            need(physical not in files, "one exact recorded observation path")
            files[physical] = (member, stat.S_IMODE(info.external_attr >> 16))
    need(archive.testzip() is None, "every original actual observation CRC")
    archive.close()
    bundle = Bundle([SimpleNamespace(files=files)])
    source = strict_json(bundle.read(fixed["output_root"] + "/SOURCE_INPUTS.json", fixed["source_inputs"]))
    need(source["head"] == fixed["head"] and len(source["files"]) == fixed["control_count"],
         "complete original committed CI control census")
    control_prefix = "tools/current_runtime/current110_scalartype_v1/"
    names = set()
    for row in source["files"]:
        name = row["commit_path"]
        need(name.startswith(control_prefix) and name not in names
             and row["path"] == fixed["repository_root"] + "/" + name,
             "exact immutable commit role and actual original source path")
        names.add(name)
        capture = fixed["output_root"] + "/committed-controls/" + name[len(control_prefix):]
        member = bundle.read(capture, row)
        need(row["path"] not in bundle.files, "committed source alias is a distinct original path")
        bundle.files[row["path"]] = (member, bundle.files[capture][1])
    return bundle, {"whole_archive": pin(raw), "members": consumed,
                    "source_inputs": fixed["source_inputs"], "original_physical_paths_not_rewritten": True}


def current110_canonical_source(snapshot, current):
    root = "source82/tools/current_runtime/source/"
    before = current["source_files"][root + "manifest.json"]
    manifest = strict_json(before)
    need(json_bytes(manifest) == before and "expected_native_sha256" not in manifest
         and len(manifest["units"]) == len(current["objects"]) == 64
         and all("expected_object_sha256" not in row for row in manifest["units"]),
         "entire original physical canonical64 manifest without inherited product metadata")
    manifest["expected_native_sha256"] = NATIVE["sha256"]
    for row, obj in zip(manifest["units"], current["objects"]):
        row["expected_object_sha256"] = sha(obj)
    after = json_bytes(manifest)
    expected = {MANIFEST: after}
    for row in [manifest["runtime"]] + manifest["units"]:
        member = current["source_files"][root + row["path"]]
        need(sha(member) == row["sha256"], "every complete original canonical source member")
        expected["tools/current_runtime/source/" + row["path"]] = member
    need(len(expected) == 66 and dict(snapshot.source_files) == expected,
         "all66 current manifest/runtime/unit bytes equal the actual two cold builds")
    need(pin(after) == CURRENT110_ACTUAL["qualification_manifest"]
         and snapshot.runtime_manifest_sha256 == sha(after)
         and snapshot.native_sha256 == NATIVE["sha256"]
         and snapshot.files["native_image"] == current["native"],
         "exact source-owned current110 source/image profile")
    restored = strict_json(after)
    del restored["expected_native_sha256"]
    for row in restored["units"]:
        del row["expected_object_sha256"]
    need(json_bytes(restored) == before, "whole physical manifest metadata inverse")
    return {"before": {**pin(before), "utf8": before.decode()},
            "after": {**pin(after), "utf8": after.decode()},
            "all65_HIA_source_members_unchanged": True,
            "only_actual_native_and64_actual_object_metadata_added": True}


def current110_observer_sources(bundle, request, current):
    controls = CURRENT110_ACTUAL["repository_root"] + "/tools/current_runtime/current110_scalartype_v1"
    index = strict_json(bundle.read(controls + "/ORIGINAL_ASSETS.json", CURRENT110_ASSET_INDEX))
    capsule = base64.b64decode(bundle.read(controls + "/ORIGINAL_ASSETS.zip.b64").strip(), validate=True)
    need(pin(capsule) == CURRENT110_ORIGINAL_ASSETS and index["zip"] == CURRENT110_ORIGINAL_ASSETS,
         "complete unchanged original75 observer/Owner/controller source capsule")
    asset_root = str(PurePosixPath(request["original_observer"]).parent)
    expected = {row["name"] for row in index["members"]}
    need(len(index["members"]) == len(expected) == 75, "all original75 source dependencies")
    with zipfile.ZipFile(io.BytesIO(capsule)) as archive:
        need(set(archive.namelist()) == expected and len(archive.infolist()) == 75,
             "closed original source capsule population")
        for row in index["members"]:
            raw = archive.read(row["name"])
            need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
                 and bundle.read(asset_root + "/" + row["name"], row) == raw,
                 "every complete actual original source equals the frozen original capsule")
        need(archive.testzip() is None, "all original source capsule CRCs")
    actual = {name[len(asset_root) + 1:] for name in bundle.files if name.startswith(asset_root + "/")}
    need(actual == expected, "all and only actual original75 source files")
    old_root, new_root = request["original_observer"], request["observer"]
    old_index_raw = bundle.read(old_root + "/source-index.json")
    new_index_raw = bundle.read(new_root + "/source-index.json", request["config"]["source_index"])
    old_index, new_index = strict_json(old_index_raw), strict_json(new_index_raw)
    need(old_index["schema"] == new_index["schema"] and set(old_index["files"]) == set(new_index["files"]),
         "complete unchanged observer file population")
    need([name for name in old_index["files"] if old_index["files"][name] != new_index["files"][name]]
         == ["basis-entry-contracts.json"], "only whole entry-binding metadata changes")
    for name, wanted in new_index["files"].items():
        raw = bundle.read(new_root + "/" + name, wanted)
        original = bundle.read(old_root + "/" + name, old_index["files"][name])
        if name != "basis-entry-contracts.json":
            need(raw == original, "whole original observer implementation unchanged")
    need({name[len(new_root) + 1:] for name in bundle.files if name.startswith(new_root + "/")}
         == set(new_index["files"]) | {"source-index.json"}, "closed complete actual observer package")
    old = strict_json(bundle.read(old_root + "/basis-entry-contracts.json"))
    new = strict_json(bundle.read(new_root + "/basis-entry-contracts.json"))
    functions_ = {m[1]: m[0] for m in re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", current["aggregate"].decode(), re.M)}
    need(len(functions_) == 4470 and len(old) == len(new) == 17 and set(old) == set(new),
         "all4470 source functions and original17 whole entry contracts")
    need(all(functions_[name] == body for name, body in new.items())
         and [name for name in old if old[name] != new[name]] == ["command_argument"],
         "current full source entry binding and all16 unchanged complete bodies")
    before, after = old["command_argument"], new["command_argument"]
    need(pin(before.encode()) == {"bytes": 1678, "sha256": "8c78eeec5f8051d6036daa13e485b8bdb20941c891a7204224af12b3332ee8f6"}
         and pin(after.encode()) == {"bytes": 2680, "sha256": "624f6c01ed1a46f984f81ae4644ebf37218163136e1453086e42bb1b75022341"},
         "exact whole old/current argument function bodies")
    first, tail = before.split("\n", 1)
    at = after.index("block start(")
    need(after[at:] == tail and first + "\n" + after[at:] == before,
         "complete original argument body and every original refusal retained")
    inverse = strict_json(bundle.read(request["observer_inverse"]))
    need(inverse["original_observer_implementation_unchanged"] is True
         and inverse["original_owner25_unchanged"] is True and len(inverse["rows"]) == 2,
         "actual complete original observer binding relation")
    for row in inverse["rows"]:
        for side, root in (("before", old_root), ("after", new_root)):
            raw = row[side]["utf8"].encode()
            need(pin(raw) == {k: row[side][k] for k in ("bytes", "sha256")}
                 and bundle.read(root + "/" + row["relative"]) == raw,
                 "whole recorded observer metadata inverse")
    need([row["relative"] for row in inverse["rows"]] == ["basis-entry-contracts.json", "source-index.json"],
         "all and only original two data bindings changed")
    return {"original_source_files": 75, "source_functions": 4470, "entry_functions": 17,
            "unchanged_entry_functions": 16, "before_argument": pin(before.encode()),
            "after_argument": pin(after.encode()), "whole_original_argument_tail": pin(tail.encode()),
            "original_refusals_removed": 0}


def current110_actual_admission(bundle, request, pair_report, current):
    config = request["config"]
    paired = config["paired"]
    profile_path = paired + "/PAIR_PROFILE.json"
    paired_profile = strict_json(bundle.read(profile_path))
    need(paired_profile["schema"] == "heptatorch.current110.scalartype.paired-original-ci.v1"
         and paired_profile["paired"] == paired and paired_profile["source"] == pin(current["aggregate"])
         and paired_profile["native"] == NATIVE and paired_profile["functions"] == 4470,
         "entire actual paired observation binding")
    need(pin(encode(pair_report)) == CURRENT110_COLD_PROOF, "entire independently recomputed two-cold proof")
    controls = str(PurePosixPath(config["admission"]).parent)
    inputs = {}
    for name, wanted in (
        ("ORIGINAL_R53_VERIFIER.py", {"bytes": 116572, "sha256": "9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6"}),
        ("CURRENT110_COLD_PAIR.py", {"bytes": 23107, "sha256": "0b9351277918e5cd685877dcd61b940d5eb1a03e70c1e5dee3ed30af50207256"}),
        ("PAGE_STACK_SOURCE.py", PAGE_SOURCE)):
        path = controls + "/" + name
        inputs[path] = pin(bundle.read(path, wanted))
    inputs[profile_path] = pin(bundle.read(profile_path))
    need(len(paired_profile["archives"]) == 2, "both original independent complete cold artifacts")
    for row, wanted in zip(paired_profile["archives"], ARCHIVES):
        need(row["run_id"] == wanted["run_id"] and row["artifact_id"] == wanted["artifact_id"]
             and {k: row[k] for k in ("bytes", "sha256")} == ident(wanted), "exact original paired archive identity")
        inputs[row["path"]] = pin(bundle.read(row["path"], wanted))
    for path, raw in ((paired + "/composed/aggregate.hepta", current["aggregate"]),
                      (paired + "/native-first/heptatorch", current["native"])):
        need(bundle.read(path) == raw, "entire physically observed source/native equals both cold products")
        inputs[path] = pin(raw)
    replay = strict_json(bundle.read(CURRENT110_ACTUAL["output_root"] + "/stage/complete-readback/REPORT.json"))
    observed = replay["cold_pair"]
    versions = observed["input_versions"]
    need(set(versions) == set(inputs) and len(inputs) == 8, "all eight actual complete physical admission inputs")
    for name, version_ in versions.items():
        need(type(version_) is list and len(version_) == 7 and all(type(x) is int for x in version_)
             and stat.S_ISREG(version_[2]) and version_[3] == 1 and version_[4] == inputs[name]["bytes"],
             "retained actual seven-field physical version without rewriting provenance")
    result = {"source": pin(current["aggregate"]), "native": NATIVE, "inputs": inputs,
              "input_versions": versions, "report": CURRENT110_COLD_PROOF, "cold_builds": 2,
              "objects_per_build": 64, "processes_per_build": 65, "functions": 4470,
              "original14_limits": LIMITS, "every_image_byte_reconstructed_twice": True,
              "full_contract_qualified": False}
    need(result == observed, "complete actual physical admission independently reconstructed")
    return result


def current110_actual_resources(bundle, request):
    fixed = CURRENT110_ACTUAL
    root = fixed["output_root"]
    outer = strict_json(bundle.read(root + "/REPORT.json", fixed["outer_report"]))
    stage_raw = bundle.read(root + "/stage/REPORT.json", outer["actual_stage"])
    stage = strict_json(stage_raw)
    launch = strict_json(bundle.read(root + "/LAUNCH_REQUEST.json"))
    need(outer["head"] == launch["head"] == fixed["head"]
         and outer["run_id"] == launch["run_id"] == fixed["run_id"]
         and outer["attempt"] == launch["attempt"] == fixed["attempt"]
         and outer["status"] == "PASS_COMPLETE_CURRENT110_SCALARTYPE_CI"
         and outer["exit_code"] == 0 and outer["failure"] is None,
         "exact actual CI origin and clean outer terminal")
    need(stage["status"] == outer["stage_status"] == "PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER"
         and stage["error"] is None and stage["execution_origin"] == "new-independent-CI-execution"
         and stage["historical_H_job_completion_claimed"] is False
         and stage["native_executed"] is True and stage["new_reference_execution"] is False,
         "complete newly observed native stage and unchanged original reference origin")
    need((stage["functions"], stage["matrix_observations"], stage["frames"], stage["Owner_endpoints"], stage["reference_records"])
         == (4470, 4608, 4961, 9922, 16554), "every original complete native/reference/Owner denominator")
    need(launch["child_seconds"] == 1500 and launch["outer_seconds"] == 1800
         and launch["memory_max_bytes"] == 4294967296 and launch["nice"] == 19
         and launch["cpu_quota"] is None, "all original exact requested resources")
    for channel in ("stdout", "stderr"):
        bundle.read(root + "/launcher." + channel, outer["launcher_" + channel])
    need(outer["launcher_stderr"]["bytes"] == 0, "complete clean service launcher stderr")
    limits = strict_json(bundle.read(root + "/stage/OBSERVED_LIMITS.json"))
    need(limits == stage["original_resource_observation"], "entire actual resource observation retained")
    service = "heptatorch-current110-scalartype-" + fixed["run_id"] + "-" + fixed["attempt"]
    need(limits["service"] == service and limits["aggregate_memory_max_bytes"] == 4294967296
         and limits["runtime_max_seconds"] == 1800 and limits["nice"] == 19
         and limits["service_CPU_quota"] is None, "actual original aggregate4GiB/1800s/nice19 policy")
    names = ("MemoryMax", "RuntimeMaxUSec", "Nice", "KillMode", "User", "ControlGroup", "ExecMainPID", "CPUQuotaPerSecUSec")
    properties = {}
    for line in limits["systemctl_stdout"].splitlines():
        key, value = line.split("=", 1)
        need(key in names and key not in properties, "every original unique service property")
        properties[key] = value
    need(set(properties) == set(names) and properties == limits["properties"]
         and limits["systemctl_stderr"] == ""
         and limits["systemctl_argv"] == ["/usr/bin/systemctl", "show", service] + ["--property=" + name for name in names],
         "whole actual original service query and complete response")
    groups = [line[3:] for line in limits["cgroup_membership"].splitlines() if line.startswith("0::")]
    need(groups == [limits["cgroup"]], "one actual original unified cgroup")
    relative = PurePosixPath(groups[0])
    need(relative.is_absolute() and str(relative) == groups[0] and ".." not in relative.parts,
         "canonical original cgroup path")
    need(properties["MemoryMax"] == "4294967296" and properties["Nice"] == "19"
         and duration_seconds(properties["RuntimeMaxUSec"]) == 1800
         and properties["KillMode"] == "control-group" and properties["ControlGroup"] == groups[0]
         and properties["ExecMainPID"].isdecimal() and int(properties["ExecMainPID"]) > 0
         and properties["CPUQuotaPerSecUSec"] == "infinity", "every original service resource predicate")
    cgroup = PurePosixPath("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    cpu_limits = limits["ancestor_CPU_limits"]
    need(cpu_limits and cpu_limits[0]["cgroup"] == str(cgroup) and cpu_limits[0]["quota"] == "max",
         "actual stage imposes no CPU quota")
    seen = set()
    ancestors = [str(p) for p in (cgroup, *cgroup.parents) if p == PurePosixPath("/sys/fs/cgroup") or PurePosixPath("/sys/fs/cgroup") in p.parents]
    positions = []
    for row in cpu_limits:
        quota, period = row["cpu_max"].split()
        need((quota == "max" or quota.isdecimal()) and period.isdecimal() and int(period) > 0
             and row["quota"] == quota and row["period"] == int(period)
             and row["cgroup"] in ancestors and row["cgroup"] not in seen,
             "whole original actual ancestor CPU observation")
        seen.add(row["cgroup"]);positions.append(ancestors.index(row["cgroup"]))
    need(positions == sorted(positions), "original ancestor traversal order")
    events = {}
    for line in stage["memory_events_after"].splitlines():
        key, value = line.split()
        need(key not in events and value.isdecimal(), "whole actual memory event record")
        events[key] = int(value)
    need(events.get("oom", 0) == events.get("oom_kill", 0) == 0, "no actual complete-stage memory exhaustion")
    controls = fixed["repository_root"] + "/tools/current_runtime/current110_scalartype_v1"
    command = [fixed["python"], "-I", "-S", "-B", controls + "/RUN_CI_SCALARTYPE.py", "stage",
               "--prepared", root + "/prepared", "--output", root + "/stage", "--service", service]
    expected = ["/usr/bin/sudo", "-n", "/usr/bin/systemd-run", "--quiet", "--wait", "--pipe", "--collect", "--service-type=exec", "--unit=" + service,
                "--property=User=" + fixed["execution_owner"], "--property=Group=" + fixed["execution_group"],
                "--property=WorkingDirectory=" + fixed["repository_root"], "--property=MemoryMax=4294967296",
                "--property=MemoryAccounting=yes", "--property=RuntimeMaxSec=1800s", "--property=TimeoutStopSec=5s",
                "--property=KillMode=control-group", "--property=Nice=19", "--property=LimitCPU=infinity",
                "--setenv=PATH=/usr/bin:/bin", "--setenv=LC_ALL=C", "--setenv=PYTHONDONTWRITEBYTECODE=1", "--", *command]
    need(launch["argv"] == expected and properties["User"] == fixed["execution_owner"],
         "entire actual systemd argv, owner, all containment properties and stage command")
    prepared = strict_json(bundle.read(root + "/prepared/PREPARED.json"))
    need(prepared["original_resources"] == {"child_seconds": 1500, "outer_seconds": 1800,
         "aggregate_memory_max_bytes": 4294967296, "nice": 19, "cpu_quota": None},
         "whole prepared original resource contract")
    controller = root + "/prepared/original-assets/puretype-native-r53-v1/STAGE_CONTROLLER.py"
    need(prepared["stage_controller"]["path"] == controller
         and pin(bundle.read(controller, prepared["stage_controller"])) ==
         {"bytes": 4016, "sha256": "12976cdf110bd06bd9da5cadd0186e69c6c69fc0068ade89c436a51193f0cd93"},
         "entire unchanged original1500 child controller")
    child_request = strict_json(bundle.read(root + "/stage/CHILD_REQUEST.json"))
    child = strict_json(bundle.read(root + "/stage/CHILD.json"))
    child_argv = [fixed["python"], "-I", "-S", "-B", controller]
    request_raw = bundle.read(root + "/prepared/NATIVE_REQUEST.json", prepared["request"])
    need(strict_json(request_raw) == request and child_request == {
        "argv": child_argv, "cwd": root + "/prepared", "stdin": pin(request_raw),
        "environment": {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"},
        "inner_seconds": 1500, "outer_seconds": 1800}, "complete actual child argv/environment/request and both original deadlines")
    need(child["argv"] == child_argv and child["exit_code"] == 0 and child["child_reaped"] is True
         and child["stdout_EOF"] is True and child["stderr_EOF"] is True
         and child["all_child_processes_terminated"] is True and child["child_cgroups"] == []
         and {int(x) for x in child["cgroup_members_after_child_exit"].split()} == {int(properties["ExecMainPID"])},
         "actual clean child EOF, reaping and complete cgroup closure")
    for channel in ("stdout", "stderr"):
        path = root + "/stage/child." + channel
        need(child[channel]["path"] == path, "original complete child stream location")
        bundle.read(path, child[channel])
    need(child["stderr"]["bytes"] == 0, "original empty child stderr")
    native_root = request["output"]
    process_request = strict_json(bundle.read(native_root + "/process/request.json"))
    native_argv = [fixed["python"], "-I", "-S", "-B", request["driver"],
                   "--config", native_root + "/config.json", "--output", native_root + "/actual"]
    need(process_request == {"argv": native_argv, "cwd": native_root, "timeout_seconds": 1500},
         "whole original actual observer invocation and1500 deadline")
    terminal = strict_json(bundle.read(native_root + "/process/terminal.json"))
    need(terminal["argv"] == native_argv and terminal["timeout_seconds"] == 1500,
         "actual original observer terminal retains exact argv and deadline")
    replay_raw = bundle.read(stage["complete_original_replay"]["path"], stage["complete_original_replay"])
    need(stage["complete_original_replay"]["path"] == root + "/stage/complete-readback/REPORT.json",
         "complete original readback report remains in its actual capture root")
    replay = strict_json(replay_raw)
    need(replay["status"] == "PASS_COMPLETE_CURRENT110_NATIVE_ORACLE_OWNER_READBACK"
         and replay["all_input_versions_and_bytes_unchanged"] is True,
         "actual complete original native/reference/Owner replay finished")
    return {"outer": pin(bundle.read(root + "/REPORT.json")), "stage": pin(stage_raw),
            "limits": limits, "launch": launch, "child": child, "original_native_terminal": terminal,
            "original1500_child_1800_outer_4GiB_nice19_verified": True,
            "historical_H_execution_reused_as_new_native_observation": False}


def check_current110_snapshot(snapshot):
    fixed = CURRENT110_ACTUAL
    need(snapshot.kind == "native" and snapshot.name in SCHEMAS,
         "only two complete source-reviewed native ScalarType declarations")
    need(set(snapshot.files) == CURRENT110_ROLES, "all and only six immutable current110 evidence roles")
    locks = {"native_image": NATIVE, "execution": fixed["execution"],
             "build": ident(ARCHIVES[0]), "build_second": ident(ARCHIVES[1]),
             "reference": LOCKS["reference"], "readback": fixed["archive"]}
    for role, wanted in locks.items():
        need(type(snapshot.files[role]) is bytes and pin(snapshot.files[role]) == wanted,
             "complete source-owned current110 role identity: " + role)
    capture, capture_proof = current110_capture(snapshot.files["readback"])
    reference = Archive(snapshot.files["reference"], LOCKS["reference"], True)
    bundle = Bundle([reference, SimpleNamespace(files=capture.files)])
    root = fixed["output_root"]
    request = strict_json(bundle.read(root + "/prepared/NATIVE_REQUEST.json", fixed["request"]))
    need(request["config"] == Q_LOCK["native_config"]
         and request["output"] == Q_LOCK["native_root"]
         and request["observer"] == Q_LOCK["native_source"]
         and request["output"] == root + "/prepared/native-observation"
         and request["observer"] == root + "/prepared/observer"
         and request["original_observer"] == root + "/prepared/original-assets/observer-r53-v1",
         "exact actual observer roots and full source-owned native configuration")
    need(snapshot.files["execution"] == bundle.read(request["output"] + "/actual/report.json", fixed["execution"]),
         "entire current execution role equals the actual captured report")
    paired = strict_json(bundle.read(request["config"]["paired"] + "/PAIR_PROFILE.json"))
    need(len(paired["archives"]) == 2, "both complete actual original cold archive records")
    replay = strict_json(bundle.read(root + "/stage/complete-readback/REPORT.json"))
    for role, row, wanted in zip(("build", "build_second"), paired["archives"], ARCHIVES):
        need(row["run_id"] == wanted["run_id"] and row["artifact_id"] == wanted["artifact_id"]
             and {k: row[k] for k in ("bytes", "sha256")} == ident(wanted), "whole fixed original two-cold acquisition")
        path = PurePosixPath(row["path"])
        need(path.is_absolute() and str(path) == row["path"] and ".." not in path.parts
             and row["path"] not in bundle.files, "one distinct exact actual cold archive input path")
        version_ = replay["cold_pair"]["input_versions"][row["path"]]
        need(len(version_) == 7 and all(type(x) is int for x in version_) and stat.S_ISREG(version_[2])
             and version_[3] == 1 and version_[4] == wanted["bytes"], "whole retained actual archive file version")
        bundle.files[row["path"]] = (snapshot.files[role], stat.S_IMODE(version_[2]))
    api = current110_original_backend_api()
    pair_report, current = verify_pair(api, SimpleNamespace(derive=derive),
                                      snapshot.files["build"], snapshot.files["build_second"])
    manifest = current110_canonical_source(snapshot, current)
    observer = current110_observer_sources(bundle, request, current)
    resource_proof = current110_actual_resources(bundle, request)
    admitted = current110_actual_admission(bundle, request, pair_report, current)
    for row in request["inputs"]:
        bundle.read(row["path"], row)
    provenance = check_reference_provenance(bundle)
    strict = check_behaviour(bundle, admitted)
    native = strict_json(snapshot.files["execution"])
    owners = check_complete_owner_replay(bundle, native)
    need(strict["matrix_cases"] == 4608 and strict["reference_calls"] == 16554
         and strict["differences"] == 0 and strict["reference_full_exception_texts"] == 1697
         and sum(row["frames"] for row in owners) == 4961
         and sum(row["Owner_endpoints"] for row in owners) == 9922,
         "entire original matrix, exception, oracle, raw frame and Owner populations")
    need(native["original_family_refusals"] == 50
         and strict["controls"] == {"repeated_semantics": 108, "protocol": 117, "framing": 12, "foreign": 4},
         "all original live-family refusals and independent protocol/framing/foreign controls")
    expected_strict = dict(replay["original_complete_behaviour"])
    actual_strict = dict(strict)
    for key in ("inputs", "complete_inputs"):
        expected_strict.pop(key)
        actual_strict.pop(key)
    need(actual_strict == expected_strict and owners == replay["original_complete_Owner_replay"]
         and provenance == replay["reference_provenance"],
         "all original semantic, exception, reference and Owner results independently recomputed")
    for name, wanted in list(bundle.reads.items()):
        need(pin(bundle.read(name)) == wanted, "complete final immutable consumed-byte reread")
    return {"schema": "heptatorch.puretype.current110.full-contract-check.v1",
            "kind": snapshot.kind, "name": snapshot.name, "native": NATIVE,
            "source": pin(current["aggregate"]), "runtime_manifest_sha256": snapshot.runtime_manifest_sha256,
            "complete_legal_native_enum_domain": [0, 47], "Undefined": 47, "NumOptions_sentinel": 48,
            "matrix_cases": 4608, "reference_calls": 16554, "exceptions_preserved": 1697,
            "native_return_and_exception_counts": strict["return_and_exception_counts"],
            "controls": strict["controls"], "original_family_refusals": 50,
            "frames": 4961, "Owner_endpoints": 9922, "provenance": provenance,
            "full_Owner_replay": owners, "cold_builds": 2, "original_objects_per_build": 64,
            "original_processes_per_build": 65, "complete_cold_pair": pair_report,
            "complete_actual_capture": capture_proof, "original_resource_observation": resource_proof,
            "whole_manifest_metadata_inverse": manifest, "complete_observer_source_relation": observer,
            "complete_original_behaviour": strict, "consumed_complete_inputs": dict(bundle.reads),
            "checked_roles": sorted(CURRENT110_ROLES), "whole_contract_predicates_verified": True,
            "default_r53_registry_modified": False, "canonical_default_runtime_promoted": False,
            "full_SOURCE_admission": False, "full_pytorch_rewrite_complete": False}


def build_specs(api):
    """Return only the two complete current110 contracts for explicit selection."""
    def verify(snapshot):
        check_current110_snapshot(snapshot)
        return api.Verdict(True, True, CURRENT110_ROLES)
    return {("native", name): api.Verifier(
        "heptatorch.puretype48-complete-native-current110.v1",
        CURRENT110_ROLES, HostPath(__file__), verify, 128 * 1024 * 1024, 256 * 1024 * 1024)
        for name in SCHEMAS}
