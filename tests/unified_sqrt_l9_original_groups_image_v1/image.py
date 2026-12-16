#!/usr/bin/env python3
"""Explicit common2662 full20 admission and whole original800 source recovery.

Each real isolated admission reexecutes all20 source inverses and reads both
51-unit/160-product cold builds. Runtime qualification is a separate gate.
"""
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent / "triangle_integrated_original35_v1"
SUM32 = HERE.parent / "triangle_integrated_original_sum32_v1"
BASE_PATH = HERE / "basis-original2322-admission.py"
BASE_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
PARENT = "b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc"
MODE = "explicit_unified2662_complete20_intel_l9"
KIND = "complete20-paired2662-original800-v1"
CONFIG_SCHEMA = "heptatorch.common2662.original35-admission-config.v1"
COUNTS = dict(native_products=320, native_processes=104, coordinator_processes=4)

_spec = importlib.util.spec_from_file_location("frozen2322_utilities_for_exact2350", BASE_PATH)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.read(BASE_PATH, BASE_SHA)
CURRENT_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
CURRENT_ADMISSION=CURRENT_ROOT/'source/tests/unified_sqrt_l9_original35_successor_v3'
CURRENT_BINDING_SHA='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78'
EXPECTED_BUILD_SHA='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
_verifier_path=HERE/'verify.py'
base.read(_verifier_path,'fdbe91556abcd853382f7ed303b43924693b45d97157ad6f4e1c72dd26ff1364')
_verifier_spec=importlib.util.spec_from_file_location('common2662_whole_image_source_inverse',_verifier_path)
_whole_image_source_verifier=importlib.util.module_from_spec(_verifier_spec)
_verifier_spec.loader.exec_module(_whole_image_source_verifier)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def method_bytes(raw, name):
    cls = next(node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef) and node.name == "Profile")
    node = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive():
    _whole_image_source_verifier.verify()
    raw = base.read(BASE_PATH, BASE_SHA)
    edits = [
        (base.SOURCE.encode(), SOURCE.encode(), 1, 'actual complete2662 HIA identity'),
        (base.IMAGE.encode(), IMAGE.encode(), 1, 'actual complete2662 ELF identity'),
        (b'FUNCTIONS, UNITS = 2322, 42', b'FUNCTIONS, UNITS = 2662, 51', 1, 'actual51 cold units and2662 source bodies'),
        (b'heptatorch.integrated2322.original35-admission-config.v1', CONFIG_SCHEMA.encode(), 1, 'separate explicit current2662 configuration'),
        (method_bytes(raw, 'admit_build'),
         b'    def admit_build(self, directory, bind, expected=None):\n'
         b'        return EXACT_IMAGE.admit_build(self, directory, bind, expected)\n', 1,
         'fresh actual full20 source/build reader on every original admission call'),
        (b'len(same) == 715 and len(changed) == 85', b'len(same) == 710 and len(changed) == 90', 1,
         'independently measured complete original800-to-current2662 retained and modified bodies'),
        (b'len(added) == 1522', b'len(added) == 1862', 1, 'all actual1862 additional bodies and no removed original body'),
        (b'exact entire integrated2322 to original800 delta', b'exact entire common2662 to original800 delta', 1, 'precise source delta label'),
        (b'complete original800 source recovered using715 actual bodies', b'complete original800 source recovered using710 actual bodies', 1,
         'actual unchanged body contribution; no semantic result inferred'),
        (b'heptatorch.integrated2322.original800-complete-source-inverse.v1',
         b'heptatorch.common2662.original800-complete-source-inverse.v1', 1, 'explicit complete inverse identity')]
    body, proof = base.edited(raw, edits, allowed_functions={'Profile'})
    def methods(data):
        cls=next(n for n in ast.parse(data).body if isinstance(n,ast.ClassDef) and n.name=='Profile')
        return {n.name:ast.dump(n,include_attributes=False) for n in cls.body if isinstance(n,ast.FunctionDef)}
    before,after=methods(raw),methods(body)
    changed={n for n in before if before[n]!=after[n]}
    base.need(set(before)==set(after) and changed=={'__init__','admit_build','restore_800'},
              'only explicit image schema, build admission and exact source delta identities differ')
    proof.update(schema='heptatorch.common2662.original2322-profile-inverse.v1',source_sha256=SOURCE,native_sha256=IMAGE,
        actual_functions=2662,original_functions=800,unchanged_original_functions=710,modified_original_functions=90,
        added_functions=1862,removed_functions=0,changed_class_methods=sorted(changed),
        full_original_file_recovered=True,original_numerical_owner_error_or_case_predicates_modified=False,
        inherited_PASS_transferred=False,accepted_parent_mode=MODE,historical_file_count_reused=False,
        default_parent_chain_qualified=False)
    return body, proof


def checked(bind, path, pin):
    raw = bind(Path(path), pin["sha256"])
    base.need(base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
              "complete exact2350 input identity: " + str(path))
    return raw


def validate(proof, paired_path, bind):
    built=proof['built'];checked= built['complete_build_proof']
    base.need(checked['schema']=='heptatorch.unified-sqrt-l9.complete-build-recheck.v1'
        and checked['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK'
        and checked['source_sha256']==SOURCE and checked['native_sha256']==IMAGE
        and checked['complete_files_rechecked']==1891 and checked['complete_reports_rechecked']==9
        and checked['counts']==COUNTS and checked['source_inverse_regenerated'] is True
        and checked['native_executed'] is False and checked['torch_executed'] is False,
        'fresh full20 source inverse and complete both51-unit cold-build physical inputs')
    for path,pin in proof['inputs'].items():
        raw=bind(Path(path),pin['sha256'])
        base.need(base.identity(raw)=={key:pin[key] for key in ('bytes','sha256')}
            and Path(path).stat().st_mode&0o7777==pin['mode'],'whole fresh build input bytes and modes')
    paired_path=Path(paired_path).resolve(strict=True)
    base.need(paired_path==CURRENT_ROOT/'paired-v1/report.json' and str(paired_path) in proof['inputs'],
              'actual common2662 paired build report is fully bound')
    top=json.loads(bind(paired_path,proof['inputs'][str(paired_path)]['sha256']))
    base.need(top['functions']==2662 and top['source']['sha256']==SOURCE and top['native_sha256']==IMAGE
        and top['complete_products_identical'] is True and top['paired_artifacts']==160
        and top['builds']['native-first']['artifacts']==top['builds']['native-second']['artifacts'],
        'all160 whole products of both actual independent51-unit cold builds agree')
    for label in ('native-first','native-second'):
        row=top['builds'][label];base.need(row['units']==51 and len(row['artifacts'])==160 and row['native_sha256']==IMAGE,
            'all products in each exact selected cold build')
        for name,pin in row['artifacts'].items():
            path=paired_path.parent/label/name
            base.need(str(path) in proof['inputs'] and base.identity(bind(path,pin['sha256']))==pin,
                'every whole actual cold product remains fully input bound')
    return dict(parent_mode=MODE,counts=COUNTS,complete_files=len(proof['inputs']),complete_reports=9,
        source_sha256=SOURCE,native_sha256=IMAGE,functions=2662,units_per_cold_build=51,products_per_cold_build=160,
        complete_current20_layer_source_inverse_executed=True,all_paired_products_processes_rebound=True,
        previous_image_qualification_transferred=False,default_parent_mode_qualified=False)


def admit_build(profile, directory, bind, expected=None):
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              'real isolated unoptimized full source admission')
    base.need(Path(directory).resolve(strict=True)==profile.build_directory==CURRENT_ROOT/'paired-v1/native-first',
              'only the actual complete common2662 first cold image')
    body,inverse=derive();profile.retain('common2662-derived-original-profile.py',body)
    profile.retain('common2662-original-profile-inverse.json',json_bytes(inverse));profile.bind_producers(bind)
    cfg=profile.config;base.need(cfg.get('image_admission')==KIND,'explicit current2662 full20 configuration')
    top_pin=cfg['paired_build_report'];checked(bind,top_pin['path'],top_pin)
    declared=cfg['complete_build_recheck'];checked(bind,declared['path'],declared)
    source=CURRENT_ADMISSION/'binding.py';base.read(source,CURRENT_BINDING_SHA);bind(source,CURRENT_BINDING_SHA)
    spec=importlib.util.spec_from_file_location('half_and_original_groups_actual2662_complete20_binding',source)
    binding=importlib.util.module_from_spec(spec);spec.loader.exec_module(binding)
    inputs=binding.Inputs();qualified,bodies=binding.bind_build(profile.build_directory,EXPECTED_BUILD_SHA,inputs)
    base.need(qualified['source_sha256']==SOURCE and qualified['native_sha256']==IMAGE
        and qualified['functions']==2662 and qualified['units_planned']==51 and len(bodies)==2662,
        'actual fresh complete2662 normalized admission')
    proof=dict(built=qualified,inputs=inputs.records)
    contract=validate(proof,top_pin['path'],bind)
    base.need(not inputs.recheck(),'all fresh complete build input identities remain unchanged')
    built=json.loads(bind(profile.build_directory/'build.json',expected))
    base.need(base.sha(base.read(profile.build_directory/'build.json'))==EXPECTED_BUILD_SHA
        and built['status']=='PASS_NATIVE_BUILD_ONLY' and built['functions']==2662
        and built['source_sha256']==SOURCE and built['native_sha256']==IMAGE and built['complete_core_bodies_matched']==2662
        and len(built['units'])==51 and len(built['processes'])==52 and built['objects_reused'] is False
        and built['all_inputs_unchanged'] is True and built['link_exit']==0,'entire unchanged original complete cold report')
    bind(profile.build_directory/'runtime.hepta',SOURCE);bind(profile.build_directory/'heptatorch',IMAGE)
    profile.retain('common2662-fresh-complete20-proof.json',json_bytes(proof))
    profile.retain('common2662-paired-build-contract.json',json_bytes(contract));profile.bind_producers(bind)
    return built


def install(config_path):
    config = json.loads(base.read(config_path))
    base.need(config.get("schema") == CONFIG_SCHEMA and config.get("image_admission") == KIND,
              "explicit2350 admission selected before any historical driver import")
    body, unused = derive()
    return base.module(body, BASE_PATH, "admission", dict(EXACT_IMAGE=sys.modules[__name__]))
