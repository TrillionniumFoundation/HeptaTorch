#!/usr/bin/env python3
"""Admit exact2350 while retaining all776 original typed ReLU comparisons and complete replay."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
IMAGE_PATH=HERE.parent/"triangle_write_views_original35_v1/image.py"
IMAGE_SHA="6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
spec=importlib.util.spec_from_file_location("typedrelu776_exact2350_image",IMAGE_PATH)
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

PINS.update({
 "tests/half_neg/run.py":"f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2",
 "tests/half_neg/cases.py":"643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69",
 "tests/half_neg/reference.py":"b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf",
 "tests/half_neg/__init__.py":"f02584b81106f7440ca54bf8f59beb9a3e05feb8c1123964325d5e946b839163",
 "tools/current_runtime/qualification.py":"f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"
})
PINS.update({
  "tests/wide_neg/__init__.py": "01ea777820ede90061e80091e3f765f6eac9844d2c43d60dab95dcb3c48a2ba6",
  "tests/wide_neg/cases.py": "5796a0561637004f3cd5a5ac16cc0612e0ed51bd0c381c0440c2ced666ec0b84",
  "tests/wide_neg/reference.py": "b40d811d0d3a030f45a8d086b6cf7df1e549cb1be778a6f7ea430346ec342ba3",
  "tests/wide_neg/run.py": "2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f",
  "tests/typed_relu/__init__.py": "838cea508ffc398ae7319d22d3666cea7a0a06050b24fc67aa025d1d43d2a481",
  "tests/typed_relu/cases.py": "385968517dbd6f5ecd5606384fb8b8920544e0195fc4bf349dc0df76524538ac",
  "tests/typed_relu/reference.py": "f0ecb1e92449743714c24d7ef50ede74477075c3298fbde3426e397617ef4b26",
  "tests/typed_relu/run.py": "4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf",
  "tools/current_runtime/typed_relu_observer_transition.py": "eb68d911cead9b15f5d720b8c4ceb14832494a204ebd2f69ab6e01a785a8de40",
  "tools/current_runtime/typed_relu_observer_delta.json": "e0f5dc30b0489e917427779eb095ad3a5178631440c251c79100c09259e97c9f",
  "tools/current_runtime/half_addsub_observer_transition.py": "6fd57a6a8ac2afc8965089eae04e26b4e392611a78f6ffa764e9496534367621",
  "tests/current_runtime_typed_relu_controls.py": "b0cdca3b07c72023388622bb7499bfc487333c91c1eabf97a53c2b214d1d92e6"
})
NEW_MODULE=b'''def module(path,name,bind):
    if Path(path).resolve()==(ROOT/'tools/current_runtime/qualification.py').resolve():
        bind(path)
        require(name in ('typed_relu_readback_build','typed_relu_build'),
            'only the two original Typed_ReLU build admission calls are redirected')
        return EXACT_QUALIFICATION
    bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value
'''

def derive(repository):
    path=Path(repository)/"tests/typed_relu/run.py"
    raw=base.read(path,PINS["tests/typed_relu/run.py"])
    body,proof=base.edited(raw,[(base.function_span(raw,"module"),NEW_MODULE.rstrip(b"\n"),1,
        "only dynamic build admission uses the entire exact2350 pair and complete800 source inverse")],
        allowed_functions={"module"})
    base.need(raw[raw.index(b"class Observer("):raw.index(b"\ndef factory_packet(")]
        ==body[body.index(b"class Observer("):body.index(b"\ndef factory_packet(")],
        "the complete original Observer class bytes are unchanged")
    for name in ("read_reference","compare","qualify","main","factory_packet"):
        base.need(base.function_span(raw,name)==base.function_span(body,name),
            "whole original Typed_ReLU numerical reference native and pure function unchanged: "+name)
    proof.update(original_path="tests/typed_relu/run.py",source_sha256=image.SOURCE,
        native_sha256=image.IMAGE,original776_cases_unchanged=True,
        all_expected_Typed_ReLU_bits_including_NaN_unchanged=True,
        every_original_numeric_owner_lifetime_error_and_process_predicate_unchanged=True,
        previous_PASS_transferred=False)
    return body,proof

def planned(repository):
    body,proof=image.derive()
    rows={"exact2350-derived-profile.py":body,"exact2350-profile-inverse.json":image.json_bytes(proof)}
    body,proof=derive(repository)
    rows.update({"typedrelu776-original-run.py":body,"typedrelu776-original-run-inverse.json":image.json_bytes(proof)})
    return rows

def install(config_path):
    import types
    admission=image.install(config_path);profile=admission.Profile(config_path);config=profile.config
    for name,raw in planned(profile.repository).items():
        pin=config["executed_derivations"][name];path=Path(pin["path"]).resolve(strict=True)
        base.need(path==Path(config["derivations_directory"]).resolve(strict=True)/name
            and base.identity(raw)=={k:pin[k] for k in ("bytes","sha256")}
            and base.read(path,pin["sha256"])==raw and config["producers"][str(path)]==base.identity(raw),
            "complete regenerated Typed_ReLU source and strict2350 admission")
        profile.retain(name,raw)
    for relative,pin in PINS.items():base.read(profile.repository/relative,pin)
    sys.path.insert(0,str(profile.repository/"tests"))
    numeric_folder=profile.repository/"tests/numeric_predicates"
    numeric=base.module(base.read(numeric_folder/"__init__.py",PINS["tests/numeric_predicates/__init__.py"]),
        numeric_folder/"__init__.py","numeric_predicates",dict(__path__=[str(numeric_folder)],__package__="numeric_predicates"))
    for name in ("cases","evidence","native","run"):
        component=base.module(base.read(numeric_folder/(name+".py"),PINS["tests/numeric_predicates/"+name+".py"]),
            numeric_folder/(name+".py"),"numeric_predicates."+name,dict(__package__="numeric_predicates"))
        setattr(numeric,name,component)
    folder=profile.repository/"tests/typed_relu"
    package=base.module(base.read(folder/"__init__.py",PINS["tests/typed_relu/__init__.py"]),
        folder/"__init__.py","typed_relu",dict(__path__=[str(folder)],__package__="typed_relu"))
    package.cases=base.module(base.read(folder/"cases.py",PINS["tests/typed_relu/cases.py"]),
        folder/"cases.py","typed_relu.cases",dict(__package__="typed_relu"))
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        base.need(result["source_sha256"]==image.SOURCE and result["native_sha256"]==image.IMAGE
            and result["functions"]==2350 and len(result["units"])==42,
            "entire actual2350 paired source ELF products and process admission")
        unused,inverse=profile.restore_800(bind(Path(build)/"runtime.hepta",image.SOURCE),bind)
        base.need(inverse["whole_inverse_exact"] is True and inverse["complete_successor_roundtrip"] is True
            and inverse["actual_functions"]==2350 and inverse["historical_functions"]==800,
            "whole actual2350 to original800 source inverse")
        profile.retain("typedrelu776-complete800-inverse.json",image.json_bytes(inverse))
        for relative,pin in PINS.items():bind(profile.repository/relative,pin)
        profile.bind_producers(bind)
        return result
    driver=base.module(derive(profile.repository)[0],folder/"run.py","typed_relu.run",
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),__package__="typed_relu"))
    package.run=driver
    return admission,profile,driver,package,numeric.native

def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config",type=Path,required=True)
    args,rest=parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "all original Typed_ReLU predicates enabled with isolated host imports")
    admission,profile,driver,reference,native=install(args.admission_config)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result

if __name__=="__main__":raise SystemExit(main())
