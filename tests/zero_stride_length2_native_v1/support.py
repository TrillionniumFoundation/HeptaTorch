"""Exact source/build/reference binding for the independent 29,920-case 215 gate."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
FILES=("README.md","gate.py","live.py","run.py","support.py")
SOURCE_SHA="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE_SHA="8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
PROFILE_SHA="b3930d88e7bb2b5e0e9d50c12da73c053c5b0af234840dd2bf566e76fc94fa67"
READER_SHA="a2da3d82ca89e2fb05e7d7364570e12c97d1744204f1e510279b3d5aea2ac337"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
MODEL_SHA="2cc506b5b378a043d9971491ecc5aa739c4f017b0a19166b794eaa66e341b94c"
OBSERVATIONS_SHA="208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff"
CASES_SHA="9353465725a3e46ef0327d22859aa033ba47197997e62b92718aa8b804d2c52b"
SCOPE_GIT={
    "core.py":"7065dc0d17617144a42f13d5a79d756e011d4277",
    "scoped_cases.py":"9b22f69cc2873793a2b80c952378168c4994abef",
    "scoped_gate.py":"0abc859946efa92b2ba7fe182b341e54b6d89354",
    "run.py":"dab5d4a2d3280c3e05e0454546fa86eab630b034",
    "qualify.py":"d8da76c81a21dfdbdabd347c2b8f455cff3af435",
    "read_record.py":"507070ef25c726fdae6accee7c531d063ab2aa28",
}
REFERENCE_PINS={
    "README.md":"f36d27c2afb24d1b3285dc0482a9f690a03e8193e8e6a7688f99b22cf456068d",
    "casegen.py":"68bb12f28a0b4dc0ce3f3a54dd16ad2ce90a78232cde7320c1a4353163e71ee0",
    "cases.json":CASES_SHA,
    "collect.py":"0ac465c42f930a87f27a5b93985579f815f78b95dfb9d335daf62cb91fe342d7",
    "read_record.py":"f54a7b2f02a3e099804b2b2ca4d35afb5632d450dac7936b1c097ba9f2017e24",
    "reference.py":"5e15e595cc082794cea733d3ab6406a4f508e51d51efa834f1a3f27ad16457de",
    "support.py":"76ea13e5b65b7b2a22d857b2819af40fbe057298760924f0d23d9cc1139a5a3b",
}


def need(value,message):
    if not value:raise AssertionError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in
        ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole bytes")
    return raw


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=sha(raw))


def file_record(path):
    result=identity(path);s=Path(path).stat()
    return dict(**result,mode=stat.S_IMODE(s.st_mode),
        physical_metadata=[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink])


def document(raw):
    def unique(items):
        result={}
        for k,v in items:
            need(k not in result,"unique JSON keys");result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=unique)


def save(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")


def load(path,name,expected=None):
    path=Path(path);raw=read(path)
    need(expected is None or sha(raw)==expected,"whole pinned source: "+str(path))
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def own_inventory(directory=HERE):
    directory=Path(directory)
    need({str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}==set(FILES),"whole boundary producer population")
    return {name:identity(directory/name) for name in FILES}


def context(scope,profile,inherited):
    scope=Path(scope)
    for name,pin in SCOPE_GIT.items():
        raw=read(scope/name)
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin,
             "exact c8b2c7 original24 successor source: "+name)
    need(identity(profile)["sha256"]==PROFILE_SHA,"exact 215 v2 profile")
    core=load(scope/"core.py","boundary215_original_scope_core")
    c=core.Context(profile,inherited,"extension")
    p=c.profile
    need(p.OPCODE==215 and p.FUNCTIONS==1999 and p.SOURCE_SHA==SOURCE_SHA
         and p.NATIVE_SHA==NATIVE_SHA and p.BUILD_READER_SHA==READER_SHA,"exact v2 compiled image profile")
    return c


def bind_reference(directory,model_path):
    directory=Path(directory).resolve(strict=True);producer=directory/"producer"
    need({str(p.relative_to(producer)) for p in producer.rglob("*") if p.is_file()}==set(REFERENCE_PINS),"exact actual reference producer population")
    for name,pin in REFERENCE_PINS.items():need(identity(producer/name)["sha256"]==pin,"whole frozen boundary reference source")
    previous={name:sys.modules.get(name) for name in ("support","collect")}
    try:
        load(producer/"support.py","support",REFERENCE_PINS["support.py"])
        load(producer/"collect.py","collect",REFERENCE_PINS["collect.py"])
        reader=load(producer/"read_record.py","boundary215_original_reference_custody",REFERENCE_PINS["read_record.py"])
        report,reference,receipts=reader.verify_custody(directory)
    finally:
        for name,value in previous.items():
            if value is None:sys.modules.pop(name,None)
            else:sys.modules[name]=value
    raw=read(directory/"reference/observations.jsonl");cases_raw=read(producer/"cases.json")
    need(sha(raw)==OBSERVATIONS_SHA and len(raw)==182408746 and sha(cases_raw)==CASES_SHA,"all actual private boundary bytes")
    need(identity(directory/"reference/observations.jsonl")=={k:reference["observations"][k] for k in ("bytes","sha256")},"actual captured observation identity")
    cases=document(cases_raw);lines=raw.splitlines(keepends=True)
    need(len(lines)==29920 and all(x.endswith(b"\n") for x in lines),"all actual complete boundary rows")
    model=load(model_path,"boundary215_independent_integer_model",MODEL_SHA)
    specs=[];index=0
    for dtype in cases["dtypes"]:
        for layout in cases["layouts"]:
            for pair in dtype["pairs"]:
                row=document(lines[index])
                need(row["index"]==index and row["dtype"]==dtype["dtype"] and row["layout"]==layout and row["pair"]==pair
                     and row["inputs_before"]==row["inputs_after"] and row["base_grad_is_none"] is True
                     and row["seed_storage_distinct_from_base"] is True and row["gradient_storage_distinct_from_inputs"] is True,
                     "every fixed reference pair/layout and complete immutable input state")
                g,offset=layout["groups"],layout["offset"]
                value=model.pair_sum(int(pair["a"],16),int(pair["b"],16),dtype["dtype"])
                expected=b"\0\0"*offset+value.to_bytes(2,"little")*g+b"\0\0"*g
                need(expected.hex()==row["outputs"]["gradient"]["logical_raw"],"whole actual gradient also equals independent integer model")
                specs.append((dtype["dtype"],layout["id"],index));index+=1
    need(index==29920 and len(specs)==29920,"fixed total boundary denominator")
    return lines,dict(collection=str(directory),report=identity(directory/"report.json"),
        observations=identity(directory/"reference/observations.jsonl"),cases=identity(producer/"cases.json"),
        complete_private_custody=True,actual_reference_processes=receipts,reference=reference,
        model=identity(model_path),all29920_reference_model_comparisons=True),specs


def batches(specs):
    result=[]
    for start in range(0,len(specs),1360):
        group=specs[start:start+1360]
        need(len(group)==1360 and len({x[:2] for x in group})==1,"one complete dtype/layout block")
        for offset in range(0,1360,64):
            items=group[offset:offset+64]
            result.append(dict(index=len(result),name="batch-"+str(len(result)).zfill(6),
                dtype=items[0][0],layout=items[0][1],indices=[x[2] for x in items]))
    need(len(result)==484 and sum(len(x["indices"]) for x in result)==29920
         and [i for b in result for i in b["indices"]]==list(range(29920)),"all 484 fixed batches exactly once")
    return result
