#!/usr/bin/env python3
"""Exact2662 admission for all2514 original Half arithmetic recipes.

The complete original numerical, Owner and error predicates stay enabled.
Six historical unknown-opcode125 request sites use the explicitly versioned
unknown-opcode65535 contract; every expected status4/rollback predicate is
unchanged. Original source bytes and the old contract remain frozen.
"""
import argparse
import ast
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
IMAGE_PATH=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
IMAGE_SHA="259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec=importlib.util.spec_from_file_location("half2514_exact2662_image",IMAGE_PATH)
image=importlib.util.module_from_spec(spec);sys.modules[spec.name]=image;spec.loader.exec_module(image)
base=image.base;base.read(IMAGE_PATH,IMAGE_SHA)
_verify_path=HERE/"verify_successor.py"
_verify_spec=importlib.util.spec_from_file_location("half2514_current_whole_source_inverse",_verify_path)
verify_successor=importlib.util.module_from_spec(_verify_spec);_verify_spec.loader.exec_module(verify_successor)
FAMILIES={"half_mul":312,"half_addsub":1006,"half_div":1196}
ORDER=("half_div","half_addsub","half_mul")
UNKNOWN_SITES={"half_mul":1,"half_addsub":3,"half_div":2}
PINS={
    "tests/numeric_predicates/cases.py": "e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694",
    "tests/numeric_predicates/evidence.py": "a3d39ee66d5511d49bb484bc9b95a131504085679546d25266b281e26b879c84",
    "tests/numeric_predicates/native.py": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d",
    "tests/numeric_predicates/reference.py": "3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd",
    "tests/numeric_predicates/run.py": "e9fe4a7361cef25aca14c24ecd17c5413f058e5ccb3c35190d66b0be3b479991",
    "tests/numeric_predicates/__init__.py": "7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f",
    "tests/half_logical/__init__.py": "4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb",
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/half_logical/reference.py": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/pytorch_oracle.py": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "tools/current_runtime/qualification.py": "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6",
    "tests/half_mul/run.py": "57ddd2bb858ff062e6a35633ec265a44f72a03de64f091beccdf078c35d146df",
    "tests/half_addsub/run.py": "eeb053e4f9e3d9526693ecb80149b370000fc5ecd43ee808e5fbf2b916e9ce75",
    "tests/half_div/run.py": "0af272b169d22aeab9e3faf7d8b69a130b339d3b3b4dd5ea36140e30c7397454",
    "tests/half_mul/cases.py": "79a9aed4d13720fde5a811121375c0ef8056a7a409a2352ea68c4a7af35a3c6a",
    "tests/half_mul/reference.py": "33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b",
    "tests/half_mul/legacy_controls.py": "4fd1aba5f2340d8e96b43ef60b8d67d385c65113e701270018795c76241d5ddf",
    "tests/half_mul/__init__.py": "81379faa2e5c2e58e1a16125fb06f0cb489292c6113f67065fad1ecd8c8744c6",
    "tests/half_addsub/cases.py": "81baae1aba19585dadded41f4724ad22ff26bf776bce436ebc74a7c285b1742b",
    "tests/half_addsub/reference.py": "32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9",
    "tests/half_addsub/__init__.py": "e10a4e35dcc20aa0abdcb8dc5cf71a456c01e793ff7f911b3bef3fd5a63fba4d",
    "tests/half_div/cases.py": "a07e1d8c3550fddcb248bca6e3692ffaa68d7be34ac1c9cee20f7eaff71ef0f8",
    "tests/half_div/reference.py": "d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66",
    "tests/half_div/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "tests/current_runtime_half_div_controls.py": "b430bcb961781757c84cb5df3adba4c720de1294688a280cb4ad87bf8fae51d8"
}

def span(raw,name):
    matches=[node for node in ast.parse(raw).body
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name==name]
    base.need(len(matches)==1,"one whole original definition: "+name)
    node=matches[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])

def predicates(raw):
    result={}
    for node in ast.parse(raw).body:
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name!="module":
            calls=[ast.dump(call,include_attributes=False) for call in ast.walk(node)
                if isinstance(call,ast.Call) and
                ((isinstance(call.func,ast.Name) and call.func.id=="require") or
                 (isinstance(call.func,ast.Attribute) and call.func.attr=="check"))]
            result[node.name]=calls
    return result

def derive(repository,family):
    base.need(family in FAMILIES,"one exact original arithmetic family")
    path=Path(repository)/"tests"/family/"run.py"
    raw=base.read(path,PINS["tests/"+family+"/run.py"])
    new_module=("def module(path,name,bind):\n"
        "    if Path(path).resolve()==(ROOT/'tools/current_runtime/qualification.py').resolve():\n"
        "        bind(path)\n"
        "        require(name in ('"+family+"_readback_build','"+family+"_build'),\n"
        "            'only the two original arithmetic build admission calls are redirected')\n"
        "        return EXACT_QUALIFICATION\n"
        "    bind(path);spec=importlib.util.spec_from_file_location(name,path)\n"
        "    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)\n"
        "    return value\n").encode()
    edits=[(span(raw,"module"),new_module,1,
        "only complete exact2662 paired-image build admission is redirected")]
    edits.append((b"(125,left)",b"(65535,left)",1,
        "declared versioned unknown instruction; expected status4 and complete Owner rollback unchanged"))
    changed={"module","compare"}
    if family in ("half_addsub","half_div"):
        count=2 if family=="half_addsub" else 1
        edits.append((b"struct.pack('<8Q',125,n.wire.reference(1),0,0,0,0,0,0)",
            b"struct.pack('<8Q',65535,n.wire.reference(1),0,0,0,0,0,0)",count,
            "same-frame unknown suffix uses65535; original packet lengths, statuses and rollback assertions unchanged"))
        changed.add("factory_packet")
        if family=="half_addsub":changed.add("legacy_fe_packet")
    body,proof=base.edited(raw,edits,allowed_functions=changed)
    for name in ("Observer","read_reference","qualify","main","require"):
        base.need(span(raw,name)==span(body,name),
            "entire original arithmetic definition unchanged: "+family+"/"+name)
    base.need(predicates(raw)==predicates(body),
        "every original numerical Owner error assertion AST is unchanged")
    base.need(sum(row[2] for row in edits[1:])==UNKNOWN_SITES[family],
        "all and only six declared historical unknown suffix sites")
    proof.update(schema="heptatorch.exact2662.half2514.original-driver-inverse.v1",
        original_path="tests/"+family+"/run.py",family=family,original_cases=FAMILIES[family],
        source_sha256=image.SOURCE,native_sha256=image.IMAGE,
        original_case_recipes_expected_values_NaN_bits_unchanged=True,
        all_original_check_and_require_ASTs_unchanged=True,
        whole_original_reference_qualify_main_Observer_unchanged=True,
        build_admission_changed_functions=["module"],
        versioned_request_control_changed_functions=sorted(changed-{"module"}),
        historical_unknown_opcode=125,current_unknown_opcode=65535,
        versioned_unknown_request_sites=UNKNOWN_SITES[family],
        all_error_codes_and_complete_Owner_rollback_assertions_unchanged=True,
        historical_unknown125_executed_in_this_qualification=False,
        unchanged_historical125_contract_PASS_claimed=False,
        original_reference_ROOT_paths_PID_argv_and_physical_inventory_unmodified=True,
        reference_context_or_hardcoded_2019_paths_used=False,previous_PASS_transferred=False)
    return body,proof

def planned(repository):
    verify_successor.verify()
    body,proof=image.derive()
    rows={"exact2662-derived-profile.py":body,"exact2662-profile-inverse.json":image.json_bytes(proof)}
    for family in ORDER:
        body,proof=derive(repository,family)
        rows[family+"-original-run.py"]=body
        rows[family+"-original-run-inverse.json"]=image.json_bytes(proof)
    return rows

def install(config_path,family):
    verify_successor.verify()
    import types
    base.need(family in FAMILIES,"exact arithmetic population selected")
    admission=image.install(config_path);profile=admission.Profile(config_path);config=profile.config
    for name,raw in planned(profile.repository).items():
        pin=config["executed_derivations"][name];path=Path(pin["path"]).resolve(strict=True)
        base.need(path==Path(config["derivations_directory"]).resolve(strict=True)/name
            and base.identity(raw)=={k:pin[k] for k in ("bytes","sha256")}
            and base.read(path,pin["sha256"])==raw and config["producers"][str(path)]==base.identity(raw),
            "every complete regenerated arithmetic source and strict2662 admission")
        profile.retain(name,raw)
    for name,pin in PINS.items():base.read(profile.repository/name,pin)
    sys.path.insert(0,str(profile.repository/"tests"))
    numeric_folder=profile.repository/"tests/numeric_predicates"
    numeric=base.module(base.read(numeric_folder/"__init__.py",PINS["tests/numeric_predicates/__init__.py"]),
        numeric_folder/"__init__.py","numeric_predicates",dict(__path__=[str(numeric_folder)],__package__="numeric_predicates"))
    for name in ("cases","evidence","native","run"):
        component=base.module(base.read(numeric_folder/(name+".py"),PINS["tests/numeric_predicates/"+name+".py"]),
            numeric_folder/(name+".py"),"numeric_predicates."+name,dict(__package__="numeric_predicates"))
        setattr(numeric,name,component)
    packages={}
    for name in ORDER:
        folder=profile.repository/"tests"/name
        package=base.module(base.read(folder/"__init__.py",PINS["tests/"+name+"/__init__.py"]),
            folder/"__init__.py",name,dict(__path__=[str(folder)],__package__=name))
        package.cases=base.module(base.read(folder/"cases.py",PINS["tests/"+name+"/cases.py"]),
            folder/"cases.py",name+".cases",dict(__package__=name))
        base.need(len(package.cases.CASES)==FAMILIES[name],"whole frozen case population")
        packages[name]=package
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        base.need(result["source_sha256"]==image.SOURCE and result["native_sha256"]==image.IMAGE
            and result["functions"]==2662 and len(result["units"])==51,
            "entire actual2662 paired source ELF products and processes")
        unused,inverse=profile.restore_800(bind(Path(build)/"runtime.hepta",image.SOURCE),bind)
        base.need(inverse["whole_inverse_exact"] is True and inverse["complete_successor_roundtrip"] is True
            and inverse["actual_functions"]==2662 and inverse["historical_functions"]==800,
            "whole actual2662 to original800 source inverse")
        profile.retain("half2514-complete800-inverse.json",image.json_bytes(inverse))
        for relative,pin in PINS.items():bind(profile.repository/relative,pin)
        profile.bind_producers(bind)
        return result
    folder=profile.repository/"tests"/family
    driver=base.module(derive(profile.repository,family)[0],folder/"run.py",family+".run",
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),__package__=family))
    packages[family].run=driver
    return admission,profile,driver,packages[family],numeric.native

def main():
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    parser.add_argument("--admission-config",type=Path,required=True)
    parser.add_argument("--family",choices=tuple(FAMILIES),required=True)
    args,rest=parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "every original arithmetic predicate enabled with isolated host imports")
    admission,profile,driver,reference,native=install(args.admission_config,args.family)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result

if __name__=="__main__":raise SystemExit(main())
