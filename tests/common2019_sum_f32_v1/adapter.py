"""Precisely invertible build/source adapters around all original Sum17 predicates."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ("README.md","adapter.py","profile.py","read_record.py","run.py","source_binding.py","source-delta.json")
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
    need({p.name for p in HERE.iterdir() if p.is_file()} == set(FILES),"entire independent producer census")
    return {name:dict(bytes=len(raw),sha256=sha(raw)) for name in FILES for raw in (read(HERE/name),)}


def load(path,name,pin=None,raw=None):
    path=Path(path)
    raw=read(path,pin) if raw is None else raw
    module=types.ModuleType(name)
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def derive(original, edits, allowed):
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
    changed=[]
    for old,new in zip(a.body,b.body):
        if ast.dump(old,include_attributes=False)!=ast.dump(new,include_attributes=False):
            need(isinstance(old,ast.FunctionDef) and isinstance(new,ast.FunctionDef)
                 and old.name==new.name and old.name in allowed,"only explicit build/source entry definitions change")
            changed.append(old.name)
    need(set(changed)==set(allowed),"all and only declared adapted definitions")
    return derived,dict(original_sha256=sha(original),derived_sha256=sha(derived),
        original_bytes=len(original),derived_bytes=len(derived),whole_inverse_exact=True,
        changed_definitions=changed,edits=rows,all_other_AST_nodes_identical=True)


def load_fusion(capture_rows=None):
    binding=load(HERE/"source_binding.py","sumf32_current_source_binding")
    old_support=read(ROOT/"tests/sum_f32_review/fusion_support.py",SUPPORT_SHA)
    edits=[
        ("current complete2019 build profile",
         "return load(ROOT / 'tools/current_runtime/qualification.py', 'fusion_current_profile')",
         "return load(ROOT / 'tests/common2019_sum_f32_v1/profile.py', 'fusion_current_profile')"),
        ("explicit current source population",
         "profile.FUNCTIONS == 800 and profile.UNITS == 15",
         "profile.FUNCTIONS == 2019 and profile.UNITS == 37"),
        ("complete2019 inverse before all unchanged historical inverses",
         "    historical700, outer_proof = outer.restore_source(source, inputs.bind)\n",
         "    canonical, actual_current_inverse = current_source_binding.restore_canonical(source, inputs.bind)\n"
         "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        ("separately bound actual source relation",
         "        actual_functions=800, historical_functions=700, historical_count_binding_separated=True,\n",
         "        actual_functions=2019, historical_functions=700, actual_current_source_inverse=actual_current_inverse, historical_count_binding_separated=True,\n"),
    ]
    support_raw,support_proof=derive(old_support,edits,{"current_profile","source_inverse"})
    support=types.ModuleType("fusion_support")
    support.__file__=str(ROOT/"tests/sum_f32_review/fusion_support.py")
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
         "str(ROOT / 'tests/common2019_sum_f32_v1/run.py'), '--internal-worker',"),
    ],{"main"})
    fusion=load(ROOT/"tests/sum_f32_review/fusion.py","sumf32_whole_original_fusion",raw=fusion_raw)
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
         "    require(FUNCTIONS == 2019 and UNITS == 37 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,\n"),
        ("recomputed complete current relation equals producer record",
         "            and cat_transition['actual_functions'] == 800 and cat_transition['historical_functions'] == 700\n",
         "            and cat_transition['actual_functions'] == 2019 and cat_transition['historical_functions'] == 700\n"
         "            and cat_transition['actual_current_source_inverse'] == actual_current_inverse\n"),
    ],{"qualify_f32"})
    import importlib.util
    module=types.ModuleType("sumf32_original_qualifier_with_current_source_relation")
    module.__file__=str(ROOT/"tests/current_runtime_admission.py")
    module.__dict__.update(json=json,hashlib=hashlib,importlib=__import__("importlib"),sys=sys,Path=Path,
        SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
        IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
        FUNCTIONS=2019,UNITS=37,F32_REFERENCE="c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0",
        current_source_binding=load(HERE/"source_binding.py","sumf32_qualified_current_source_binding"))
    exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    proof.update(whole_original_qualifier_file_sha256=QUALIFIER_SHA,
        selected_original_definitions=list(names),all_numerical_Owner_control_and_denominator_predicates_unchanged=True)
    return module,proof
