"""Source-owned R54 c8fd unbound candidate verifier for two complete native ScalarType contracts.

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

LOCKS=json.loads("{\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"execution\":{\"bytes\":3001806,\"sha256\":\"febcd326fd57313275ff0c49fa332691bc49ba7322e7b16e9c6a98181f0efa1a\"},\"reference\":{\"bytes\":11629329,\"sha256\":\"6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0\"},\"build\":{\"bytes\":62152629,\"sha256\":\"1ab27e41334a2cf31f04cd7e09284f8fc902343d7176e211b91d35ca986074dd\"},\"readback\":{\"bytes\":659674,\"sha256\":\"7605ddf93104865626ec1a5ded73dd563ddc1d214ec7f21e69a6639582401a2c\"}}")
Q_LOCK=json.loads("{\"native_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-r54-observation-v1\",\"native_report\":{\"bytes\":3001806,\"sha256\":\"febcd326fd57313275ff0c49fa332691bc49ba7322e7b16e9c6a98181f0efa1a\"},\"native_config\":{\"schema\":\"heptatorch.puretype4470.actual-native-config.r54-c8fd.v1\",\"source_index\":{\"bytes\":2285,\"sha256\":\"a63ff76b1b28ab9179c8e3d8f7f2b2a11e554c6eb483a51b64335757c8fb4c9e\"},\"owner_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tests/f64_rankn_fill_cross40_v4\",\"admission\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tools/current_runtime/puretype_contract_r54_c8fd_v1/admission.py\",\"admission_pin\":{\"bytes\":21666,\"sha256\":\"98b6944a89d1d58a46a8972e3137dae08a7e89b7c4ce1af42c97b67b694609d8\"},\"paired\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired\",\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"functions\":4470},\"reference_root\":\"/data/heptatorch-puretype-reference-r129-v2\",\"reference_matrix\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/native-matrix.json\",\"reference_matrix_pin\":{\"bytes\":329509,\"sha256\":\"f2b3832666124ea9ae4ecdf1cbadadad5fcbf7cea106392b79457076f50b2fe4\"},\"reference_analysis\":\"/data/heptatorch-puretype-reference-analysis-r129-v1/actual/report.json\",\"reference_analysis_pin\":{\"bytes\":5627,\"sha256\":\"2df99edebcf821660c69f5c8623274e57355e4be0d827b099c9c28336e402c78\"},\"reference_outer\":{\"bytes\":18308,\"sha256\":\"72b51588336d50c3ffbe7ff96174565bb3e0642b77192aeedd176555551073b7\"},\"native_source\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/observer-current-v1\"}")
OFFICIAL_BRIDGE=json.loads("{\"schema\":\"heptatorch.puretype-official-source-bridge.r129.v1\",\"repository\":\"pytorch/pytorch\",\"target_commit\":\"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457\",\"reference_wheel_git_version\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"reference_wheel_version\":\"2.15.0+cpu\",\"files\":[{\"path\":\"torch/headeronly/core/ScalarType.h\",\"bytes\":17843,\"sha256\":\"0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2\",\"target_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"reference_git_blob\":\"79f5e6f78f886d72144f2bb2cbff345d2fdab574\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/headeronly/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.h\",\"bytes\":9475,\"sha256\":\"0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379\",\"target_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"reference_git_blob\":\"25e90685699f6c0f7d99042bc6ace73cbc336ec7\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.h\"},{\"path\":\"c10/core/ScalarType.cpp\",\"bytes\":10416,\"sha256\":\"1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d\",\"target_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"reference_git_blob\":\"21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/ScalarType.cpp\"},{\"path\":\"aten/src/ATen/native/TypeProperties.cpp\",\"bytes\":5893,\"sha256\":\"5b37d01b4c8658e18cbcdc122db504564373ee856ca6a9b67e076cd70695ac0e\",\"target_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"reference_git_blob\":\"803c7786714db8522827fb119e68d949085b302e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TypeProperties.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TypeProperties.cpp\"},{\"path\":\"torch/csrc/utils/python_arg_parser.h\",\"bytes\":42442,\"sha256\":\"96f337ea15dca376b29dece4a8db13df4c1374a93e6d376fab7159b58fdd78d5\",\"target_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"reference_git_blob\":\"205956e14281caa6317cef3035b9d9b9ada0ef55\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.h\"},{\"path\":\"torch/csrc/utils/python_arg_parser.cpp\",\"bytes\":66664,\"sha256\":\"7eeb966319659dd1dad3497b3040c6ddf3746892fa1b613f297ccd1265ef3ae2\",\"target_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"reference_git_blob\":\"cacdfa479c76b1185adb80341ce0737a5ebbb0a1\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_arg_parser.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_arg_parser.cpp\"},{\"path\":\"torch/csrc/utils/tensor_dtypes.cpp\",\"bytes\":1209,\"sha256\":\"6f1ff2ad6391f9da44d9eae92d43a00574be949c57d43ac16bc3f0bfcf620536\",\"target_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"reference_git_blob\":\"dacc133104f3bbc6392981318a7e2adf31e02fbc\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/tensor_dtypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/tensor_dtypes.cpp\"},{\"path\":\"torch/csrc/Dtype.cpp\",\"bytes\":5991,\"sha256\":\"92094198c51e610da491ff2d1f713b189a8acc9e23d6ab5202f2d6dc2ec90a1e\",\"target_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"reference_git_blob\":\"9736220a19913a1e14a81a2fb94a0f836ee55382\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.cpp\"},{\"path\":\"tools/autograd/gen_python_functions.py\",\"bytes\":46586,\"sha256\":\"fe0358cef3af2d10429844ee271e98fb57efbd90db0f0f19ed041d41b4381426\",\"target_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"reference_git_blob\":\"4731183c93c1faeb61a84ec85f42711c43835231\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/gen_python_functions.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/gen_python_functions.py\"},{\"path\":\"aten/src/ATen/native/native_functions.yaml\",\"bytes\":632729,\"sha256\":\"dd78cc3d4095976ef4d2d25ae3507313a02e0b4fd073a49735b1380709896d73\",\"target_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"reference_git_blob\":\"054e66529014bedb2725cdc1954c5390d931cc06\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/native_functions.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/native_functions.yaml\"},{\"path\":\"tools/autograd/derivatives.yaml\",\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\",\"target_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"reference_git_blob\":\"d0ee6fb1e7b5261eb1e02eaf07cf08deff09a95f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/derivatives.yaml\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml\"},{\"path\":\"torchgen/api/python.py\",\"bytes\":58080,\"sha256\":\"b7b71df76c798d1fa50eac90e1c6115a2905ea207fc12e2eff0d5c35f75b4e2b\",\"target_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"reference_git_blob\":\"545cd1489d34eea9ccc1f75e72d596cf2cb2baab\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torchgen/api/python.py\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torchgen/api/python.py\"},{\"path\":\"torch/csrc/utils/python_numbers.h\",\"bytes\":5946,\"sha256\":\"6e49dc680acfcc21596e15806ece9e22a65201b5cbe584c3bc0f678673603893\",\"target_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"reference_git_blob\":\"7a27f69736259a0d4f5b85b90d1dd08ada566700\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_numbers.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_numbers.h\"},{\"path\":\"torch/csrc/Dtype.h\",\"bytes\":874,\"sha256\":\"c454705d9500c11ab4c6553179a335690960bf540d8e425e5963a43e454437a2\",\"target_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"reference_git_blob\":\"18eb3a5fec02fe4b8ec21cb6f4ad1c9560b052e5\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Dtype.h\"},{\"path\":\"tools/autograd/templates/python_torch_functions.cpp\",\"bytes\":2559,\"sha256\":\"0364be31240219bf4626b548ee68be8c5afa436848979434c4e69fffa346d8b3\",\"target_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"reference_git_blob\":\"c4228d231e734675704bd989c5205233f32f76d2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/templates/python_torch_functions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/templates/python_torch_functions.cpp\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.h\",\"bytes\":45756,\"sha256\":\"eb6e54f30c27e80b4e62f2107248ba96773e40f3c15e720b989e1a2c7c9beeb6\",\"target_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"reference_git_blob\":\"d2baa8a7fc274f9232629036d320b0083ace1c8f\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.h\"},{\"path\":\"aten/src/ATen/core/ivalue_inl.h\",\"bytes\":89944,\"sha256\":\"7f9d59dbdb7d0bc18ab332fcc519bffbbc7e404546265eb9382466fbe54bd401\",\"target_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"reference_git_blob\":\"17063f81a236f7351bf6c0422c664b8a480d4fd4\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue_inl.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue_inl.h\"},{\"path\":\"torch/csrc/jit/python/pybind_utils.cpp\",\"bytes\":39242,\"sha256\":\"d44f616f79cc20512c1694a3e40ca907d7299400ab920100e15ec674702c9e15\",\"target_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"reference_git_blob\":\"a70aba20cad93ecd28daabea4548b05a665a9e68\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/jit/python/pybind_utils.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/jit/python/pybind_utils.cpp\"},{\"path\":\"torch/csrc/utils/invalid_arguments.cpp\",\"bytes\":13289,\"sha256\":\"31d6fe246f7ab5ec07e8b65cabee7d48e7d4993194387dcbc2349c9457bc85b5\",\"target_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"reference_git_blob\":\"07f653c23c4feaf860d31216ee3144598141945e\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/invalid_arguments.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/invalid_arguments.cpp\"},{\"path\":\"torch/csrc/utils/python_strings.h\",\"bytes\":4745,\"sha256\":\"5d648ebb6b3fda929dbc8caf23c4c5d254173aff4d9e1f50f6b5688806cd2b21\",\"target_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"reference_git_blob\":\"6b0e91d203dec25eaf05e5f3374421c65c946a12\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/utils/python_strings.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/utils/python_strings.h\"},{\"path\":\"torch/csrc/autograd/utils/wrap_outputs.h\",\"bytes\":3778,\"sha256\":\"848b45df7bbdb3596aeef0fb7f87d72e707eccd6548354affe5d497da84a3b20\",\"target_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"reference_git_blob\":\"647d3ca20f3574b03923200dffb70fb86ac3ef23\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/autograd/utils/wrap_outputs.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/utils/wrap_outputs.h\"},{\"path\":\"torch/csrc/Exceptions.h\",\"bytes\":18307,\"sha256\":\"aeee58797541a9004f8fb544abd5d3f0a288eccf15fcf365d47db83e37b517ca\",\"target_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"reference_git_blob\":\"1d9af0f3dc00cefa6dc3474a63de896a7d57b4d3\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.h\"},{\"path\":\"torch/csrc/Exceptions.cpp\",\"bytes\":11530,\"sha256\":\"a5f0d593deba2d18ebef83dad65068550c43699b5abfa38a2c741f7e4f86d0f8\",\"target_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"reference_git_blob\":\"7c8f3f44b8d49addec1b5d677ade47b1c5a47520\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Exceptions.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/Exceptions.cpp\"},{\"path\":\"torch/csrc/DynamicTypes.cpp\",\"bytes\":3914,\"sha256\":\"eef056d52af89ef02e207aa7c49a9fc3e0a1e6b85bd4feb2e0cd196131af2247\",\"target_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"reference_git_blob\":\"0131b986575c2abbb5ce9e64695285e41ca15088\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/DynamicTypes.cpp\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/DynamicTypes.cpp\"},{\"path\":\"aten/src/ATen/core/ivalue.h\",\"bytes\":52739,\"sha256\":\"b21dc27d78e481028006cd6bf31d00cd92b23436d3004a05ff3544690146d224\",\"target_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"reference_git_blob\":\"9496c09c140347b4a016becd3d8af87fef4f08f2\",\"byte_identical\":true,\"target_url\":\"https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/core/ivalue.h\",\"reference_url\":\"https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/ivalue.h\"}],\"whole_named_sources_byte_identical\":true,\"files_count\":25,\"legal_native_enum\":{\"minimum\":0,\"maximum\":47,\"count\":48,\"Undefined\":47,\"NumOptions\":48,\"num_options_is_sentinel\":true},\"whole_commits_equivalent\":false,\"whole_binary_equivalent\":false,\"complete_contract\":false}")
R53_PROFILE=json.loads("{\"schema\":\"heptatorch.puretype.current-r54-c8fd.cold-pair-profile.v1\",\"base_commit\":\"34ca28b9d5be7ce445fbf466d45e002a59b67664\",\"repository\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository\",\"paired\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired\",\"composition_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"bytes\":22939,\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"portable_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/runtime/current110_r54/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b\"},\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"functions\":4470,\"first\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109077,\"sha256\":\"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254\"}},\"second\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109082,\"sha256\":\"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false,\"old_R53_native_qualification_transferred\":false},\"canonical_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"bytes\":41463,\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"bytes\":41460,\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"type_source_relation\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/SOURCE_RELATION.json\",\"bytes\":196803,\"sha256\":\"4217f0ebe28f1d44e414d1a4e90115a53a8399d28b6b8ee172342325e39bea29\"},\"supervised_native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"toolchain\":{\"stack-linker-session\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-linker-session\",\"bytes\":450560,\"sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"},\"stack-module-compiler\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler\",\"bytes\":729088,\"sha256\":\"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f\"}}}")
R53_BINDING=json.loads("{\"original_observer\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tests/puretype_native48_r130_v2\",\"original_index\":{\"bytes\":2285,\"sha256\":\"0151dc3a9fa614597ac5386f85479255ae6c7bbb91603807e6501b2efe2d6c77\"},\"original_entry\":{\"bytes\":45073,\"sha256\":\"c0a25fb82efe986e5d9936c9596b844c047ddc7bc3075a81f1b644204ac423ee\"},\"native_observer\":{\"bytes\":16222,\"sha256\":\"4ac1d9cf4f0f42a60a45cd6c16c2b9d8e458a2c83a96b8169f0ccd5360e12979\"},\"owner_index\":{\"bytes\":3773,\"sha256\":\"8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21\"},\"inverse\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/OBSERVER_ORIGINAL_TO_CURRENT_WHOLE_INVERSE.json\",\"bytes\":360076,\"sha256\":\"0b68548fbc71dcffa586cc9ae4c135c84018689344b0a18ca5cea8767c58685b\"}}")
R53_MACHINE=json.loads("{\"linker\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tools/current_runtime/integrated_machine_readback_r53_v1/original/image16-linker.hepta\",\"bytes\":307129,\"sha256\":\"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c\"},\"lock\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/tools/current_runtime/integrated_machine_readback_r53_v1/original/native-lock.json\",\"bytes\":1029,\"sha256\":\"90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38\"},\"linker_native_sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\",\"compute\":{\"original_file\":{\"bytes\":16691,\"sha256\":\"a274bff032a1b1d16cea9d07a69ff849fa2ba942716811e4592625eb745994c7\"},\"region\":{\"bytes\":5603,\"sha256\":\"6910ae9b20381d44d0c9abeb664a8fa8800b172af174a09b1a0b295ceab6dfb3\"},\"complete_calculation_body_unchanged\":true},\"full_control_origins\":[[\"R53_MACHINE\",{\"bytes\":16691,\"sha256\":\"a274bff032a1b1d16cea9d07a69ff849fa2ba942716811e4592625eb745994c7\"}],[\"ELF_READER\",{\"bytes\":13381,\"sha256\":\"bc59e434017c8135bc4e48d301bdc1b31971593bd3313ce6d6963a04315e4265\"}],[\"STACK_READER\",{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"}]],\"source_identity\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"}}")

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

def current_source_binding(q,read,index,portable):
    canonical=json.loads(read(q["canonical_index"]["path"],q["canonical_index"]))
    origin=json.loads(read(q["origin_index"]["path"],q["origin_index"]))
    mapping=json.loads(read(q["member_path_map"]["path"],q["member_path_map"]))
    need(canonical["schema"]=="r54.canonical110.physical-source-input-index.v1"
         and origin["schema"]=="r54.normalized110.original-source-input-index.v1"
         and mapping["schema"]=="r54.canonical110.complete-path-identity-map.v1",
         "exact current canonical/origin/member-map schemas")
    need(canonical["original_index"]==q["origin_index"]
         and canonical["parent_index"]==origin["parent_index"]==origin["original_index"]==q["composition_index"],
         "complete current index ancestry")
    for document in(canonical,origin):
        need((document["functions"],document["blocks"],document["instructions"],document["external_calls"],document["unit_count"])==(4470,44361,211340,26478,64)
             and document["limits"]==index["limits"] and len(document["limits"])==14,
             "all current source counts and original fourteen limits")
        need(all(document[k]is None for k in("actual_native","full_SOURCE_admission","qualification")),
             "normalization has no inherited execution qualification")
    counts={"source82":82,"client14":14,"canonical_client14":14}
    need(mapping["member_counts"]==counts and len(mapping["members"])==110
         and mapping["normalization_preserves_all110_member_bytes"]is True,
         "complete current110 mapping")
    need(mapping["original_source_index"]==mapping["original_index_bytes"]==q["canonical_index"]
         and mapping["original_origin_index"]==mapping["original_origin_index_bytes"]==q["origin_index"]
         and mapping["complete_input_readback"]==canonical["composition"]==origin["composition"],
         "exact complete normalization receipts")
    receipt=mapping["complete_input_readback"];read(receipt["path"],receipt)
    current_files={};member_rows={}
    for row in mapping["members"]:
        key=(row["group"],row["name"]);need(key not in member_rows,"unique complete mapped member")
        member_rows[key]=row
    for group,count in counts.items():
        need(len(canonical[group])==len(origin[group])==count and set(canonical[group])==set(origin[group]),
             "all original82+14+14 members retained")
        prefix="canonical-client14"if group=="canonical_client14"else group
        for name,row in canonical[group].items():
            old=origin[group][name];mapped=member_rows.pop((group,name))
            relative=prefix+"/"+name
            need(mapped["desktop"]==row and mapped["original"]==old
                 and mapped["whole_utf8_roundtrip"]is True and mapped["original_put_fsync_and_full_readback"]is True,
                 "full mapped row identity")
            identity={k:row[k]for k in("bytes","sha256")}
            need(identity=={k:old[k]for k in("bytes","sha256")}==index["files"][relative]==portable["files"][relative],
                 "both source indices and complete canonical member pins")
            raw=read(row["path"],row);need(read(old["path"],old)==raw,"whole origin/canonical bytes")
            for role in("first","second"):
                need(read(q[role]["candidate"]+"/"+relative,identity)==raw,
                     "each independent cold candidate uses the same whole current member")
            current_files[relative]=identity
    need(not member_rows and current_files==index["files"]==portable["files"]and len(current_files)==110,
         "all and only complete current110 source files")
    need(read(q["supervised_native"]["path"],q["supervised_native"])==read(q["first"]["root"]+"/native/heptatorch",q["native"]),
         "observer image equals the separately supervised original65 image")
    return {"canonical":q["canonical_index"],"origin":q["origin_index"],"member_path_map":q["member_path_map"],
            "members":current_files,"all110_whole_bytes_equal":True,"supervised_native":q["supervised_native"]}

def current_type_body_relation(q,read,runtime):
    evidence=json.loads(read(q["type_source_relation"]["path"],q["type_source_relation"]))
    need(pin(runtime)==q["source"]==evidence["source"]and evidence["complete_function_census"]==4470,
         "exact current complete runtime and prior local body audit")
    need(evidence["schema"]=="r54.c8fd.puretype.source-full-byte-binding-review.v1"
         and all(evidence[k]is False for k in("H_process_started","native_executed","original64_gates_executed","original_matrix_reexecuted","full_contract_qualified")),
         "body evidence is a source-only relation without inherited execution")
    functions={}
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",runtime,re.M):
        name=m[1].decode();need(name not in functions,"unique whole current function")
        functions[name]=m[0]
    need(len(functions)==4470,"whole current4470 function census")
    rows=evidence["complete_selected_functions"]
    expected=["command","command_argument","entry","frame_valid","getr","getw","object_address","object_command","putw","rankn_inplace_not_command","rankn_inplace_not_previous_command","reply_error","scalartype3294_can_cast","scalartype3294_command","scalartype3294_dense_index","scalartype3294_emit","scalartype3294_is_bare_unsigned","scalartype3294_is_bits","scalartype3294_is_complex","scalartype3294_is_float8","scalartype3294_is_floating","scalartype3294_is_integral","scalartype3294_is_quantized","scalartype3294_promote_table","scalartype3294_promote_types","so_data_base","so_uget","terror","ua2019_entry","ua_frame_family"]
    need([r["function"]for r in rows]==expected,"all thirty complete actual selected bodies")
    by_name={};changed=[];result=[]
    for row in rows:
        name=row["function"];current=row["current"];previous=row["original_r53"]
        raw=current["utf8"].encode();old=previous["utf8"].encode()
        need(pin(raw)=={k:current[k]for k in("bytes","sha256")}and pin(old)=={k:previous[k]for k in("bytes","sha256")}
             and functions[name]==raw and row["signature"]==raw.splitlines()[0].decode(),
             "both complete function self-pins and fresh current body")
        calls=[json.loads(v)["function"]for v in re.findall(rb"\bcall\([^\n]*\) (\{[^\n]*\})",raw)]
        need(calls==row["calls"]and row["whole_equal"]==(raw==old),"entire ordered call list and exact body relation")
        if raw!=old:changed.append(name)
        by_name[name]=row
        result.append(dict(function=name,original=pin(old),current=pin(raw),whole_equal=raw==old,calls=calls))
    roots=["scalartype3294_can_cast","scalartype3294_promote_types"]
    queue=list(roots);closure=set()
    while queue:
        name=queue.pop()
        if name in closure:continue
        need(name in by_name,"every recursively called ScalarType body available")
        closure.add(name);row=by_name[name]
        need(row["whole_equal"]is True,"each full ScalarType implementation body unchanged")
        queue.extend(row["calls"])
    need(sorted(closure)==evidence["recursive_scalar_closure"]==evidence["original_scalar_closure"]
         and len(closure)==11 and changed==["command_argument"],"complete unchanged eleven-body type closure and only selected entry delta")
    argument=by_name["command_argument"];before=argument["original_r53"]["utf8"];after=argument["current"]["utf8"]
    marker="block start(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64)\n"
    need(before.count(marker)==after.count(marker)==1
         and before[before.index(marker):]==after[after.index(marker):],
         "Module argument prefix retains complete original suffix")
    return dict(schema="r54.c8fd.puretype.current-complete-body-relation.v1",
                source=q["source"],source_relation=q["type_source_relation"],complete_function_count=4470,
                selected=result,scalar_roots=roots,complete_scalar_closure=sorted(closure),
                scalar_bodies_all_equal_original_r53=True,selected_entry_changes=changed,
                original_command_argument_suffix_equal=True,
                whole_entry_semantic_equivalence_claimed=False,
                new_complete_native_observation_required=True,full_contract_qualified=False)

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
    current_binding=current_source_binding(q,read,index,portable)
    for role,count in (("source82",82),("client14",14),("canonical-client14",14)):
        need(sum(n.startswith(role+"/") for n in index["files"])==count,
             "complete source82 and both original client14 populations")
    for name,wanted in q["controls"].items():
        read(Path(q["repository"])/name,wanted)
    original=strict_json(read(Path(q["repository"])/"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json"))
    need(original["limits"]==LIMITS and len(original["toolchain"])==2,
         "original frozen toolchain and fourteen limits")
    for name,wanted in original["files"].items():read(Path(q["repository"])/name,wanted)
    expected_manifest=strict_json(read(Path(q["first"]["candidate"])/"source82/tools/current_runtime/source/manifest.json"))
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
         and len(units)==64 and shape["functions"]==4470,
         "all original source gate predicates on the current full physical partition")
    current_bodies=current_type_body_relation(q,read,aggregate)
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
        root=Path(q[label]["root"]);candidate=Path(q[label]["candidate"]);buildroot=root/"native"
        b=strict_json(read(buildroot/"build.json",q[label]["build"]))
        need(b["schema"]=="heptatorch.complete-runtime-build.v1"
             and b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["objects_reused"] is False
             and b["all_inputs_unchanged"] is True and b["limits"]==LIMITS,
             "actual independent fresh original cold build and limits")
        actual_files={str(p.relative_to(candidate)):pin(read(p)) for p in candidate.rglob("*") if p.is_file()}
        need(actual_files==index["files"],"entire actual110 source census and all full bytes")
        need(read(root/"SOURCE_INDEX.json")==composition_raw,"actual complete composition source index retained")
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
                     and tool not in got_tools and q["toolchain"][tool]["path"]==name
                      and wanted=={k:q["toolchain"][tool][k]for k in("bytes","sha256")},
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
        need(functions[name]==body.encode(),"entire actual R54 c8fd entry binding: "+name)
    inverse=strict_json(read(R53_BINDING["inverse"]["path"],R53_BINDING["inverse"]))
    need(inverse["source"]==LOCKS["source"] and inverse["full_contract_qualified"] is False
         and inverse["original_observer_implementation_unchanged"] is True
         and inverse["original_owner25_unchanged"] is True
         and len(inverse["rows"])==2,"explicit source-only relationship does not inherit qualification")
    for row,name,old_raw,new_raw in zip(inverse["rows"],("basis-entry-contracts.json","source-index.json"),
                                      (old_entry_raw,old_index_raw),(new_entry_raw,new_index_raw)):
        need(row["relative"]==name and row["before"]==dict(**pin(old_raw),utf8=old_raw.decode())
             and row["after"]==dict(**pin(new_raw),utf8=new_raw.decode()),"complete observer binding inverse")
    middle=inverse["complete_intermediate_r53_binding"];tail=inverse["complete_r53_to_current_binding"]
    need(len(middle["rows"])==len(tail["rows"])==2 and inverse["all_middle_bytes_identical"]is True
         and all(middle["rows"][i]["before"]==inverse["rows"][i]["before"]
                 and middle["rows"][i]["after"]==tail["rows"][i]["before"]
                 and tail["rows"][i]["after"]==inverse["rows"][i]["after"] for i in range(2)),
         "complete original-to-R53-to-current observer byte composition")
    owner=Path(Q_LOCK["native_config"]["owner_root"])
    owner_index=strict_json(read(owner/"source-index.json",R53_BINDING["owner_index"]))
    need({str(p.relative_to(owner)) for p in owner.rglob("*") if p.is_file()}
         ==set(owner_index["files"])|{"source-index.json"},"complete original25 Owner source census")
    for name,wanted in owner_index["files"].items():read(owner/name,wanted)
    read(Q_LOCK["native_config"]["admission"],Q_LOCK["native_config"]["admission_pin"])
    machine=replay_current_machine(bundle,Path(q["first"]["candidate"]),
             Path(q["first"]["root"])/"native/heptatorch",first_root/"build.json",
             {"native":LOCKS["native"]})
    need(machine["stack"]==decoded and machine["reconstructed_image"]==LOCKS["native"],
         "independent complete machine DFS and every linked byte")
    fact={"schema":"heptatorch.r54.c8fd.puretype.complete-current-backend.v1",
          "status":"PASS_COMPLETE_CURRENT64_COLD_PAIR_SOURCE_AND_MACHINE",
          "source":LOCKS["source"],"native":LOCKS["native"],"physical_sources":110,
          "current_functions":4470,"current_canonical110_binding":current_binding,"current_body_relation":current_bodies,"cold_builds":cold,"original_limits":LIMITS,
          "current_manifest":pin(snapshot.source_files[MANIFEST]),"source_summary":shape,
          "machine":machine,"observer_binding":R53_BINDING["inverse"],
          "original_observer_unchanged":True,"original_Owner25_unchanged":True,
          "full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
    bundle.save("/verified-in-memory/current-r54-c8fd/complete-backend.json",fact)
    return {"source":LOCKS["source"],"native":LOCKS["native"],"inputs":dict(bundle.reads),
            "report":pin(bundle.read("/verified-in-memory/current-r54-c8fd/complete-backend.json")),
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
  need(native["source"]==config["source"] and native["native"]==config["native"] and native["functions"]==4470 and native["native_executed"] is True and native["Torch_executed"] is False and native["strict_Torch_qualified"] is False,"native observation bound to exact current R54 c8fd identity")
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
    need(LOCKS["build"] is not None and LOCKS["readback"] is not None
         and LOCKS["execution"] is not None and Q_LOCK["native_report"]==LOCKS["execution"],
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
    proof={"schema":"heptatorch.puretype.current-r54-c8fd.full-contract-check.v1",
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
    """Return exactly two reviewed R54 c8fd registrations; evidence selects no code."""
    def verify(snapshot):
        check_snapshot(snapshot)
        return api.Verdict(True,True,REQUIRED_ROLES)
    return {("native",name):api.Verifier(
        "heptatorch.puretype48-complete-native-r54-c8fd.v1",
        REQUIRED_ROLES,HostPath(__file__),verify,128*1024*1024,256*1024*1024)
        for name in SCHEMAS}
