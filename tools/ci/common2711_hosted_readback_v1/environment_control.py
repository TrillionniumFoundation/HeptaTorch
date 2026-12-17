#!/usr/bin/env python3
"""Actual child-environment checks using only fixed public non-secret dummy values."""
import argparse
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_env_control_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
DUMMY_TOKEN = "PUBLIC_NON_SECRET_ENV_CONTROL_2711"
DUMMY_PROXY = "http://127.0.0.1:9"
DUMMY_NO_PROXY = "localhost,127.0.0.1"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expect", choices=("download", "isolated"), required=True)
    args = parser.parse_args()
    adapter = C.load(HERE / "download_resource.py", "common2711_env_control_adapter")
    forward = args.expect == "download"
    for name in adapter.ENV_NAMES:
        expected = DUMMY_TOKEN if name == "GITHUB_TOKEN" else (
            DUMMY_NO_PROXY if name.lower() == "no_proxy" else DUMMY_PROXY)
        if forward:
            C.need(os.environ.get(name) == expected, "exact public dummy allowlisted environment reaches download child")
        else:
            C.need(name not in os.environ, "ordinary child retains the complete original credential-free environment")
    C.need("HEPTATORCH_READBACK_UNLISTED_ENV" not in os.environ
           and "GITHUB_WORKSPACE" not in os.environ, "no additional environment variable is forwarded")
    allowed = {"PATH", "LANG", "LC_ALL", "LC_CTYPE"}
    if forward:
        allowed.update(adapter.ENV_NAMES)
    C.need(set(os.environ) <= allowed, "complete actual child environment contains only the explicit keys")
    transport = C.load(HERE / "transport.py", "common2711_env_control_transport")
    transport.validate_restore_parent(C.HOST.parent / "readback2711-public-environment-control")
    wrong_refused = False
    try:
        transport.validate_restore_parent(C.HOST.parent.parent / "wrong-original-workdir")
    except ValueError:
        wrong_refused = True
    C.need(wrong_refused, "restore rejects the wrong literal parent without reading GITHUB_WORKSPACE")
    print(json.dumps(dict(status="PASS_PUBLIC_DUMMY_CHILD_ENVIRONMENT_AND_LITERAL_RESTORE_PARENT",
                          phase=args.expect, forwarded_names=list(adapter.ENV_NAMES) if forward else [],
                          all_dummy_values_matched=True, no_environment_values_printed=True,
                          unlisted_and_workspace_environment_absent=True,
                          original_restore_parent_checked_without_environment=True,
                          wrong_restore_parent_refused=True, native_executed=False, Torch_executed=False),
                     sort_keys=True))


if __name__ == "__main__":
    main()
