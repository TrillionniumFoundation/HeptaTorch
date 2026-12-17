"""Precisely invertible build/source adapters around all original Sum17 predicates."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = Path('/data/heptatorch-26f138-historical51-original-source-v4/repository')
DERIVED = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/sum17-source-preflight-v1/derivations')
PREPARE_SOURCES = False
FILES = ("README.md","adapter.py","profile.py","read_record.py","run.py","source_binding.py","source-delta.json","verify_successor.py","basis-original-seven.json.gz","SUCCESSOR.md","successor-inverse.json")
FUSION_SHA = "d40259dd324b3f97e5b2a96e241249acd15e9e13fdbfcfc5e75d8b5f88e7112c"
SUPPORT_SHA = "a6c9639e16d4ac030c86b63e177bc830b70745519be557915bfd7c1ee16a4084"
QUALIFIER_SHA = "fbf7fb0eef2d0436cce8a0ba01113b8ae5bede307c2c059dbf6ef722c6514b61"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, pin=None):
    path=Path(path)
    before=path.stat()
    raw=path.read_bytes()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         tuple(getattr(path.stat(),k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),
         "stable entire source bytes")
    need(pin is None or sha(raw)==pin,"whole original source pin: "+str(path))
    return raw


def inventory():
    load(HERE/"verify_successor.py","sum17_complete_source_verifier").verify()
    need({p.name for p in HERE.iterdir() if p.is_file()} == set(FILES),"entire independent producer census")
    return {name:dict(bytes=len(raw),sha256=sha(raw)) for name in FILES for raw in (read(HERE/name),)}


def physical(raw, label):
    path=DERIVED/(label+'-'+sha(raw)+'.py')
    if PREPARE_SOURCES and not path.exists():
        with path.open('xb') as stream:stream.write(raw)
    need(path.is_file() and not path.is_symlink() and read(path)==raw,
         'entire actual physical derived source; no historical file impersonation')
    return path


def current_historical():
    qualifier,proof=load_qualifier()
    class Binding:
        def bind(self,path,pin=None):return read(path,pin)
    return qualifier.historical_reader(ROOT,Binding())


def load(path,name,pin=None,raw=None):
    path=Path(path)
    if raw is not None:path=physical(raw,name)
    raw=read(path,pin) if raw is None else raw
    module=types.ModuleType(name)
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def derive(original, edits, allowed, allowed_globals=()):
    derived=original
    rows=[]
    for label,before,after in edits:
        before,after=before.encode(),after.encode()
        need(derived.count(before)==1 and after not in derived,"one exact dependency replacement: "+label)
        derived=derived.replace(before,after,1)
        rows.append(dict(label=label,before=before.decode(),after=after.decode(),count=1))
    inverse=derived
    for row in reversed(rows):
        before,after=row["before"].encode(),row["after"].encode()
        need(inverse.count(after)==1,"one entire dependency inverse")
        inverse=inverse.replace(after,before,1)
    need(inverse==original,"entire frozen producer source inverse")
    a,b=ast.parse(original),ast.parse(derived)
    need(len(a.body)==len(b.body),"same complete top-level producer population")
    changed=[];global_routes=[]
    for old,new in zip(a.body,b.body):
        if ast.dump(old,include_attributes=False)!=ast.dump(new,include_attributes=False):
            if isinstance(old,ast.FunctionDef) and isinstance(new,ast.FunctionDef):
                need(old.name==new.name and old.name in allowed,"only explicit build/source entry definitions change")
                changed.append(old.name)
            else:
                need(isinstance(old,ast.Assign) and isinstance(new,ast.Assign)
                     and len(old.targets)==len(new.targets)==1
                     and isinstance(old.targets[0],ast.Name) and isinstance(new.targets[0],ast.Name)
                     and old.targets[0].id==new.targets[0].id and old.targets[0].id in allowed_globals,
                     "only enumerated explicit physical producer ROOT/HERE routes")
                global_routes.append(old.targets[0].id)
    need(set(global_routes)==set(allowed_globals),"all explicit physical source globals")
    need(set(changed)==set(allowed),"all and only declared adapted definitions")
    return derived,dict(original_sha256=sha(original),derived_sha256=sha(derived),
        original_bytes=len(original),derived_bytes=len(derived),whole_inverse_exact=True,
        changed_definitions=changed,changed_physical_source_globals=global_routes,edits=rows,all_other_AST_nodes_identical=True)


def load_fusion(capture_rows=None):
    binding=load(HERE/"source_binding.py","sumf32_current_source_binding")
    old_support=read(ROOT/"tests/sum_f32_review/fusion_support.py",SUPPORT_SHA)
    edits=[
        ("current complete2019 build profile",
         "return load(ROOT / 'tools/current_runtime/qualification.py', 'fusion_current_profile')",
         "return load(Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_sum17_v1/profile.py'), 'fusion_current_profile')"),
        ("explicit current source population",
         "profile.FUNCTIONS == 800 and profile.UNITS == 15",
         "profile.FUNCTIONS == 2662 and profile.UNITS == 51"),
        ("complete2019 inverse before all unchanged historical inverses",
         "    historical700, outer_proof = outer.restore_source(source, inputs.bind)\n",
         "    canonical, actual_current_inverse = current_source_binding.restore_canonical(source, inputs.bind)\n"
         "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        ("separately bound actual source relation",
         "        actual_functions=800, historical_functions=700, historical_count_binding_separated=True,\n",
         "        actual_functions=2662, historical_functions=700, actual_current_source_inverse=actual_current_inverse, historical_count_binding_separated=True,\n"),
    ]
    edits += [
        ('actual original producer repository', 'ROOT = Path(__file__).resolve().parents[2]',
         'ROOT = Path('+repr(str(ROOT))+')'),
        ('actual original fixed source directory', 'HERE = Path(__file__).resolve().parent',
         "HERE = ROOT / 'tests/sum_f32_review'"),
    ]
    support_raw,support_proof=derive(old_support,edits,{"current_profile","source_inverse"},{"ROOT","HERE"})
    support=types.ModuleType("fusion_support")
    support.__file__=str(physical(support_raw,"sum17_whole_derived_fusion_support"))
    support.current_source_binding=binding
    sys.modules["fusion_support"]=support
    exec(compile(support_raw,support.__file__,"exec",dont_inherit=True,optimize=0),support.__dict__)
    original_adapter=support.owner_adapter
    if capture_rows is not None:
        def make_adapter(reader):
            adapter=original_adapter(reader)
            original_make=adapter.make_observer
            def make(*args,**kwargs):
                observer,owner,proof=original_make(*args,**kwargs)
                original_capture=observer.Native.capture_owner
                def capture(instance,label):
                    result=original_capture(instance,label)
                    snapshot,reference,raw=result
                    domain=binding.verify_observed_domain(snapshot)
                    capture_rows.append(dict(index=len(capture_rows),label=label,owner_reference=reference,
                        record_directory=str(instance.observation_output.resolve()),
                        raw_bytes=len(raw),raw_sha256=sha(raw),domain=domain))
                    return result
                observer.Native.capture_owner=capture
                proof["current2019_source_domain"]=dict(
                    original_capture_called_first=True,original_full_Owner_and_metadata_unchanged=True,
                    every_captured_Owner_checked=True,source_binding_sha256=sha(read(HERE/"source_binding.py")))
                return observer,owner,proof
            adapter.make_observer=make
            return adapter
        support.owner_adapter=make_adapter
    original=read(ROOT/"tests/sum_f32_review/fusion.py",FUSION_SHA)
    fusion_raw,fusion_proof=derive(original,[
        ("same exact worker through independent current admission",
         "str(Path(__file__).resolve()), '--internal-worker',",
         "str(Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_sum17_v1/run.py')), '--internal-worker',"),
        ('same current historical wire/result reader',
         "history = load(ROOT / 'tests/current_runtime_historical/run.py', 'fusion_historical_validator')",
         "history = CURRENT_HISTORICAL()"),
        ('explicit complete20 and original33-session worker budget',
         'process.execute(command, args.output, 1800, cwd=ROOT)',
         'process.execute(command, args.output, 10800, cwd=ROOT)'),
    ],{"main"})
    fusion=load(ROOT/"tests/sum_f32_review/fusion.py","sumf32_whole_original_fusion",raw=fusion_raw)
    fusion.CURRENT_HISTORICAL=current_historical
    return fusion,support,binding,dict(fusion=fusion_proof,support=support_proof,
        all_twelve_original_reader_files_modified=False,original_comparators_changed=False,
        original_two_dtype_failure_assertions_changed=False,original_two_Bool_extensions_changed=False)


def load_qualifier():
    original=read(ROOT/"tests/current_runtime_admission.py",QUALIFIER_SHA)
    tree=ast.parse(original)
    names=("require","sha","historical_reader","complete_exit","complete_runner","qualify_f32")
    selected={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names}
    need(set(selected)==set(names),"all original F32 qualifier helper definitions")
    raw=("\n\n".join(ast.get_source_segment(original.decode(),selected[name]) for name in names)+"\n").encode()
    derived,proof=derive(raw,[
        ("actual source inverse before frozen800 inverse",
         "    historical700, outer_proof = outer.restore_source(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)\n",
         "    canonical, actual_current_inverse = current_source_binding.restore_canonical(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)\n"
         "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        ("actual current count separated from historical800",
         "    require(FUNCTIONS == 800 and UNITS == 15 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,\n",
         "    require(FUNCTIONS == 2662 and UNITS == 51 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,\n"),
        ("recomputed complete current relation equals producer record",
         "            and cat_transition['actual_functions'] == 800 and cat_transition['historical_functions'] == 700\n",
         "            and cat_transition['actual_functions'] == 2662 and cat_transition['historical_functions'] == 700\n"
         "            and cat_transition['actual_current_source_inverse'] == actual_current_inverse\n"),
        ("same current historical transport identity",
         "directory = Path(repository) / 'tests/current_runtime_historical'",
         "directory = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_historical51_v4')"),
    ],{"qualify_f32","historical_reader"})
    import importlib.util
    module=types.ModuleType("sumf32_original_qualifier_with_current_source_relation")
    module.__file__=str(physical(derived,"sum17_whole_selected_original_qualifier"))
    module.__dict__.update(json=json,hashlib=hashlib,importlib=__import__("importlib"),sys=sys,Path=Path,
        SOURCE="7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853",
        IMAGE="631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de",
        FUNCTIONS=2662,UNITS=51,F32_REFERENCE="c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0",
        current_source_binding=load(HERE/"source_binding.py","sumf32_qualified_current_source_binding"))
    exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    proof.update(whole_original_qualifier_file_sha256=QUALIFIER_SHA,
        selected_original_definitions=list(names),all_numerical_Owner_control_and_denominator_predicates_unchanged=True)
    return module,proof
