"""Read exact historical Torch records through explicit archive path relocation."""
from pathlib import Path, PurePosixPath
import gzip, hashlib, importlib.util, json, stat, sys, types
HERE = Path(__file__).resolve().parent
PACKAGE = "tools/ci/typed_view_chain218_2077_add_v1"
MAP_SHA = "85a34b52691515d4055b563662d486eec8f565e803b9b018c9c5e65a15870644"
MANIFEST_GIT_SHA = "b2349513fa4cf735a2094be6456278f78ca78b01"

def need(ok, message):
    if not ok: raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def signature(s):
    return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)

class WholeInputs:
    def __init__(self): self.records = {}
    def read(self, path, expected=None):
        path=Path(path); before=path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,
             "single-link regular current input: "+str(path))
        raw=path.read_bytes()
        need(signature(before)==signature(path.lstat()) and len(raw)==before.st_size,
             "unchanged current input: "+str(path))
        pin=identity(raw)
        if expected is not None:
            need(all(pin[k]==v for k,v in expected.items()),"whole expected current input: "+str(path))
        key=str(path.resolve(strict=True))
        fact=dict(identity=pin,current_physical_metadata=list(signature(before)))
        if key in self.records: need(self.records[key]==fact,"current file changed: "+key)
        self.records[key]=fact
        return raw
    def json(self,path,expected=None): return json.loads(self.read(path,expected))
    def recheck(self):
        saved=dict(self.records)
        for path in saved:self.read(path)
        need(saved==self.records,"complete current inputs unchanged")
        return saved

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result
    spec.loader.exec_module(result)
    return result

def verify_upstream(repository,inputs):
    root=repository/PACKAGE;raw=inputs.read(root/"source-manifest.json")
    need(identity(raw)["git_blob_sha1"]==MANIFEST_GIT_SHA,
         "exact original 89917308 qualification manifest")
    manifest=json.loads(raw)
    files={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(files==set(manifest["files"])|{"source-manifest.json"},
         "complete unchanged original qualification source census")
    for name,pin in manifest["files"].items():inputs.read(root/name,pin)
    sys.path.insert(0,str(root/"native"))
    return manifest

def read_reference(repository,inputs):
    map_path=HERE/"historical-reference/archive-map.json"
    archive=inputs.json(map_path,dict(sha256=MAP_SHA))
    need(archive["schema"]=="heptatorch.typed-chain2077.historical-reference-map.v1",
         "fixed historical relocation contract")
    need(archive["historical_run"]["id"]==49476072020 and
         archive["historical_run"]["head_sha"]=="89917308c0df1b0de215e500de9d4cfbadfd5d58",
         "specific completed historical reference run")
    rr=archive["original_reader_report"];report=inputs.json(repository/rr["path"],rr["identity"])
    facts=report["complete_inputs"];entries=archive["entries"]
    need(set(entries)==set(facts) and len(entries)==32,"all 32 original reader inputs")
    bodies={}
    for original,row in entries.items():
        need(row["historical_fact"]==facts[original],"unchanged historical physical fact")
        local=PurePosixPath(row["path"])
        need(not local.is_absolute() and ".." not in local.parts,"bounded archived input")
        raw=inputs.read(repository/local,row["transport_identity"])
        if row["encoding"]=="gzip":raw=gzip.decompress(raw)
        else:need(row["encoding"]=="identity","declared lossless encoding only")
        fact=facts[original];meta=fact["physical_metadata"]
        need(len(raw)==fact["bytes"] and identity(raw)["sha256"]==fact["sha256"],
             "whole original input bytes: "+original)
        need(len(meta)==7 and all(type(v)is int for v in meta) and meta[2]==len(raw)
             and stat.S_ISREG(meta[3]) and meta[6]==1,"whole original physical metadata")
        bodies[original]=raw
    origin_repo=archive["original_repository"];origin_reference=archive["original_reference"]
    origin_reader=origin_repo+"/"+PACKAGE+"/native/reference_records.py"
    paths=set(bodies)|{origin_reader}
    for name in list(paths):paths.update(str(p) for p in PurePosixPath(name).parents)

    class ArchivePath(PurePosixPath):
        def resolve(self,strict=False):
            need(self.is_absolute() and ".." not in self.parts and str(self) in paths,
                 "archive path within exact historical population")
            return self
        def iterdir(self):
            return iter(ArchivePath(n) for n in sorted(paths)
                        if str(PurePosixPath(n).parent)==str(self))
        def rglob(self,pattern):
            need(pattern=="*","only original complete reference census")
            return iter(ArchivePath(n) for n in sorted(paths) if n.startswith(str(self)+"/"))
        def lstat(self):
            if str(self) in facts:
                v=facts[str(self)]["physical_metadata"]
                return types.SimpleNamespace(st_dev=v[0],st_ino=v[1],st_size=v[2],
                    st_mode=v[3],st_mtime_ns=v[4],st_ctime_ns=v[5],st_nlink=v[6])
            need(str(self) in paths and any(n.startswith(str(self)+"/") for n in bodies),
                 "directory represented by complete archived child paths")
            return types.SimpleNamespace(st_mode=stat.S_IFDIR)

    class ArchiveInputs:
        def __init__(self):self.rows={}
        def read(self,path,expected=None):
            name=str(ArchivePath(path).resolve(strict=True))
            need(name in bodies,"every historical read has complete physical provenance")
            raw=bodies[name];pin=dict(bytes=len(raw),sha256=identity(raw)["sha256"])
            need(pin=={k:facts[name][k] for k in ("bytes","sha256")},
                 "whole immutable archived bytes on every historical read")
            if expected is not None:need(pin==expected,"entire original expected body")
            self.rows[name]=facts[name]
            return raw
        def json(self,path,expected=None):return json.loads(self.read(path,expected))
        def recheck(self):
            old=dict(self.rows)
            for path in old:self.read(path)
            need(old==self.rows,"all archived input bytes rechecked")
            return old

    raw=inputs.read(repository/PACKAGE/"native/reference_records.py",
        dict(sha256="6dc8fe6e938bdf8d5917de7d5ccdee06588ff4b1f86889d40ee782c6578d0f8d"))
    module=types.ModuleType("typed_chain2077_archived_reference_records")
    module.__file__=origin_reader
    exec(compile(raw,origin_reader,"exec",dont_inherit=True,optimize=0),module.__dict__)
    module.Path=ArchivePath
    original_inputs=ArchiveInputs()
    rows,proof=module.read_all(ArchivePath(origin_reference),ArchivePath(origin_repo),original_inputs)
    need(proof==report["proof"] and original_inputs.recheck()==facts,
         "entire unchanged original reader proof and all 32 historical input facts")
    need(proof["counts"]==dict(cases=30,lifetimes=30,supported_inputs=26,
         domain_observations=4,success=30,errors=0,checkpoints=536,snapshots=1874,
         fields=31858,successful_backward_calls=82),
         "complete original thirty-row population and seventeen-field observations")
    return rows,proof,dict(archive_map=identity(inputs.read(map_path)),
        original_reader_report=rr["identity"],historical_run=archive["historical_run"],
        original_reader_function_bodies_unchanged=True,
        explicit_archive_Path_and_Inputs_adapter=True,
        exact_original_proof_reproduced=True,original_inputs=32,original_reference_files=23,
        historical_metadata_is_not_current_file_metadata=True,
        historical_Torch_observations=True,fresh_Torch_execution=False,
        installed_wheel_member_bodies_rechecked=False,
        historical_native_qualification_transferred=False)
