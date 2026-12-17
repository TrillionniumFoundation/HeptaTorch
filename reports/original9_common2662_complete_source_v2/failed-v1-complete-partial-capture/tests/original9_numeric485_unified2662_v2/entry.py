#!/usr/bin/env python3
"""Admit exact2662 with every original485 numerical case and an explicit current dispatch successor."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
_CURRENT_GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
_successor_spec=importlib.util.spec_from_file_location('numeric485_preserved_current_dispatch_deriver',HERE/'predecessor-current-dispatch/derive.py')
SUCCESSOR_DERIVER=importlib.util.module_from_spec(_successor_spec);_successor_spec.loader.exec_module(SUCCESSOR_DERIVER)
IMAGE_PATH=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
IMAGE_SHA="259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec=importlib.util.spec_from_file_location("numeric485_exact2662_image",IMAGE_PATH)
image=importlib.util.module_from_spec(spec);sys.modules[spec.name]=image;spec.loader.exec_module(image)
base=image.base;base.read(IMAGE_PATH,IMAGE_SHA)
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
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
}
NEW_PROFILE=b'''def profile(repository,build,build_sha,inputs):
    result=EXACT_PROFILE.admit_build(build,inputs.bind,build_sha)
    require(result['source_sha256']==EXACT_PROFILE.SOURCE and result['native_sha256']==EXACT_PROFILE.IMAGE
        and result['functions']==2662 and len(result['units'])==51,
        'whole actual2662 paired source ELF product and process admission')
    old,inverse=EXACT_PROFILE.restore_800(inputs.bind(build/'runtime.hepta',EXACT_PROFILE.SOURCE),inputs.bind)
    require(inverse['whole_inverse_exact'] is True and inverse['complete_successor_roundtrip'] is True
        and inverse['actual_functions']==2662 and inverse['historical_functions']==800,
        'whole actual2662 to original800 source inverse')
    EXACT_PROFILE.retain('numeric485-complete800-inverse.json',EXACT_IMAGE.json_bytes(inverse))
    for relative,pin in EXACT_SOURCE_PINS.items():
        inputs.bind(repository/relative,pin)
    EXACT_PROFILE.bind_producers(inputs.bind)
    return result
'''

def derive(repository):
    path=Path(repository)/"tests/numeric_predicates/run.py"
    raw=base.read(path,PINS["tests/numeric_predicates/run.py"])
    body,proof=base.edited(raw,[(base.function_span(raw,"profile"),NEW_PROFILE.rstrip(b"\n"),1,
        "admit the complete actual2662 pair and reconstruct all800 original source functions"),
        (b"additional_packet_controls=56",b"additional_packet_controls=57",1,"explicit 57-control current dispatch contract"),
        (b"old_dispatcher_preserved=True",b"old_dispatcher_preserved=False, explicit_current_dispatch_successor=True, original_refusal_gate_reclassified=False",1,"retain the original refusal OPEN result")],
        allowed_functions={"profile","qualify"})
    for name in ("main",):
        base.need(base.function_span(raw,name)==base.function_span(body,name),
            "whole original numerical native and physical replay function unchanged: "+name)
    proof.update(original_path="tests/numeric_predicates/run.py",source_sha256=image.SOURCE,
        native_sha256=image.IMAGE,original_485_numerical_cases_unchanged=True,
        original_numerical_Owner_and_remaining_error_predicates_unchanged=True,
        packet_control_contract_changed_explicitly=True,packet_controls=57,
        original_refusal_gate_reclassified=False,previous_PASS_transferred=False)
    return body,proof

def planned(repository):
    body,proof=image.derive()
    rows={"exact2662-derived-profile.py":body,"exact2662-profile-inverse.json":image.json_bytes(proof)}
    body,proof=derive(repository)
    rows.update({"numeric485-original-run.py":body,"numeric485-original-run-inverse.json":image.json_bytes(proof)})
    native_body,native_proof=SUCCESSOR_DERIVER.derive("native",repository)
    rows.update({"numeric485-current-dispatch-native.py":native_body,
        "numeric485-current-dispatch-native-inverse.json":image.json_bytes(native_proof)})
    return rows

def install(config_path):
    admission=image.install(config_path);profile=admission.Profile(config_path);config=profile.config
    for name,raw in planned(profile.repository).items():
        pin=config["executed_derivations"][name];path=Path(pin["path"]).resolve(strict=True)
        base.need(path==Path(config["derivations_directory"]).resolve(strict=True)/name
            and base.identity(raw)=={k:pin[k] for k in ("bytes","sha256")}
            and base.read(path,pin["sha256"])==raw and config["producers"][str(path)]==base.identity(raw),
            "complete regenerated exact numeric485 admission")
        profile.retain(name,raw)
    for relative,pin in PINS.items():base.read(profile.repository/relative,pin)
    sys.path.insert(0,str(profile.repository/"tests"))
    folder=profile.repository/"tests/numeric_predicates"
    package=base.module(base.read(folder/"__init__.py",PINS["tests/numeric_predicates/__init__.py"]),
        folder/"__init__.py","numeric_predicates",dict(__path__=[str(folder)],__package__="numeric_predicates"))
    for name in ("cases","evidence","native"):
        component_raw=base.read(folder/(name+".py"),PINS["tests/numeric_predicates/"+name+".py"])
        if name=="native":component_raw=SUCCESSOR_DERIVER.derive("native",profile.repository)[0]
        component=base.module(component_raw,folder/(name+".py"),"numeric_predicates."+name,
            dict(__package__="numeric_predicates"))
        setattr(package,name,component)
    driver=base.module(derive(profile.repository)[0],folder/"run.py","numeric_predicates.run",
        dict(EXACT_PROFILE=profile,EXACT_IMAGE=image,EXACT_SOURCE_PINS=PINS,__package__="numeric_predicates"))
    package.run=driver
    return admission,profile,driver,package.evidence,package.native

def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config",type=Path,required=True)
    args,rest=parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "isolated original assertions enabled")
    admission,profile,driver,evidence,native=install(args.admission_config)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result
if __name__=="__main__":raise SystemExit(main())
