"""Five complete source inverses around unchanged archived native observers."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

EXTRA="tools/current_runtime/successor_image16_v1/"
IDENTITY_SHA="5848d45858b16e20c61722e6c83126c77b8318dd0885862406f9821dbb87ada4"
BASIS_SHA="02cf458d97b8220502abc30781a0a2d8d9783b0b304067c214b28e86e3f6d167"
REWRITE_SHA="0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
ORIGINALS={
  "tests/current_runtime_historical/profile.py": {
    "bytes": 17288,
    "sha256": "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
  },
  "tests/sum_f32_review/fusion_support.py": {
    "bytes": 13022,
    "sha256": "a6c9639e16d4ac030c86b63e177bc830b70745519be557915bfd7c1ee16a4084"
  },
  "tests/current_runtime_legacy/sum32.py": {
    "bytes": 22296,
    "sha256": "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"
  },
  "tests/current_runtime_asstrided/worker.py": {
    "bytes": 10351,
    "sha256": "c81f5eb69cdd98847f10e28280588dec03a369e3fd94ca3a41ad2d2bf4f20bc0"
  },
  "tests/current_runtime_legacy/run.py": {
    "bytes": 14963,
    "sha256": "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"
  }
}
TARGETS=tuple(ORIGINALS)
PREFIX="_archive35_"

def need(value,message):
    if not value:raise ValueError("archive8 source inverse: "+message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def source_paths():
    here=Path(__file__).resolve().parent
    return [Path(__file__).resolve(),here/"full35_archived_process_identity.py",
       here/"full35_archived_process_basis.json",here/"resource_process_identity.py",
       here/"full35_entry_classifier.py",here/"full35_entry_classifier_basis.json"]

def inverse(raw,proof):
    need(proof["whole_file_inverse_exact"] is True and sha(raw)==proof["derived_sha256"],"actual whole derived stage")
    for row in reversed(proof["replacements"]):
        old,new=row["before"].encode(),row["after"].encode()
        need(type(row["count"]) is int and row["count"]==1 and raw.count(new)==1,"unique whole inverse edit")
        raw=raw.replace(new,old,1)
    need(sha(raw)==proof["original_sha256"],"complete predecessor bytes")
    return raw

def loader(identity_path):
    return (
        "import hashlib as _archive35_hashlib\n"
        "import types as _archive35_types\n"
        "_archive35_path = Path("+repr(str(identity_path))+")\n"
        "_archive35_bytes = _archive35_path.read_bytes()\n"
        "if _archive35_hashlib.sha256(_archive35_bytes).hexdigest() != "+repr(IDENTITY_SHA)+":\n"
        "    raise ValueError('complete fixed archive8 identity producer')\n"
        "_archive35_identity = _archive35_types.ModuleType('full35_archived_observer_identity')\n"
        "_archive35_identity.__file__ = str(_archive35_path)\n"
        "sys.modules[_archive35_identity.__name__] = _archive35_identity\n"
        "exec(compile(_archive35_bytes, str(_archive35_path), 'exec', dont_inherit=True, optimize=0), _archive35_identity.__dict__)\n"
    )

def derive(raw,relative,rewrite,*,profile,identity_path,capture_root,policy_path,
           original_raw,prior_stages):
    need(type(raw) is bytes and relative in TARGETS and type(original_raw) is bytes,"declared complete original subject")
    expected=ORIGINALS[relative]
    need((len(original_raw),sha(original_raw))==(expected["bytes"],expected["sha256"]),"fixed historical whole source")
    restored=raw
    for proof in reversed(prior_stages):restored=inverse(restored,proof)
    need(restored==original_raw,"every existing complete prior inverse retained")
    need(profile["source_sha256"]==SOURCE and profile["native_sha256"]==IMAGE
         and type(profile["functions"]) is int and profile["functions"]==2831
         and type(profile["units"]) is int and profile["units"]==54,"fixed complete actual2831 profile")
    need(sha(Path(rewrite.__file__).read_bytes())==REWRITE_SHA,"whole independent original rewrite implementation")
    identity_path=Path(identity_path).absolute();capture_root=Path(capture_root).absolute();policy_path=Path(policy_path).absolute()
    need(identity_path.resolve(strict=True)==identity_path and sha(identity_path.read_bytes())==IDENTITY_SHA,
         "fixed complete actual identity reader")
    need(capture_root.resolve(strict=False)==capture_root and policy_path.resolve(strict=False)==policy_path
         and not identity_path.is_relative_to(capture_root) and not capture_root.is_relative_to(identity_path.parent),
         "separate canonical frozen capture domain")
    text=raw.decode();need(PREFIX not in text,"new distinct loader namespace")
    # Imports use their own aliases and execute only after all original imports.
    top=ast.parse(raw).body
    import_nodes=[node for node in top if isinstance(node,(ast.Import,ast.ImportFrom))]
    need(import_nodes and any(isinstance(node,ast.ImportFrom) and node.module=="pathlib"
         and any(a.name=="Path" and a.asname is None for a in node.names) for node in import_nodes),
         "original Path binding")
    lines=text.splitlines(keepends=True);last=max(node.end_lineno for node in import_nodes)
    anchor="".join(lines[:last])
    need(text.startswith(anchor) and text.count(anchor)==1,"complete original import prefix")
    injected=anchor+loader(identity_path)
    changes=[dict(label="fixed whole archived identity loader after original imports",before=anchor,after=injected,count=1)]
    if relative.endswith("current_runtime_historical/profile.py"):
        old="        observer,owner,old_proof=original_make(repository,inputs,source_sha,image_sha)\n"
        new=old+"        _archive35_identity.bind_observer(observer, kind=config['suite'], capture_root=Path("+repr(str(capture_root))+"))\n"
        allowed=["execute_worker","execute_worker.observer_hook"]
    elif relative.endswith("sum_f32_review/fusion_support.py"):
        old="    return module, proof\n"
        new="    if not owner:\n        _archive35_identity.bind_observer(module, kind='sum_f32_17', capture_root=Path("+repr(str(capture_root))+"))\n"+old
        allowed=["adapted_parent"]
    elif relative.endswith("current_runtime_legacy/sum32.py"):
        old="        replay, reference_reader, owner, observer = admit_sources(args, out, inputs, helper.FUNCTIONS)\n"
        new=old+"        _archive35_identity.bind_observer(observer, kind='sum32', capture_root=Path("+repr(str(capture_root))+"))\n"
        allowed=["main"]
        a="        inputs.bind(helper_path, LEGACY_RUNNER_SHA)\n"
        b="        _archive35_identity.bind_dependency(helper_path, LEGACY_RUNNER_SHA, inputs.bind, Path("+repr(str(policy_path))+"))\n"
        changes.append(dict(label="whole legacy helper dependency inverse before actual import",before=a,after=b,count=1))
        a="                      build_admission_code_sha256=LEGACY_RUNNER_SHA)\n"
        b="                      historical_build_admission_code_sha256=LEGACY_RUNNER_SHA,\n                      build_admission_code_sha256=sha(inputs.bind(helper_path)))\n"
        changes.append(dict(label="explicit historical and actual complete helper identities",before=a,after=b,count=1))
    elif relative.endswith("current_runtime_asstrided/worker.py"):
        old="                code=driver.main()\n"
        new="                with _archive35_identity.observer_loader(observer_path, kind='asstrided16', capture_root=Path("+repr(str(capture_root))+")):\n                    code=driver.main()\n"
        allowed=["main"]
    else:
        need(relative=="tests/current_runtime_legacy/run.py","exact fifth original subject")
        old='            row = {"name": name, "expected_cases": suite["cases"], "argv": command, "status": "RUNNING"}\n'
        new="            command = _archive35_identity.original_command(command, kind='original76', capture_root=Path("+repr(str(capture_root))+"), observer=observer)\n"+old
        allowed=["main"]
    changes.append(dict(label="surround original observer without changing original numeric or Owner bodies",before=old,after=new,count=1))
    for row in changes:
        need(text.count(row["before"])==1 and row["after"] not in text,"unique complete source anchor")
    derived,proof=rewrite.derive(raw,changes,allowed)
    need(inverse(derived,proof)==raw,"whole actual predecessor inverse")
    recovered=derived
    for stage in reversed([*prior_stages,proof]):recovered=inverse(recovered,stage)
    need(recovered==original_raw,"complete original historical source remains exactly recoverable")
    proof["archive_process_identity"]=dict(schema="heptatorch.original35.archived-process-source.v1",
       relative=relative,source_sha256=SOURCE,native_sha256=IMAGE,capture_root=str(capture_root),
       identity_path=str(identity_path),identity_sha256=IDENTITY_SHA,
       policy_path=str(policy_path),historical_original=expected,
       original_comparison_and_Owner_bodies_modified=False,original_assertions_removed=False,
       original_process_deadlines_changed=False,original_wire_methods_modified=False,
       source_only=True,native_executed=False,Torch_executed=False,
       actual_population_still_requires_fresh_original_execution=True)
    return derived,proof
