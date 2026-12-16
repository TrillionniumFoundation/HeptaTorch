#!/usr/bin/env python3
"""Admit exact2350 while retaining all5088 original same public F64 arithmetic comparisons and complete replay."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
IMAGE_PATH=HERE.parent/"triangle_write_views_original35_v1/image.py"
IMAGE_SHA="6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
spec=importlib.util.spec_from_file_location("same5088_exact2350_image",IMAGE_PATH)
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
  "tests/public_f64_arithmetic/run.py": "3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b",
  "tests/public_f64_arithmetic/cases.py": "68aba41765e05a925bf29dc53f28503bc180a211d094ccaf8c923596aee04d87",
  "tests/public_f64_arithmetic/reference.py": "6d7972a92978f6319cb69a4ba08ad3edfa4a8ee8bfcba0143b0773728e2a1664",
  "tests/public_f64_arithmetic/__init__.py": "5fb6365ecc9b87ede4ba5db6ab0e7eb42d093dd140f42c7753061bca5643b34b",
  "tools/current_runtime/same_f64_arithmetic_observer_transition.py": "3d5ae9e3099112a5c7730f0a15bfc49e6b212098d407f0d9ef913bb50cc2ee3e",
  "tools/current_runtime/same_f64_arithmetic_observer_delta.json": "f4eb2011b3aaf98877cf8994b7dd011b9d8c7146bb8bc1e281210aafc509cebb",
  "tools/current_runtime/public_f64_arithmetic_observer_transition.py": "aeeccf1923a5a964bbffac35c8d2bc68b0d6feeb20f73529aaf34498310b559e",
  "tools/current_runtime/public_f64_arithmetic_observer_delta.json": "dc6480d2c185415f921d9a4d3cd58c5adb4de2b024202de839a23b88cdc2426f",
  "tools/current_runtime/typed_relu_admission_observer_transition.py": "eb6a71f9c084b9fcdd8f6f6cbd43640f449db68274c312fa810115c513d8e911",
  "tools/current_runtime/typed_relu_admission_observer_delta.json": "866bd11ce2ed420e968a88521877e256b70f3b2d56045fc542b5075226ce5c51",
  "tools/current_runtime/index_signbit_admission_transition.py": "8420096e741057a295e32ca1858a6d1079e20b4521136b76e92db388f26c1117",
  "tools/current_runtime/index_signbit_admission_delta.json": "58a6cb8cbc80a045350110c4af311c736da369837dbd63876dac87c4145bb5fb",
  "tools/current_runtime/qualification.py": "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6",
  "tools/current_runtime/source/runtime.hepta": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
  "tests/same_f64_arithmetic/run.py": "b85c19db360a112650cde116b1de3790702a0a940b82465e5511045091063d5f",
  "tests/current_runtime_f64_neg_successor.py": "e5fec5f377bf36446b7480b9f58e82babedbf529c65d67a926960e8388f651da",
  "tools/current_runtime/index_signbit_source_transition.py": "c1761c7958d0a536d9c61f3b181a1d59d633fc3c21583b295cd37d35cb88bfee",
  "tools/current_runtime/index_signbit_source_delta.json": "2f6d013eb9ca2a77dbe399bfbc14d9f417230fd89747bba73c0e034bcae7a8f1",
  "tools/current_runtime/typed_relu_source_transition.py": "d06390c160833aa829c1a65cffa5ed8698d7aa23b72675c2942fca006f5350f9",
  "tools/current_runtime/typed_relu_source_delta.json": "a49e5c1d51f0b2fe0b7be7e8296e56e123b45c0801b1ccfdd2e76c0b0050b956",
  "tools/current_runtime/same_f64_arithmetic_source_transition.py": "1bd1277cf08e9f6e31214f109777bee370964bf46cf079aa7017dbcf26c2ee7d",
  "tools/current_runtime/same_f64_arithmetic_source_delta.json": "c2b6de904d5442a0846f8035a9ee15e500d135c6e43ba0eb4acc790768a28e1e",
  "tools/current_runtime/public_f64_arithmetic_source_transition.py": "bfab0304ac467af58a3590a55ffd376b1bcc8cac0aefd4d4c80d08f344d9e1ec",
  "tools/current_runtime/public_f64_arithmetic_source_delta.json": "36104ee25d862ca7d36074e56952b81fcd93196ec38ea6643dad62b304eb926a",
  "tests/same_f64_arithmetic/cases.py": "3d93f6c0c8e0bda799fb5b4debb1a246f559edf7faf3e243d911286e04f9200a",
  "tests/same_f64_arithmetic/reference.py": "e9bff3a1a8b93771b375b84ae655728600b9ec54e155185f2faa1bf3be935bc5",
  "tests/same_f64_arithmetic/__init__.py": "a6dcddc48ca2370b1caf50c6065927e241493089d1494f131b479d3e3f7fcff1"
})
NEW_MODULE=b'''def module(path,name,bind):
    if Path(path).resolve()==(ROOT/'tools/current_runtime/qualification.py').resolve():
        bind(path)
        require(name in ('same_f64_arithmetic_readback_build','same_f64_arithmetic_build'),
            'only the two original same public F64 arithmetic build admission calls are redirected')
        return EXACT_QUALIFICATION
    bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value
'''

def derive(repository):
    path=Path(repository)/"tests/same_f64_arithmetic/run.py"
    raw=base.read(path,PINS["tests/same_f64_arithmetic/run.py"])
    body,proof=base.edited(raw,[
        (base.function_span(raw,"module"),NEW_MODULE.rstrip(b"\n"),1,
         "only dynamic build admission uses the entire exact2350 pair and complete800 source inverse"),
        (base.function_span(raw,"source_inverse"),b"def source_inverse(built,inputs):\n    return EXACT_SOURCE_INVERSE(built,inputs)",1,
         "whole actual2350 inverse binds the untouched historical800 source-admission function")],
        allowed_functions={"module","source_inverse"})
    for name in ("read_reference","factory_packet","allocation_control","compare","qualify","main"):
        base.need(base.function_span(raw,name)==base.function_span(body,name),
            "whole original same public F64 arithmetic numerical reference native and pure function unchanged: "+name)
    proof.update(original_path="tests/same_f64_arithmetic/run.py",source_sha256=image.SOURCE,
        native_sha256=image.IMAGE,original5088_cases_unchanged=True,
        all_expected_F64_bits_including_NaN_unchanged=True,
        every_original_numeric_owner_lifetime_error_and_process_predicate_unchanged=True,
        previous_PASS_transferred=False)
    return body,proof

def planned(repository):
    body,proof=image.derive()
    rows={"exact2350-derived-profile.py":body,"exact2350-profile-inverse.json":image.json_bytes(proof)}
    body,proof=derive(repository)
    rows.update({"same5088-original-run.py":body,"same5088-original-run-inverse.json":image.json_bytes(proof)})
    return rows

def install(config_path):
    import types
    admission=image.install(config_path);profile=admission.Profile(config_path);config=profile.config
    for name,raw in planned(profile.repository).items():
        pin=config["executed_derivations"][name];path=Path(pin["path"]).resolve(strict=True)
        base.need(path==Path(config["derivations_directory"]).resolve(strict=True)/name
            and base.identity(raw)=={k:pin[k] for k in ("bytes","sha256")}
            and base.read(path,pin["sha256"])==raw and config["producers"][str(path)]==base.identity(raw),
            "complete regenerated same public F64 arithmetic source and strict2350 admission")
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
    folder=profile.repository/"tests/same_f64_arithmetic"
    package=base.module(base.read(folder/"__init__.py",PINS["tests/same_f64_arithmetic/__init__.py"]),
        folder/"__init__.py","same_f64_arithmetic",dict(__path__=[str(folder)],__package__="same_f64_arithmetic"))
    package.cases=base.module(base.read(folder/"cases.py",PINS["tests/same_f64_arithmetic/cases.py"]),
        folder/"cases.py","same_f64_arithmetic.cases",dict(__package__="same_f64_arithmetic"))
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        base.need(result["source_sha256"]==image.SOURCE and result["native_sha256"]==image.IMAGE
            and result["functions"]==2350 and len(result["units"])==42,
            "entire actual2350 paired source ELF products and process admission")
        unused,inverse=profile.restore_800(bind(Path(build)/"runtime.hepta",image.SOURCE),bind)
        base.need(inverse["whole_inverse_exact"] is True and inverse["complete_successor_roundtrip"] is True
            and inverse["actual_functions"]==2350 and inverse["historical_functions"]==800,
            "whole actual2350 to original800 source inverse")
        profile.retain("same5088-complete800-inverse.json",image.json_bytes(inverse))
        for relative,pin in PINS.items():bind(profile.repository/relative,pin)
        profile.bind_producers(bind)
        return result
    original_driver=base.module(base.read(folder/"run.py",PINS["tests/same_f64_arithmetic/run.py"]),
        folder/"run.py","same5088_original800_source_admission",dict(__package__="same_f64_arithmetic"))
    def source_inverse(built,inputs):
        base.need(built["source_sha256"]==image.SOURCE and built["native_sha256"]==image.IMAGE,
            "source inverse belongs to the admitted actual2350 source and native image")
        actual=inputs.bind(profile.build_directory/"runtime.hepta",image.SOURCE)
        historical,complete=profile.restore_800(actual,inputs.bind)
        historical_path=profile.repository/"tools/current_runtime/source/runtime.hepta"
        base.need(historical==inputs.bind(historical_path,PINS["tools/current_runtime/source/runtime.hepta"])
            and complete["whole_inverse_exact"] is True and complete["complete_successor_roundtrip"] is True
            and complete["actual_functions"]==2350 and complete["historical_functions"]==800,
            "entire reconstructed historical800 equals the whole independently bound original800 source")
        historical_built=dict(built,source_sha256=base.sha(historical))
        original=original_driver.source_inverse(historical_built,inputs)
        base.need(original["source_sha256"]==base.sha(historical) and original["functions"]==800
            and original["whole_source_inverse_exact"] is True and original["whole_round_trip_exact"] is True,
            "complete untouched original800-to775-to773 source admission")
        return dict(schema="heptatorch.exact2350.same5088.complete-source-inverse.v1",
            source_sha256=image.SOURCE,native_sha256=image.IMAGE,functions=2350,
            complete2350_to800_inverse=complete,historical800_source_sha256=base.sha(historical),
            untouched_original800_predecessor_admission=original,
            historical_opcode125_refusal_claim_applies_only_to800=True,
            current_opcode125_refusal_qualification_transferred=False,
            original_numerical_Owner_error_process_and_case_predicates_unchanged=True,
            runtime_qualification_transferred=False)
    driver=base.module(derive(profile.repository)[0],folder/"run.py","same_f64_arithmetic.run",
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),
             EXACT_SOURCE_INVERSE=source_inverse,__package__="same_f64_arithmetic"))
    package.run=driver
    return admission,profile,driver,package,numeric.native

def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config",type=Path,required=True)
    args,rest=parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        "all original same public F64 arithmetic predicates enabled with isolated host imports")
    admission,profile,driver,reference,native=install(args.admission_config)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result

if __name__=="__main__":raise SystemExit(main())
