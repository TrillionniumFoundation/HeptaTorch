"""Download-only credential/proxy forwarding with two complete source inverses."""
import ast
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_download_resource_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
ENV_NAMES = ("GITHUB_TOKEN", "HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "NO_PROXY",
             "https_proxy", "http_proxy", "all_proxy", "no_proxy")


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def derive(original):
    path = C.ROOT / "tools/ci/common2699_original_groups_v1/resource.py"
    raw = path.read_bytes()
    C.need(C.identity(path) == C.lock()["shared_sources"][str(path.relative_to(C.ROOT))],
           "entire fixed shared resource supervisor")
    body, original_process_inverse = original.derived_process()
    before_env = b"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})"
    after_env = (
        "env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8',\n"
        "                     **{name: os.environ[name] for name in " + repr(ENV_NAMES)
        + " if name in os.environ}})"
    ).encode()
    C.need(body.count(before_env) == 1 and after_env not in body,
           "one complete original minimal child-environment literal")
    download_body = body.replace(before_env, after_env)
    C.need(download_body.replace(after_env, before_env) == body,
           "whole original resource-instrumented process restores exactly")
    old_defs, new_defs = definitions(body), definitions(download_body)
    C.need(old_defs.keys() == new_defs.keys()
           and [name for name in old_defs if old_defs[name] != new_defs[name]] == ["execute"],
           "all original PID/incarnation/cleanup definitions are byte-identical")
    before_call = b"    body, inverse = derived_process()\n"
    after_call = b"    body, inverse = _DOWNLOAD_ONLY_PROCESS()\n"
    C.need(raw.count(before_call) == 1 and after_call not in raw,
           "one explicit private process-producer binding in the resource executor")
    resource_body = raw.replace(before_call, after_call)
    C.need(resource_body.replace(after_call, before_call) == raw,
           "whole original shared resource source restores exactly")
    old_resource_defs, new_resource_defs = definitions(raw), definitions(resource_body)
    C.need(old_resource_defs.keys() == new_resource_defs.keys()
           and [name for name in old_resource_defs
                if old_resource_defs[name] != new_resource_defs[name]] == ["execute"],
           "every original observation/violation/source-inverse function is unchanged")
    proof = dict(schema="heptatorch.common2711.read-only-download.environment-inverse.v2",
                 original_resource=dict(bytes=len(raw), sha256=C.sha(raw)),
                 derived_resource=dict(bytes=len(resource_body), sha256=C.sha(resource_body)),
                 resource_replacement=dict(before=before_call.decode(), after=after_call.decode(), occurrences=1),
                 original_complete_resource_process_inverse=original_process_inverse,
                 original_instrumented_process=dict(bytes=len(body), sha256=C.sha(body)),
                 derived_download_process=dict(bytes=len(download_body), sha256=C.sha(download_body)),
                 environment_replacement=dict(before=before_env.decode(), after=after_env.decode(), occurrences=1),
                 explicitly_forwarded_environment_names=list(ENV_NAMES),
                 environment_values_recorded=False, credential_in_argv_or_source=False,
                 whole_original_resource_file_inverse=True,
                 whole_original_instrumented_process_inverse=True,
                 original_exact_PID_cleanup_stream_and_EOF_predicates_unchanged=True,
                 actual_download_phase_only=True,
                 other_three_read_only_phases_use_original_minimal_environment=True)
    module = types.ModuleType("common2711_private_download_resource_executor")
    module.__file__ = str(path)
    module.__dict__["_DOWNLOAD_ONLY_PROCESS"] = lambda: (download_body, proof)
    exec(compile(resource_body, str(HERE / "derived-download-resource.py"), "exec"), module.__dict__)
    C.need(path.read_bytes() == raw, "original shared source was never edited")
    return module, proof
