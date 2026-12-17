#!/usr/bin/env python3
"""Replay every complete original typed3104 guard and admit the complete2487 guarded four-cold receiver."""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = HERE.parent / "typed_triangle_scoped_positive64_v1"
ORIGINAL = {
    "README.md": {
        "path": "tests/typed_triangle_scoped_positive64_v1/README.md",
        "bytes": 9038,
        "sha256": "13f1081981d601727d232d36aacb5582af46d08f5738b6a3e8e0e911a3657331"
    },
    "base_observer.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/base_observer.py",
        "bytes": 13535,
        "sha256": "012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17"
    },
    "launch.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/launch.py",
        "bytes": 8359,
        "sha256": "23aacbb649e60e1b555c1c8b73b0f4b08d192fc283bea8fb471773d43d3fd78b"
    },
    "native-source-edits.json": {
        "path": "tests/typed_triangle_scoped_positive64_v1/native-source-edits.json",
        "bytes": 224072,
        "sha256": "b16227597750b130ca3ed0fb8e939ad631f1103ec09aad004dfe7ea4df070b3c"
    },
    "native.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/native.py",
        "bytes": 11399,
        "sha256": "d27a3b0f33492dd1d9b30ba76124260846e16c460ec1f728a72e897a7b91862d"
    },
    "native_admission.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/native_admission.py",
        "bytes": 23127,
        "sha256": "79be4ac9a791f9faa50cd3baa31498c5eb7c1ce4504e72a25b5230645cdf0d2a"
    },
    "negative.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/negative.py",
        "bytes": 19182,
        "sha256": "52470dc690f41765dbd93ad114b9046b3652cebb862009c1a75a6b3a26a96aa3"
    },
    "observer.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/observer.py",
        "bytes": 24104,
        "sha256": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13"
    },
    "predicates.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/predicates.py",
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "program.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/program.py",
        "bytes": 35912,
        "sha256": "40090e7df97bd9f21b90ae94217d4824acf11b3a78cff6a285a720a03c0d48ae"
    },
    "qualify.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/qualify.py",
        "bytes": 23433,
        "sha256": "1567ceed48179d3a242eb58cd2f11f2defa0ce3306c97791079f0af614b4a8cd"
    },
    "receiving-edits.json": {
        "path": "tests/typed_triangle_scoped_positive64_v1/receiving-edits.json",
        "bytes": 506924,
        "sha256": "86fcf107fa162d7de7541992190f794050099d6be7058376cc43813c5642d2e7"
    },
    "replay.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/replay.py",
        "bytes": 11360,
        "sha256": "bd6bf9c70cf80292cc89ab686e962e8b12d871aa803b29b7809550f04c34537e"
    },
    "resources.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/resources.py",
        "bytes": 21917,
        "sha256": "7f000c278f1ba18ba03fb3a1adb6f91bb4d9be3bc20c0b22f994b867ced8169f"
    },
    "scope-receiving-edits.json": {
        "path": "tests/typed_triangle_scoped_positive64_v1/scope-receiving-edits.json",
        "bytes": 1164831,
        "sha256": "80174fb7631a2075d0fb919c672864fcc33b2d900f19a3f9f167c6ef357eb757"
    },
    "source.py": {
        "path": "tests/typed_triangle_scoped_positive64_v1/source.py",
        "bytes": 33005,
        "sha256": "24e288e32461a01fa93c2a7b193fd44dc4ce57f7aefb6f8ae74633dea3ab6b81"
    },
    "workflow-edits.json": {
        "path": "tests/typed_triangle_scoped_positive64_v1/workflow-edits.json",
        "bytes": 35214,
        "sha256": "e0a3343161a560f7803b5a03508c4de0d84376f2c3a52fe4c09336f6e29ad06d"
    }
}
DOMAIN_FILES = ["domain_cases.py","domain_model.py","domain_observer.py","domain_program.py","domain_reference.py","domain_reference_rows.py","domain_collect.py","domain_custody.py","domain-source-edits.json"]
DOMAIN_DEFINITIONS = json.loads(r'''{
  "originals": {
    "domain_observer.py": {
      "path": "tests/typed_triangle_scoped_positive64_v1/observer.py",
      "bytes": 24104,
      "sha256": "9eb4df3f74d9eb38e237d8af7e1ad5dbc8d44d66fee45a46624177abb839ec13"
    },
    "domain_program.py": {
      "path": "tests/typed_triangle_scoped_positive64_v1/program.py",
      "bytes": 35912,
      "sha256": "40090e7df97bd9f21b90ae94217d4824acf11b3a78cff6a285a720a03c0d48ae"
    },
    "domain_model.py": {
      "path": "tests/typed_triangle60011_v2/model.py",
      "bytes": 20306,
      "sha256": "569a9a43a1699252cb9e8bd09a4999db37dff3b3dcb4e148b8bfbb5ef29ff371"
    },
    "domain_reference.py": {
      "path": "tests/typed_triangle60011_v2/reference.py",
      "bytes": 20826,
      "sha256": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9"
    },
    "domain_reference_rows.py": {
      "path": "tests/typed_triangle60011_v2/reference_rows.py",
      "bytes": 17098,
      "sha256": "d778d99971c054cb4f45125881ded418cb0e48c6eba18dc2ca165e7fdeadd1e0"
    },
    "domain_collect.py": {
      "path": "tests/typed_triangle60011_v2/collect.py",
      "bytes": 6403,
      "sha256": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2"
    },
    "domain_custody.py": {
      "path": "tests/typed_triangle60011_v2/reference_custody.py",
      "bytes": 10748,
      "sha256": "328c85fff080cd9d1114742c73b3f354416b2f55182e10e37fb7be44fed5261e"
    }
  },
  "changed": {
    "domain_observer.py": [
      "Memory.validate_descriptor"
    ],
    "domain_program.py": [
      "create_triangle",
      "repeated_getters",
      "backward",
      "release"
    ],
    "domain_model.py": [
      "owned",
      "forward",
      "contribution",
      "gradients",
      "exact",
      "validate_row",
      "controls"
    ],
    "domain_reference.py": [
      "source_identities",
      "build_lifecycle_graph",
      "observe",
      "observe.phase",
      "main"
    ],
    "domain_reference_rows.py": [
      "observed_controls",
      "read",
      "main"
    ],
    "domain_collect.py": [
      "main"
    ],
    "domain_custody.py": [
      "main"
    ]
  },
  "added": {
    "domain_observer.py": [],
    "domain_program.py": [],
    "domain_model.py": [
      "integer_value"
    ],
    "domain_reference.py": [],
    "domain_reference_rows.py": [],
    "domain_collect.py": [],
    "domain_custody.py": []
  },
  "removed": {
    "domain_observer.py": [],
    "domain_program.py": [],
    "domain_model.py": [],
    "domain_reference.py": [],
    "domain_reference_rows.py": [],
    "domain_collect.py": [],
    "domain_custody.py": []
  },
  "classChanged": {
    "domain_observer.py": [
      "Memory"
    ],
    "domain_program.py": [],
    "domain_model.py": [],
    "domain_reference.py": [],
    "domain_reference_rows.py": [],
    "domain_collect.py": [],
    "domain_custody.py": []
  }
}''')
FILES = {*ORIGINAL, "complete-receiving-edits.json", *DOMAIN_FILES}
DERIVED = set(ORIGINAL) - {"source.py", "workflow-edits.json", "README.md"}
CHANGED_FUNCTIONS = {
    "native_admission.py": {"producer_paths", "source_inventory", "source_abi", "source_abi.parse", "bind"},
    "negative.py": {"execute", "entry_census", "main"},
    "launch.py": {"stages", "main"},
    "qualify.py": {"supervise", "main"},
}
ADDED_FUNCTIONS = {
    "native_admission.py": {"original_scoped_admission"},
    "negative.py": {"domain_memory", "execute.observe"},
}
CORE_SOURCE_PINS = {
    "tools/current_runtime/scoped_complete2487_v1/build.py": {
        "bytes": 31897,
        "sha256": "029cae023510b85728b4d5cca02306f2ed7016a781d9076d1c34f5764769b1ab"
    },
    "tools/current_runtime/scoped_complete2487_v1/build-edits.json": {
        "bytes": 63417,
        "sha256": "d934e0e403b822b619478fff149a22f45f0cf64c21cb4beeeb448220a43b56ac"
    },
    "tests/scoped_complete2487_v1/admission.py": {
        "bytes": 27135,
        "sha256": "255adeff1f404c88beef8e314d1b07b35f1d88914ea03856bbf454c4e9aea2de"
    },
    "tests/scoped_complete2487_v1/admission-edits.json": {
        "bytes": 45806,
        "sha256": "c569a1f6e3a2aa056790a4fb64b5d43aa532fdd0535e829dfc6136663ba02823"
    },
    "tests/scoped_complete2487_v1/native_admission.py": {
        "bytes": 24295,
        "sha256": "712b8342e013df4f7d21521bf40e28583131c586ba5e37d9308ba86ca3de65e8"
    },
    "tests/scoped_complete2487_v1/native-admission-edits.json": {
        "bytes": 39063,
        "sha256": "cf585da9d9edaa4bd3a9eed655d5bed8307376f8ffb88fc8d715a729360e2b90"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "tools/current_runtime/scoped_complete2487_v1/constructor-edits.json": {
        "bytes": 59492,
        "sha256": "6ea84ba3d7731f3189bcdda78dd07314b350c7559cd54ce4e165e89dc03f6794"
    },
    "reports/scoped_complete2487_v1/parent2487.hepta": {
        "bytes": 7743997,
        "sha256": "a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "tools/current_runtime/scoped_complete2487_v1/README.md": {
        "bytes": 9605,
        "sha256": "eaf733446531ae72e5e938f8bc5181ce35d1ac27e27113be5859fdb16b2e935b"
    },
    "reports/scoped_complete2487_v1/complete-static-partition-proof.json": {
        "bytes": 984901,
        "sha256": "867038fa770802b10938f9120fb479033e6e675f51b01391bbf3305277b06b41"
    },
    "reports/scoped_complete2487_v1/source-review.json": {
        "bytes": 74030,
        "sha256": "bcfc8d4c732d52b3c553737b2345cb36cea491bf253e8deb22de02c94d1bec73"
    }
}
CORE_INVERSES = {
    "tools/current_runtime/scoped_complete2487_v1/build-edits.json": {
        "schema": "heptatorch.scoped-complete2487.cold-builder-complete-inverse.v1",
        "literal_edits": 11,
        "complete_unchanged_definitions": {
            "need": {
                "bytes": 72,
                "sha256": "bb3f7ff1e3116562b6f5df3a01682ea54e9a843aa823d6bf4b34b4ed04147281"
            },
            "identity": {
                "bytes": 91,
                "sha256": "cef32d23dd2dc9f52e1f0fb4fe9c703aae05b20218b9c76565f368b5763f1b28"
            },
            "read": {
                "bytes": 406,
                "sha256": "ca02b3e6417e206b94604bdfdbd150569f6ff98fe94d733558e44b3b771e48e9"
            },
            "write_json": {
                "bytes": 202,
                "sha256": "291b06ff905087fa1859ef1d8baec95ca6f22673a764561ac4e2ddc0904bb893"
            },
            "main.save": {
                "bytes": 56,
                "sha256": "e67705e0dc012b9c525fdd2d2f7834a1ea556bf2a1520a85e8d5a3b43738d6bc"
            },
            "main.bind": {
                "bytes": 680,
                "sha256": "dd829b6993af55de2491acd5960105092835e480663618fab354ab0f355f0879"
            },
            "main.execute": {
                "bytes": 1762,
                "sha256": "8549f18eb9d3598b6f8da2176ead30ba91be92677e66f7a383a01366d5df6124"
            }
        }
    },
    "tests/scoped_complete2487_v1/admission-edits.json": {
        "schema": "heptatorch.scoped-complete2487.paired-admission-complete-inverse.v1",
        "literal_edits": 18,
        "complete_unchanged_definitions": {
            "argument": {
                "bytes": 133,
                "sha256": "2f712f2935526bf9314b803391a786c4f56c2e59d00ea85b51aea0d6d53b9110"
            }
        }
    },
    "tests/scoped_complete2487_v1/native-admission-edits.json": {
        "schema": "heptatorch.scoped-complete2487.native-admission-complete-inverse.v1",
        "literal_edits": 20,
        "complete_unchanged_definitions": {
            "framework": {
                "bytes": 761,
                "sha256": "1a55c48279a551e3057a5745db76b4a3c7d38a1689951873fc7061a30a246276"
            },
            "current_binding": {
                "bytes": 182,
                "sha256": "7b865edef628f16922b89b52b0bebe24c355ff259ef795661b9ecebaf8601f4c"
            },
            "original_canonical_admission": {
                "bytes": 350,
                "sha256": "9171cd3b6c7650362fb2da28d2f71749acda2827cbb65b4446d10a4cdf0a5694"
            },
            "source_inventory": {
                "bytes": 1428,
                "sha256": "e976f353da82fa44ba0899062f8f113c06a23ae46d30e858dc4bb1b52bb46426"
            },
            "leaf_wire_abi": {
                "bytes": 2647,
                "sha256": "c8a5a88005e78059f7ce165034097b44c6c277398345cf747cf32b5f7a933670"
            },
            "binding_census": {
                "bytes": 1202,
                "sha256": "c7c3ecdfdab5eb84a49bfe8784a85c2bb45453393dceb56bbd06dae1d29375b2"
            }
        }
    },
    "tools/current_runtime/scoped_complete2487_v1/constructor-edits.json": {
        "schema": "heptatorch.scoped-complete2487.constructor-source-inverse.v1",
        "literal_edits": 9,
        "complete_unchanged_definitions": {
            "need": {
                "bytes": 70,
                "sha256": "8732c3c2956826dd3f49237288682a461cb10db158c4d91ef5f02287e63d87da"
            },
            "identity": {
                "bytes": 90,
                "sha256": "28ba1873d03133cf5e3cbdc3a29d49b688c38ce861983adaa264ca20d64c2053"
            },
            "same": {
                "bytes": 143,
                "sha256": "137e31f90ad451394a4d6e9f60cf27d29c1ff0b80ad890c76d3944955881118e"
            },
            "positions": {
                "bytes": 232,
                "sha256": "5493436993e5ee8f56674b6ba23a1be8e19db53ca65b0022ba378a8647d4949b"
            },
            "rewrite": {
                "bytes": 2217,
                "sha256": "eb6f866e33ad6e9b23b8018371082a4cc9da00a9e459272abe35413265217674"
            },
            "load": {
                "bytes": 465,
                "sha256": "b52ee6878f784e432f6d014d6afbe5f90a9018669743c3bd7bec5d8d2c5414e2"
            }
        }
    }
}
WORKFLOW = ".github/workflows/hia-typed-triangle-scoped-complete2487.yml"
OLD_WORKFLOW = {
    "path": ".github/workflows/hia-typed-triangle-scoped-positive64.yml",
    "bytes": 83639,
    "sha256": "fdae04ec439930b6901d983f655b2bb542ccdd6845234df4c0fec9a3b9cf1314"
}
OLD_TEMP = "hia-typed-triangle-scoped-positive64"
TEMP = "hia-typed-triangle-scoped-complete2487"
PRESERVED_STEPS = [
    "Check out the pinned HIA compiler source",
    "Preserve all original1025 source predicates and check the complete typed triangle union",
    "Preserve all1284 original source predicates and bind explicit public acquisition",
    "Bind every complete typed3104 producer and execute source Payload and actual CodeType controls before bootstrap",
    "Prove the whole original collector inverse and exact host deadline before private preparation",
    "Admit the exact unused-first-page reader and every complete original typed3104 gate",
    "Rebuild the fixed compiler, input32 linker and independent image16 linker",
    "Prepare and verify every private Python support file, locked dependency and original wheel member",
    "Observe all3104 public graphs and24832 backwards in a fresh supervised private process",
    "Recheck the complete private interpreter and dependencies after all3104 actual public-graph observations",
    "Reproduce every actual snapshot and bind full process and private-installation custody",
    "Bind the actual7200 receipt and all unchanged original numerical and private custody evidence",
]
ADDED_REFERENCE_STEPS = ["Observe all eight explicit noncontiguous original and nonuniform lifetimes in the private interpreter","Bind complete private custody for all auxiliary raw16 values and lifetimes"]
STAGE_NAMES = ["native", "replay", "negative-native", "negative-replay", "resources-native", "resources-replay"]
STAGE_DEADLINES = [7200, 7200, 600, 600, 1800, 1800]
_path = OLD / "source.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != ORIGINAL["source.py"]["sha256"]:
    raise ValueError("whole original canonical2440 source guard")
_spec = importlib.util.spec_from_file_location("complete2487_original_scoped3104_source", _path)
parent_guard = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), parent_guard.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("original canonical source guard changed during load")
original = parent_guard.original
need, identity, canonical = original.need, original.identity, original.canonical


def fixed_fact(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def receiver_sources(audit, ledger):
    need(ledger["schema"] == "heptatorch.typed3104.scoped-complete2487.receiving-edits.v1"
         and ledger["original_head"] == "41f3ddd3076886bf7452bc0b47876b7d263b0656"
         and ledger["original_directory"] == OLD.relative_to(ROOT).as_posix()
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["sources"]) == DERIVED
         and set(ledger["authored"]) == {"source.py", "README.md"}
         and ledger["native_HIA_changed"] is True
         and ledger["original_failed_run"] == 49912204253
         and ledger["original_failure_reclassified"] is False
         and ledger["main3104_numerical_and_Owner_predicates_changed"] is False
         and ledger["auxiliary_supported_and_refused_domain_is_explicit"] is True,
         "entire declared receiver, frozen parent and unchanged numerical scope")
    result = {}
    for name in sorted(DERIVED):
        record, fact = ledger["sources"][name], ORIGINAL[name]
        need(record["original_path"] == fact["path"]
             and record["current_path"] == (HERE / name).relative_to(ROOT).as_posix()
             and record["original"] == fixed_fact(fact), "complete original/current receiving paths")
        before = audit.read(ROOT / fact["path"], fixed_fact(fact))
        after = audit.read(HERE / name, record["current"])
        need(record["original_text"].encode("ascii") == before,
             "complete original source retained in its receiving inverse")
        if record["edits"]:
            need(original.transform(before, record["edits"]) == after,
                 "whole receiver forward, positioned inverse and global inverse")
        else:
            need(before == after, "entire immutable original source copied without any change")
        if name.endswith(".py"):
            old_functions, old_classes = original.definitions(before)
            new_functions, new_classes = original.definitions(after)
            need(set(old_functions) <= set(new_functions)
                 and set(new_functions) - set(old_functions) == ADDED_FUNCTIONS.get(name, set())
                 and set(old_classes) == set(new_classes),
                 "every complete original callable retained and only the explicit parent admission added")
            changed = {key for key in old_functions if old_functions[key] != new_functions[key]}
            need(changed == CHANGED_FUNCTIONS.get(name, set()),
                 "only the declared receiving or complete explicit auxiliary-domain definitions change: " + name)
            need(all(new_classes[key] == value for key, value in old_classes.items()),
                 "every complete original class remains byte-identical")
            compile(after, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            preserved = {key: identity(value) for key, value in old_functions.items() if key not in changed}
        else:
            need(name in {"native-source-edits.json", "receiving-edits.json", "scope-receiving-edits.json"} and before == after,
                 "the copied historical ledger remains a frozen original, not the receiving derivation")
            changed, preserved = set(), {}
        result[name] = dict(original=fact, current=dict(path=record["current_path"], **identity(after)),
            explicit_edits=len(record["edits"]), whole_forward=True, whole_position_inverse=True,
            whole_global_inverse=True, changed_definitions=sorted(changed),
            preserved_complete_definitions=preserved)
    for name, fact in ledger["authored"].items():
        audit.read(HERE / name, fact)
    readme_record = ledger["readme_source_derivation"]
    before = audit.read(OLD / "README.md", fixed_fact(ORIGINAL["README.md"]))
    after = audit.read(HERE / "README.md", ledger["authored"]["README.md"])
    need(readme_record["original_text"].encode("ascii") == before
         and readme_record["original"] == identity(before) and readme_record["current"] == identity(after)
         and original.transform(before, readme_record["edits"]) == after,
         "complete original and current receiver documentation remain exactly reversible")
    guard_record = ledger["guard_source_derivation"]
    before = audit.read(OLD / "source.py", fixed_fact(ORIGINAL["source.py"]))
    after = audit.read(HERE / "source.py", ledger["authored"]["source.py"])
    need(guard_record["original_text"].encode("ascii") == before
         and guard_record["original"] == identity(before) and guard_record["current"] == identity(after)
         and original.transform(before, guard_record["edits"]) == after,
         "whole current source guard forward and both complete inverses")
    before_functions, _ = original.definitions(before)
    after_functions, _ = original.definitions(after)
    for name, fact in guard_record["preserved_complete_definitions"].items():
        need(before_functions[name] == after_functions[name]
             and identity(before_functions[name]) == fact,
             "entire original current-guard helper remains unchanged")
    result["source.py"] = dict(original=guard_record["original"], current=guard_record["current"],
        explicit_edits=len(guard_record["edits"]), whole_forward=True, whole_position_inverse=True,
        whole_global_inverse=True, preserved_complete_definitions=guard_record["preserved_complete_definitions"])
    core_record = ledger["complete_current_native_admission_derivation"]
    core_path = "tests/scoped_complete2487_v1/native_admission.py"
    before = audit.read(ROOT / core_path, CORE_SOURCE_PINS[core_path])
    after = audit.read(HERE / "native_admission.py",
                       ledger["sources"]["native_admission.py"]["current"])
    need(core_record["original_path"] == core_path
         and core_record["current_path"] == (HERE / "native_admission.py").relative_to(ROOT).as_posix()
         and core_record["original_text"].encode("ascii") == before
         and core_record["original"] == identity(before) and core_record["current"] == identity(after)
         and original.transform(before, core_record["edits"]) == after,
         "whole published complete2487 native admission is retained by its explicit receiving inverse")
    before_functions, before_classes = original.definitions(before)
    after_functions, after_classes = original.definitions(after)
    need(set(after_functions) == set(before_functions) | {"original_scoped_admission"}
         and before_classes == after_classes
         and {name for name in before_functions
              if before_functions[name] != after_functions[name]} == {"producer_paths", "source_inventory"},
         "only the full source inventory expands; complete bind, ABI and cold predicates stay unchanged")
    for name, fact in core_record["preserved_complete_definitions"].items():
        need(before_functions[name] == after_functions[name]
             and identity(after_functions[name]) == fact,
             "entire current2487 native admission helper remains byte-identical")
    result["current_shared_native_admission"] = dict(original=core_record["original"],
        current=core_record["current"], explicit_edits=len(core_record["edits"]),
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        preserved_complete_definitions=core_record["preserved_complete_definitions"])
    return result


def domain_source_inverses(audit):
    ledger = audit.json(HERE / "domain-source-edits.json")
    need(ledger["schema"] == "heptatorch.typed3104.scoped-complete2487.current-domain-source-edits.v1"
         and ledger["original_commit"] == "41f3ddd3076886bf7452bc0b47876b7d263b0656"
         and ledger["current_directory"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["sources"]) == set(DOMAIN_DEFINITIONS["originals"])
         and set(ledger["authored"]) == {"domain_cases.py"}
         and ledger["definition_changes"] == DOMAIN_DEFINITIONS
         and ledger["source_only"] is True and ledger["native_HIA_changed_by_this_domain_receiver"] is False
         and ledger["native_executed"] is ledger["Torch_executed"] is False
         and ledger["old_qualification_transferred"] is False,
         "complete distinct current-domain derivation and bounded source-only scope")
    result = {}
    for name, fact in DOMAIN_DEFINITIONS["originals"].items():
        record = ledger["sources"][name]
        before = audit.read(ROOT / fact["path"], fixed_fact(fact))
        after = audit.read(HERE / name, record["current"])
        need(record["original_path"] == fact["path"]
             and record["current_path"] == (HERE / name).relative_to(ROOT).as_posix()
             and record["original"] == fixed_fact(fact)
             and record["original_text"].encode("ascii") == before
             and record["derived"] == record["current"] == identity(after)
             and original.transform(before, record["edits"]) == after,
             "each complete domain source retains its whole forward, positioned and global inverse")
        old_functions, old_classes = original.definitions(before)
        new_functions, new_classes = original.definitions(after)
        need(set(old_functions) <= set(new_functions) and set(old_classes) == set(new_classes)
             and sorted(name for name in old_functions if old_functions[name] != new_functions[name]) ==
                 sorted(DOMAIN_DEFINITIONS["changed"][name])
             and sorted((set(new_functions) | set(new_classes)) - (set(old_functions) | set(old_classes))) ==
                 sorted(DOMAIN_DEFINITIONS["added"][name])
             and not DOMAIN_DEFINITIONS["removed"][name]
             and sorted(name for name in old_classes if old_classes[name] != new_classes[name]) ==
                 sorted(DOMAIN_DEFINITIONS["classChanged"][name]),
             "every original definition retained with exactly the declared domain edits")
        complete_old = {**old_functions, **old_classes}
        complete_new = {**new_functions, **new_classes}
        preserved = {key:identity(value) for key,value in complete_old.items() if complete_new[key] == value}
        need(preserved == record["preserved_complete_definitions"],
             "all complete preserved numerical, private, process and physical definitions are byte-identical")
        compile(after, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        result[name] = dict(original=record["original"],current=record["current"],
            explicit_edits=len(record["edits"]),whole_forward=True,whole_position_inverse=True,
            whole_global_inverse=True,preserved_complete_definitions=preserved)
    cases = audit.read(HERE / "domain_cases.py",ledger["authored"]["domain_cases.py"])
    old_negative = audit.read(OLD / "negative.py",fixed_fact(ORIGINAL["negative.py"]))
    functions, _ = original.definitions(cases)
    old_functions, _ = original.definitions(old_negative)
    need(functions["population"] == old_functions["population"] ==
         ledger["complete_original_population_definition"].encode("ascii")
         and identity(functions["population"]) == ledger["complete_original_population_identity"],
         "the complete original four raw16 recipes are retained literally")
    compile(cases,str(HERE / "domain_cases.py"),"exec",dont_inherit=True,optimize=0)
    return dict(source_inverses=result,authored=ledger["authored"],
        original_population=ledger["complete_original_population_identity"],
        all_original_source_bodies_and_actual_scope_separate=True)


def domain_source_controls(audit, negative, source_inverses):
    rows = negative.domain_fixtures.cases()
    coverage = negative.domain_fixtures.coverage(rows)
    need(len(rows) == 8
         and [row["original"] for row in rows[:4]] == negative.population()
         and all(row["root"] == row["original"]["root"] and row["seed"] == row["original"]["seed"]
                 for row in rows[:4])
         and [row["category"] for row in rows] == ["original"]*4+["nonuniform-companion"]*4
         and all(row["root"][key] == row["original"]["root"][key]
                 and row["seed"][key] == row["original"]["seed"][key]
                 for row in rows[4:] for key in ("dtype","shape","strides","offset","storage_elements","width")),
         "all original inputs are unchanged and companions change only complete raw data bytes")
    need(negative.domain_fixtures.commands(17,29) == [
        (60011,2,1,17,0,0,0,0),(60011,2,2,17,0,0,0,0),
        (217,3,1,17,29,1,0,0),(221,3,1,17,29,1,0,0),
        (221,1,1,17,29,1,0,0),(60011,1,1,17,0,0,0,0)]
         and coverage["original_command_inputs"] == 24
         and coverage["original_supported_forward_requests"] == coverage["companion_supported_forward_requests"] == 8
         and coverage["original_refused_requests"] == coverage["companion_refused_requests"] == 16
         and coverage["backward_calls"] == 48 and coverage["actual_lifetime_phases"] == 128
         and coverage["original_late_failures_preserved"] == 12
         and coverage["original_stale_permissions_preserved"] == 8,
         "every old command remains beside complete explicit success/refusal and companion populations")
    controls = negative.domain_model.controls(negative.domain_reader.validate_snapshot)
    memory, observer = negative.domain_memory()
    need(memory is negative.domain_program.observer.Memory
         and observer["exact_declared_input_or_actual_gradient_geometry"] is True
         and observer["complete_dense_bijection_and_all84_words_checked"] is True
         and observer["original_contiguous_numeric_decoder_modified"] is False,
         "the actual complete auxiliary observer uses the explicitly bound dense input/reference geometry")
    census = negative.entry_census(negative)
    reference_modules = {}
    for name in ("domain_reference.py","domain_collect.py","domain_custody.py"):
        module = original.module(HERE / name,"typed_current_domain_source_"+name[:-3],audit,
                                 source_inverses["source_inverses"][name]["current"])
        reference_modules[name] = negative.program.predicates.assert_actual_module(module)
    return dict(population=rows,coverage=coverage,pure_model_controls=controls,
        actual_native_and_reference_CodeTypes=census,
        actual_reference_producer_and_custody_CodeTypes=reference_modules,
        complete_current_domain_observer=observer,
        actual_Torch_observations_still_required=True,native_or_Torch_executed=False)


def actual_guard(predicates, audit):
    path = Path(__file__).resolve(strict=True)
    raw = audit.read(path)
    tree = ast.parse(raw)
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name: value for value in compiled.co_consts if type(value) is predicates.types.CodeType}
    declared = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    need(set(expected) == declared and not any(isinstance(node, ast.ClassDef) for node in tree.body),
         "the complete receiving guard has exactly its declared top-level functions")
    checked = {}
    for name in sorted(declared):
        actual = globals()[name]
        need(inspect.isfunction(actual) and actual.__globals__ is globals()
             and predicates.code_value(actual.__code__) == predicates.code_value(expected[name]),
             "all nineteen actual receiving-guard CodeType fields and complete nested constants")
        checked[name] = predicates.code_identity(actual.__code__)
    need(audit.read(path) == raw, "whole actual guard source unchanged")
    return dict(path=path.relative_to(ROOT).as_posix(), source=identity(raw),
        code_identity_schema="heptatorch.complete-code-type-value-identity.v1", callables=checked)


def current_code_controls(old_check, program, audit):
    path = Path(old_check.__file__).resolve(strict=True)
    raw = audit.read(path, original.OLD_CHECK)
    functions, _ = original.definitions(raw)
    before = functions["changed_code_controls"]
    edits = [
        dict(before="binder.admit_application", after="binder.admit", count=3),
        dict(before='name="admit_application"', after='name="admit"', count=1),
    ]
    after = original.transform(before, edits)
    filename = str(HERE / "source.py") + ":whole-original-CodeType-controls-with-current-paired-admit"
    namespace = dict(old_check.__dict__)
    code = compile(after, filename, "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    actual = namespace["changed_code_controls"]
    expected = next(value for value in code.co_consts if type(value) is program.predicates.types.CodeType)
    need(program.predicates.code_value(actual.__code__) == program.predicates.code_value(expected),
         "all19 fields of the complete explicitly derived current admission control")
    rows = actual(program)
    need(len(rows) == 6 and rows[-1]["name"] == "admit"
         and all(row["real_actual_CodeType_replacement_rejected"] for row in rows),
         "all five original numerical/physical controls plus the actual paired admission control reject")
    return dict(original_path=path.relative_to(ROOT).as_posix(),
        complete_original_function=before.decode("ascii"), original=identity(before),
        complete_current_function=after.decode("ascii"), current=identity(after),
        edits=edits, whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        actual_CodeType=program.predicates.code_identity(actual.__code__), complete_controls=rows)


def temp_step(raw):
    for prefix in (b"$RUNNER_TEMP/", b"runner-temp/", b"\x24{{ runner.temp }}/"):
        raw = raw.replace(prefix + OLD_TEMP.encode("ascii"), prefix + TEMP.encode("ascii"))
    return raw


def whole_workflow(audit, pins):
    ledger = audit.json(HERE / "workflow-edits.json")
    need(ledger["schema"] == "heptatorch.typed3104.scoped-complete2487.workflow-edits.v1"
         and ledger["original"] == OLD_WORKFLOW and ledger["current"]["path"] == WORKFLOW
         and ledger["complete_preserved_steps"] == PRESERVED_STEPS
         and ledger["native_HIA_changed"] is True
         and ledger["original_failure_reclassified"] is False
         and ledger["original_stage_deadlines"] == STAGE_DEADLINES
         and ledger["job_timeout_minutes"] == 360
         and ledger["complete_source_pins"] == pins,
         "whole original workflow and exact receiving source, deadline and scope contract")
    before = audit.read(ROOT / OLD_WORKFLOW["path"], fixed_fact(OLD_WORKFLOW))
    after = audit.read(ROOT / WORKFLOW, fixed_fact(ledger["current"]))
    need(original.transform(before, ledger["edits"]) == after,
         "complete workflow forward, positioned inverse and global inverse")
    old_steps, new_steps = original.workflow_steps(before), original.workflow_steps(after)
    need(len(old_steps) == 23 and len(new_steps) == 25
         and list(old_steps) == ledger["original_step_names"]
         and list(new_steps) == ledger["current_step_names"]
         and ledger["added_reference_steps"] == ADDED_REFERENCE_STEPS
         and [name for name in new_steps if name not in ADDED_REFERENCE_STEPS] ==
             [ledger["step_name_map"].get(name, name) for name in old_steps],
         "all complete original23 steps retain their order beside the two independent actual-domain reference gates")
    preserved = {}
    for name in PRESERVED_STEPS:
        need(temp_step(old_steps[name]) == new_steps[name],
             "entire original source/reference/private/bootstrap gate retained with only its temporary root changed")
        preserved[name] = identity(new_steps[name])
    marker = b"complete_receiving_pins = json.loads(r'''"
    need(after.count(marker) == 1, "one complete actual workflow receiving pin map")
    start = after.index(marker) + len(marker)
    end = after.index(b"''')", start)
    need(json.loads(after[start:end]) == pins, "every actual workflow source byte/hash pin matches the live guard")
    return dict(original=ledger["original"], current=ledger["current"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        complete_preserved_steps=preserved, complete_source_pins=pins,
        original_steps=23, current_steps=25, six_original_stage_deadlines=STAGE_DEADLINES,
        four_actual_cold_images_required=True, job_timeout_minutes=360)


def source_and_builder(audit, admission, predicates):
    historical_admission = original.module(OLD / "native_admission.py",
        "complete2487_original_scoped_native_source", audit, fixed_fact(ORIGINAL["native_admission.py"]))
    original_source, fixed = parent_guard.source_and_builder(audit, historical_admission, predicates)
    paired = admission.current_binding()
    fixed = dict(fixed)
    fixed.update(paired.BUILDER.PINS)
    fixed.update(CORE_SOURCE_PINS)
    fixed.update({fact["path"]: fixed_fact(fact) for fact in ORIGINAL.values()})
    fixed[OLD_WORKFLOW["path"]] = fixed_fact(OLD_WORKFLOW)
    for path in CORE_INVERSES:
        record = json.loads(audit.read(ROOT / path, fixed[path]))
        fixed[record["original_path"]] = record["original"]
    for path, fact in fixed.items():
        audit.read(ROOT / path, fact)
    historical = paired.canonical_parent_source(audit)
    legacy = paired.complete_legacy_parent_source(audit)
    base = audit.read(ROOT / "reports/scoped_complete2487_v1/original2487.hepta",
                      admission.COMPLETE_BASE_SOURCE)
    parent = audit.read(ROOT / "reports/scoped_complete2487_v1/parent2487.hepta",
                        admission.PARENT_SOURCE)
    candidate = audit.read(ROOT / "reports/scoped_complete2487_v1/candidate2487.hepta",
                           admission.CANDIDATE_SOURCE)
    actual_parent, actual_candidate, proof = paired.COMPOSER.compose(base, "2487")
    need(actual_parent == parent and actual_candidate == candidate
         and proof["original_source"] == admission.PARENT_SOURCE
         and proof["source"] == admission.CANDIDATE_SOURCE
         and proof["base_parent"] == admission.COMPLETE_BASE_SOURCE
         and proof["canonical2483"] == admission.ORIGINAL_CANONICAL2483_SOURCE
         and proof["canonical2440"] == admission.BASE_PARENT_SOURCE
         and proof["functions"] == proof["original_parent_functions"] == 2487
         and proof["unchanged_function_count"] == len(proof["complete_unchanged_functions"]) == 2482
         and proof["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and proof["status"] == "SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and proof["profile"] == "scoped_complete2487"
         and proof["complete_prior_legacy_source_admission"] ==
             legacy["complete_original_constructor_proof"]
         and proof["complete_original_canonical2440_source_admission"] ==
             historical["complete_original_constructor_proof"]
         and proof["changed_scope_functions"] == [
             "cross217220_canonical", "cross217220_view_meta", "cross217220_attach217",
             "cross217220_create220", "cross217220_gradient_canonical"]
         and proof["changed_gateway_functions"] == list(paired.COMPOSER.CHANGED)
         and proof["transaction_family_word_offset"] == 4088
         and proof["allowed_committed_families"] == [0, 217, 220, 223]
         and proof["scoped2300_family"] == 223
         and all(proof[key] is True for key in (
             "complete_gateway_source_inverse", "complete_historical_gateway_derivation",
             "legacy_version1_only", "explicit_v2_v3_routes_unchanged",
             "original_call_graph_unchanged", "existing_entry_unchanged",
             "complete_original3104_inputs_unchanged", "old88_parent_depth9_refusals_preserved",
             "successor_depth65_refusals_require_actual_qualification",
             "original_empty_scoped_view_refusal_preserved", "legacy218_depth8_unchanged",
             "whole_forward", "whole_position_inverse", "whole_global_inverse", "source_only"))
         and all(proof[key] is False for key in (
             "nested_wrapper_added", "old88_depth9_refusals_apply_to_successor",
             "Owner_layout_changed", "Owner_header_fields_added", "function_arity_changed",
             "command_format_or_version_changed", "expected_status_or_raw_response_rewritten",
             "compiler_executed", "native_executed", "Torch_executed",
             "old_qualification_transferred", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "whole current2487 base, both guarded profiles, historical scope and complete ancestry are reconstructed")
    paired.BUILDER.historical_scoped_source_proof(proof["complete_prior_scoped2444_source_admission"])
    paired.BUILDER.historical_legacy_source_proof(proof["complete_prior_legacy_source_admission"])
    partition = proof["complete_partition"]
    need(partition["base_to_parent_changed_groups"] == [0, 35, 40]
         and partition["parent_to_candidate_changed_groups"] == [2, 13]
         and partition["pair_unchanged_units"] == 42
         and partition["complete_partition_membership_unchanged"] is True
         and partition["grouping_limits"] == dict(assignments=3600, blocks=1000, functions=65)
         and partition["compiler_executed"] is partition["native_executed"] is False,
         "all44 fixed unit memberships and original limits with exactly two guarded pair differences")
    inverses = {}
    for path, declared in CORE_INVERSES.items():
        record = json.loads(audit.read(ROOT / path, fixed[path]))
        before = audit.read(ROOT / record["original_path"], record["original"])
        after = audit.read(ROOT / record["path"], record["current"])
        need(record["schema"] == declared["schema"]
             and len(record["edits"]) == declared["literal_edits"]
             and record["original_text"].encode("ascii") == before
             and original.transform(before, record["edits"]) == after,
             "whole current constructor, builder, paired reader and native admission inverses")
        before_functions, before_classes = original.definitions(before)
        after_functions, after_classes = original.definitions(after)
        for name, fact in declared["complete_unchanged_definitions"].items():
            old_definition = before_functions.get(name, before_classes.get(name))
            current_definition = after_functions.get(name, after_classes.get(name))
            need(old_definition == current_definition and identity(current_definition) == fact,
                 "every complete declared preserved current-core definition remains byte-identical")
        inverses[path] = dict(original=record["original"], current=record["current"],
            complete_original_source=record["original_text"], edits=record["edits"],
            whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
            preserved_complete_definitions=declared["complete_unchanged_definitions"])
    return dict(complete_original_scoped_source_and_builder=original_source,
        complete_original_canonical_parent_source=historical,
        complete_original_legacy2487_parent_source=legacy, complete_source_proof=proof,
        complete_constructor_build_and_admission_inverses=inverses,
        actual_binding_CodeTypes=admission.binding_census(predicates),
        all_base_parent_and_candidate_source_bytes_read=True,
        original_parent88_scope_not_reclassified=True,
        complete_current_native_and_boundary_qualification_required=True,
        native_compiler_or_application_executed=False), fixed

def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host source guard")
    audit = original.Inputs(inputs)
    need({path.name for path in HERE.iterdir() if path.is_file()} == FILES,
         "all complete main, auxiliary, reference and inverse files without an omitted source")
    for fact in ORIGINAL.values():
        audit.read(ROOT / fact["path"], fixed_fact(fact))
    parent = parent_guard.check(audit)
    need(parent["status"] == "PASS_COMPLETE_TYPED3104_SCOPED_POSITIVE64_RECEIVING_SOURCE_CONTROLS"
         and parent["cases"] == 3104 and parent["native_sessions_required"] == 194
         and parent["committed_backwards_required"] == 24832
         and parent["lifetime_phases_required"] == 49664
         and parent["unsupported_direct_sessions_required"] == 4
         and parent["unsupported_direct_refusals_required"] == 24
         and parent["resource_sessions_required"] == 12
         and parent["resource_allocation_failures_required"] == 96
         and parent["resource_backward_recoveries_required"] == 96
         and parent["six_original_stage_deadlines"] == STAGE_DEADLINES
         and parent["native_executed"] is parent["Torch_executed"] is False
         and parent["original_failure_reclassified"] is False,
         "both whole original canonical and initial-page source guards and every numerical/control obligation rerun")
    ledger = audit.json(HERE / "complete-receiving-edits.json")
    source_inverses = receiver_sources(audit, ledger)
    domain_inverses = domain_source_inverses(audit)
    entries = {name: original.module(HERE / (name + ".py"),
                    "canonical_leaf2440_actual_" + name, audit,
                    ledger["sources"][name + ".py"]["current"])
               for name in ("native", "replay", "negative", "resources", "launch", "qualify")}
    program, predicates = entries["native"].program, entries["native"].program.predicates
    need(len(predicates.CODE_FIELDS) == 19
         and sorted(predicates.CODE_FIELDS) == parent["complete_CodeType_fields"],
         "all nineteen original immutable CodeType fields, lines and nested values remain explicit")
    census = program.predicate_census(program)
    entry_census = {name: predicates.assert_actual_module(value) for name, value in entries.items()}
    for name in ("replay", "negative", "resources", "qualify"):
        other = entries[name].program
        need(other.predicate_census(other) == census, "all actual receiving entries share the same full source/code graph")
    guard = actual_guard(predicates, audit)
    old_check = original.module(original.OLD_NATIVE / "native_check.py",
        "canonical_leaf2440_complete_original_native_control_source", audit, original.OLD_CHECK)
    controls = current_code_controls(old_check, program, audit)
    constants, stability = predicates.code_constant_controls(), predicates.code_reference_stability()
    need(constants == parent["complete_CodeType_constant_controls"]
         and stability == parent["complete_CodeType_reference_stability"],
         "all original typed constants and retained-reference CodeType controls remain exact")

    original_owner = original.module(ROOT / original.ORIGINAL["base_observer.py"]["path"],
        "canonical_leaf2440_original_owner_reader", audit,
        fixed_fact(original.ORIGINAL["base_observer.py"]))
    current_owner = program.observer.old
    need(Path(current_owner.__file__).resolve(strict=True) == HERE / "base_observer.py"
         and program.observer.Memory.descriptor_pages is current_owner.Memory.descriptor_pages,
         "the actual numeric graph inherits the exact whole corrected initial-page reader")
    page_controls = original.method_controls(original_owner, current_owner, predicates)
    need(page_controls["controls"] == 25
         and page_controls["only_changed_outcomes"] == ["next1-absent-pair"],
         "all original25 ordinary method controls are rerun against the actual receiving reader")

    source_proof, fixed = source_and_builder(audit, program.admission, predicates)
    paths = [Path("/ordinary-source-plan") / name for name in ("binary", "candidate", "reference", "output")]
    domain_reference = Path("/ordinary-source-plan/domain-reference")
    plan = entries["launch"].stages(*paths,domain_reference)
    original_plan = json.loads(canonical(plan))
    for row in original_plan:
        if row[0] in ("negative-native","negative-replay"):
            need(row[2].count("--reference") == 1
                 and row[2][row[2].index("--reference")+1] == str(domain_reference),
                 "both complete auxiliary entries use the separate independent actual observations")
            index = row[2].index("--reference")
            del row[2][index:index+2]
    need([row[0] for row in plan] == STAGE_NAMES
         and [row[3] for row in plan] == STAGE_DEADLINES
         and original_plan == parent["whole_stage_plan"],
         "all six original process arguments and deadlines remain after removing only the added auxiliary reference")
    entries["launch"].fix_source.directory_contract(audit.read(HERE / "launch.py"))
    recipes = program.fixtures.cases()
    negative, resources = entries["negative"], entries["resources"]
    refusals, limited = negative.population(), resources.resource_population()
    execute, resource_derivation = resources.execution_derivation()
    memory, refusal_derivation = negative.refusal_memory()
    need(len(recipes) == 3104 and program.fixtures.digest(recipes) == parent["population_sha256"]
         and program.fixtures.coverage(recipes) == parent["coverage"]
         and refusals == parent["complete_refusal_population"]
         and limited == parent["complete_resource_population"]
         and [resources.LOW, resources.HIGH] == parent["original_resource_limits"] == [20 << 20, 128 << 20]
         and resources.giant_operand() == parent["original_allocation_failure_operand"],
         "every original recipe, both raw16 dtypes, refusal case, resource operand and limit retained")
    need(resource_derivation["explicit_call_replacements"] == 4
         and resource_derivation["complete_original_function_inverse"] is True
         and resource_derivation["all_original_math_Owner_lifecycle_refusal_predicates_unchanged"] is True
         and refusal_derivation["explicit_domain_replacements"] == 1
         and refusal_derivation["complete_original_inverse"] is True
         and predicates.code_identity(execute.__code__) == resource_derivation["entire_actual_CodeType"]
         and predicates.code_identity(memory.validate_descriptor.__code__) == refusal_derivation["actual_CodeType"],
         "both whole original derived auxiliary functions retain every actual numerical and physical predicate")
    wire_source = program.admission.leaf_wire_abi(audit)
    wire = old_check.wire_abi(program, wire_source)
    need(wire == parent["actual_wire"] and wire_source == parent["actual_leaf_wire_source"],
         "all original current request bytes and literal leaf202 ABI remain unchanged")
    domain = domain_source_controls(audit,negative,domain_inverses)
    fixed.update({fact["path"]:fixed_fact(fact) for fact in DOMAIN_DEFINITIONS["originals"].values()})
    producers = program.admission.source_inventory(audit)
    need(set(parent["complete_producers"]) <= set(producers)
         and {(HERE / name).relative_to(ROOT).as_posix() for name in FILES} <= set(producers),
         "every original producer remains in the complete expanded receiving source inventory")
    pins = {(HERE / name).relative_to(ROOT).as_posix(): identity(audit.read(HERE / name))
            for name in sorted(FILES - {"workflow-edits.json"})}
    pins.update(fixed)
    workflow = whole_workflow(audit, dict(sorted(pins.items())))
    need(program.predicate_census(program) == census
         and {name: predicates.assert_actual_module(value) for name, value in entries.items()} == entry_census
         and actual_guard(predicates, audit) == guard
         and negative.entry_census(negative) == domain["actual_native_and_reference_CodeTypes"]
         and domain_source_inverses(audit) == domain_inverses
         and program.admission.source_inventory(audit) == producers,
         "every actual source, complete CodeType and producer remains unchanged after all controls")
    complete = audit.recheck()
    result = dict(schema="heptatorch.typed3104.scoped-complete2487.source.v1",
        status="PASS_COMPLETE_TYPED3104_SCOPED_COMPLETE2487_RECEIVING_SOURCE_CONTROLS",
        original_failed_run=49804650246, original_diagnostic_run=49854344872,
        original_failure_reclassified=False, saved_diagnostic_replayed_here=False,
        native_HIA_changed=True,
        changed_native_functions=source_proof["complete_source_proof"]["changed_gateway_functions"] +
            source_proof["complete_source_proof"]["changed_scope_functions"],
        complete_original_scoped_source=parent,
        complete_original_scoped_guard_CodeTypes=predicates.assert_actual_module(parent_guard),
        complete_original_canonical_source=parent["complete_original_canonical_source"],
        complete_original_canonical_guard_CodeTypes=parent["complete_original_canonical_guard_CodeTypes"],
        complete_original_initial_page_source=parent["complete_original_initial_page_source"],
        complete_original_initial_page_guard_CodeTypes=predicates.assert_actual_module(original),
        scope_failed_run=49912204253, scope_failure_reclassified=False,
        latest_original_positive64_failed_run=49957146730,
        latest_original_positive64_failure_reclassified=False,
        original_canonical_leaf_return_and_legacy218_unchanged=True,
        scoped_positive_depth64_boundary_qualification_transferred=False,
        source_inverses=source_inverses, complete_canonical_source_and_builder=source_proof,
        actual_predicates=census, actual_entry_predicates=entry_census,
        actual_receiving_guard_CodeTypes=guard, complete_CodeType_fields=sorted(predicates.CODE_FIELDS),
        complete_current_CodeType_controls=controls,
        complete_CodeType_constant_controls=constants, complete_CodeType_reference_stability=stability,
        ordinary_method_input_controls=page_controls,
        whole_workflow_inverse=workflow, whole_stage_plan=plan,
        six_original_stage_deadlines=STAGE_DEADLINES,
        cases=3104, population_sha256=program.fixtures.digest(recipes), coverage=program.fixtures.coverage(recipes),
        native_sessions_required=194, committed_backwards_required=24832, lifetime_phases_required=49664,
        original_root_requires_grad_return_equality_unchanged=True,
        complete_refusal_population=refusals, historical2440_direct_refusals_required=24,
        complete_current_domain=domain, complete_domain_source_inverses=domain_inverses,
        original_supported_forward_requests_required=8, original_direct_refusals_required=16,
        nonuniform_companion_forward_requests_required=8, nonuniform_companion_refusals_required=16,
        current_domain_sessions_required=8,current_domain_backwards_required=48,
        current_domain_lifetime_phases_required=128,complete_resource_population=limited,
        resource_sessions_required=12, original_resource_limits=[resources.LOW, resources.HIGH],
        resource_allocation_failures_required=96, resource_backward_recoveries_required=96,
        complete_resource_execute_derivation=resource_derivation,
        complete_historical2440_refusal_decoder_source=refusal_derivation,
        historical24_refusal_qualification_transferred=False,
        original_allocation_failure_operand=resources.giant_operand(),
        actual_wire=wire, actual_leaf_wire_source=wire_source,
        complete_producers=producers, complete_inputs=complete,
        native_executed=False, Torch_executed=False, native_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    return json.loads(canonical(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(canonical({name: result[name] for name in
        ("status", "cases", "native_sessions_required", "committed_backwards_required",
         "lifetime_phases_required", "native_HIA_changed", "native_executed", "Torch_executed")}))


if __name__ == "__main__":
    main()
