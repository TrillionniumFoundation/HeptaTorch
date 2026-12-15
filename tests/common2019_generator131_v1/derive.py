"""Explicit whole-file successor derivations of every original Generator131 gate."""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import types
from current_runtime_generator_fixtures import verify_qualifier as original_verify
from current_runtime_fixtures import read, require

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
MANIFEST = "142425f3274074e5be358fb393432e0037ec0e29b0289ff37f690dac2cd3daa5"
BINDING = "21ce8bd3d6e199b5cccea496cf2795bef54928c6ab433db02dd1f9bc5ba63a9c"
ORIGINAL_READER = "aa62ed395d9b7744f9779e859d9f930f28d7072bc841f4de9c880fd62dfadec8"
HERE = Path(__file__).resolve().parent
OLD = {
    "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c": SOURCE,
    "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5": IMAGE,
    "a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85": MANIFEST,
    "ca188c5c0a81ab086b658a4e2b86d15be38e8a89d41e81d940453f9ee994cece": BINDING,
    "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e":
        "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
    "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7":
        "5d57806d400c6d961a0db6233c6b778958c58c4cbe5401cad835c8bbd211ae88",
    "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16":
        "ab88b780892a329d0ebca8b8e43302196018c8362db83a1caec08f80fdbbd24a",
}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def bodies(raw):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

class Edit:
    def __init__(self,raw):
        self.original=raw
        self.text=raw.decode()
        self.rows=[]
    def one(self,before,after,count=1):
        require(self.text.count(before)==count and before!=after and after not in self.text,
                "exact unique complete successor edit: "+before[:100])
        self.text=self.text.replace(before,after)
        self.rows.append(dict(before=before,after=after,count=count))
    def label(self,before,after):
        pieces=re.split(r"([0-9a-f]{64})",self.text)
        count=sum(x.count(before) for x in pieces[::2])
        require(count>0 and not any(after in x for x in pieces[::2]),"exact non-digest scope labels")
        for i in range(0,len(pieces),2):
            pieces[i]=pieces[i].replace(before,after)
        self.text="".join(pieces)
        self.rows.append(dict(before=before,after=after,count=count,non_digest_only=True))
    def done(self,expected_functions):
        result=self.text.encode()
        inverse=self.text
        for edit in reversed(self.rows):
            if edit.get("non_digest_only"):
                pieces=re.split(r"([0-9a-f]{64})",inverse)
                require(sum(p.count(edit["after"]) for p in pieces[::2])==edit["count"],"whole label inverse")
                for i in range(0,len(pieces),2):
                    pieces[i]=pieces[i].replace(edit["after"],edit["before"])
                inverse="".join(pieces)
            else:
                require(inverse.count(edit["after"])==edit["count"],"whole exact source inverse count")
                inverse=inverse.replace(edit["after"],edit["before"])
        require(inverse.encode()==self.original,"whole original source bytes restored")
        a,b=bodies(self.original),bodies(result)
        changed={n for n in a if a[n]!=b[n]}
        require(a.keys()==b.keys() and changed==set(expected_functions),"only declared complete function changes")
        return result,dict(original_sha256=sha(self.original),derived_sha256=sha(result),
            original_bytes=len(self.original),derived_bytes=len(result),edits=self.rows,
            changed_function_ASTs=sorted(changed),whole_file_inverse_exact=True)

def derive_files(parent,inputs=None):
    parent=Path(parent).resolve(strict=True)
    original_proof=original_verify(parent,inputs)
    old_manifest=json.loads(read(parent/"package-manifest.json",inputs=inputs))
    old={name:read(parent/name,pin["sha256"],inputs) for name,pin in old_manifest["files"].items()}
    old["package-manifest.json"]=read(parent/"package-manifest.json",inputs=inputs)
    modes={name:pin["mode"] for name,pin in old_manifest["files"].items()}
    modes["package-manifest.json"]=stat.S_IMODE((parent/"package-manifest.json").stat().st_mode)
    output={"parent800/"+name:raw for name,raw in old.items()}
    output.update({name:raw for name,raw in old.items() if name!="package-manifest.json"})
    output_modes={"parent800/"+name:mode for name,mode in modes.items()}
    output_modes.update({name:mode for name,mode in modes.items() if name!="package-manifest.json"})
    changes={}
    e=Edit(old["admission.py"])
    for before,after in OLD.items():
        e.one(before,after)
    e.label("800","2019")
    e.one("binding_path=args.repository/'tests/current_runtime_generator_binding.py'",
          "binding_path=args.repository/'tests/common2019_generator131_v1/binding.py'")
    e.one("receipt['units_planned']==15","receipt['units_planned']==37")
    e.one("len(receipt['units'])==15","len(receipt['units'])==37")
    e.one("struct.pack('<3Q',15,4,0)","struct.pack('<3Q',37,4,0)")
    e.one("'core_functions':2019,'units':15,'actual_cold_processes':16",
          "'core_functions':2019,'units':37,'actual_cold_processes':38")
    e.one("receipt['limits']==builder.LIMITS","receipt['limits']==dict(builder.LIMITS,link_bytes=33554432)")
    start=e.text.index("    tool=args.tool_build.resolve(strict=True)\n")
    stop=e.text.index("    stack=args.stack_build.resolve(strict=True)\n",start)
    old_block=e.text[start:stop]
    new_block=("    # Explicit dependency replacement: current full2019 reader binds the production\n"
               "    # entropy linker. The two ABI probe tools come from the complete actual input32 cold pair.\n"
               "    tools,tool_raw=binding.bind_tools(args,inputs)\n")
    e.one(old_block,new_block)
    e.one("'entropy_tool_build_sha256':sha(tool_raw)","'abi_probe_tool_pair_sha256':sha(tool_raw)")
    output["admission.py"],changes["admission.py"]=e.done({"admit"})
    e=Edit(old["run.py"])
    e.label("800","2019")
    e.one("current15","current37",2)
    output["run.py"],changes["run.py"]=e.done({"package","tensor_owner","entry59","main"})
    e=Edit(old["processes.py"])
    e.one("current15","current37",2)
    e.one("need(len(self.objects)==15,'full15 actual objects required by original entry qualification')",
          "need(len(self.objects)==37,'full37 actual objects required by original entry qualification')")
    output["processes.py"],changes["processes.py"]=e.done({"ToolAudit"})
    e=Edit(old["test_entry.py"])
    for before in ("0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7",
                   "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16"):
        e.one(before,OLD[before])
    output["test_entry.py"],changes["test_entry.py"]=e.done(set())
    adaptation=json.loads(old["adaptation.json"])
    row=adaptation["files"]["test_entry.py"]
    row["changes"]+=changes["test_entry.py"]["edits"]
    row["derived_sha256"]=sha(output["test_entry.py"])
    if "derived_bytes" in row:row["derived_bytes"]=len(output["test_entry.py"])
    output["adaptation.json"]=encoded(adaptation)
    binding=read(HERE/"binding.py",BINDING,inputs)
    original_reader=read(HERE.parent/"current_runtime_generator131.py",ORIGINAL_READER,inputs)
    e=Edit(original_reader)
    e.label("800","2019")
    e.one("from current_runtime_generator_fixtures import verify_qualifier, QUALIFIER_MANIFEST",
          "from common2019_generator131_v1.derive import verify_qualifier\n"
          "from current_runtime_generator_fixtures import QUALIFIER_MANIFEST")
    e.one(list(OLD)[0],SOURCE);e.one(list(OLD)[1],IMAGE)
    e.one("current15","current37",10)
    e.one("len(objects) == 15","len(objects) == 37")
    output["original_reader.py"],changes["original_reader.py"]=e.done(
        {"tensor_owner","audit_generator_reports","verify_current_object_links"})
    output_modes["original_reader.py"]=0o644
    # Both source functions remain exactly original except their declared
    # profile/tool identities. All 59 ABI cases and original24/11/37 values stay intact.
    for name in ("pytorch_cpu_generator_oracle.py","qualify.py","client.py","reference.py",
                 "reference.cpp","controls.py","observe.py","probe.hia"):
        require(output[name]==old[name],"entire original program and every numerical/Owner predicate")
    proof=dict(schema="heptatorch.common2019.generator131.original-source-inverses.v1",
        original800_manifest_sha256=sha(old["package-manifest.json"]),
        actual_current_source_sha256=SOURCE,actual_current_native_sha256=IMAGE,
        current_manifest_sha256=MANIFEST,current_binding_sha256=sha(binding),
        changes=changes,original_case_denominators=dict(oracle24=24,native11=11,entry59=59,dispatch=37),
        original_persistent_sessions=37,original94_plus_dispatch37_preserved=True,
        full_original_parent800_and_740_sources_retained=True,
        explicit_dependency_replacements=["full2019 ancestry and117 artifacts instead of historical800 build",
            "actual two input32 ABI tools instead of original input8 tools; original ABI predicates unchanged"],
        original_native_PASS_or_build_receipts_substituted=False,native_executed=False,Torch_executed=False)
    output["current2019-profile-inverse.json"]=encoded(proof)
    output_modes["current2019-profile-inverse.json"]=0o644
    manifest=dict(schema="heptatorch.generator2019-original-qualification-source.v1",
        source_sha256=SOURCE,native_sha256=IMAGE,
        files={name:dict(bytes=len(raw),sha256=sha(raw),mode=output_modes[name])
               for name,raw in sorted(output.items())},
        source_profile_inverse_sha256=sha(output["current2019-profile-inverse.json"]),
        parent800_manifest_sha256=sha(old["package-manifest.json"]),
        original_cases_and_controls_unchanged=True)
    return output,output_modes,manifest,proof,original_proof

def verify_qualifier(package,inputs=None):
    package=Path(package).resolve(strict=True)
    files,modes,manifest,proof,parent=derive_files(package/"parent800",inputs)
    raw=read(package/"package-manifest.json",inputs=inputs)
    require(json.loads(raw)==manifest,"complete actual2019 derived qualifier manifest")
    actual={str(p.relative_to(package)) for p in package.rglob("*") if p.is_file()}
    require(actual==set(files)|{"package-manifest.json"},"whole original and derived source census")
    for name,expected in files.items():
        path=package/name
        require(read(path,sha(expected),inputs)==expected and stat.S_IMODE(path.stat().st_mode)==modes[name],
                "whole actual executed source, byte inverse and original mode: "+name)
    return dict(manifest_sha256=sha(raw),source_inverse=proof,parent800_source_inverse=parent,
                original_cases_and_controls_unchanged=True)

def restore(parent,destination,inputs=None):
    destination=Path(destination)
    require(not destination.exists(),"fresh immutable current2019 qualifier package")
    files,modes,manifest,proof,parent_proof=derive_files(parent,inputs)
    destination.mkdir(parents=True,exist_ok=False)
    for name,raw in files.items():
        p=destination/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(modes[name])
    (destination/"package-manifest.json").write_bytes(encoded(manifest))
    return verify_qualifier(destination,inputs)
