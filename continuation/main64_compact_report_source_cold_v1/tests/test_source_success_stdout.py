#!/usr/bin/env python3
"""Finite adapter-only tests, not SOURCE/cold/numeric qualification.

Run with CPython 3.12:
  python3.12 -I -S -B <this-file> --repository <complete-repository>

These tests verify identities/AST without executing the five original programs.
Dispatch doubles and subprocess noise use TEST_ADAPTER_ONLY, never an original
success result. No original build, HIA, report, or numerical population runs.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

ADAPTER = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/source_success_stdout.py","blob_sha":"c133b3b980da4e41bde5ed0853e0130df29a17e7","bytes":10314,"sha256":"fbc3dac9291191e901998fb74db9f822ec4974f5af5f25c4b53c7f86a5174047"}
Q_CANDIDATE = {"path":"continuation/main64_compact_report_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"1830407f084cb9e49070b0b01b672730035b0ed4","bytes":62309,"sha256":"a552ba51fefc1e7052d30c285b94a9e39d228cd28cbc99f832565c3bc4772d53"}
Q_BEFORE = {"path":"continuation/main64_nll_projection_reverse_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"af7cbd815f49803d2bc5e1c9b8960f0a3262ed17","bytes":51543,"sha256":"b41e0b294fe0466445738c0cf38b96960c061ef47dbbf507436f3c68a2c16bdb"}
TEST_STATUS = "TEST_ADAPTER_ONLY"
REPOSITORY = None


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def pinned(pin):
    raw = (REPOSITORY / pin["path"]).read_bytes()
    expected = {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("test source identity: " + pin["path"])
    return raw


def functions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    return {node.name: "".join(lines[node.lineno - 1:node.end_lineno])
            for node in tree.body if isinstance(node, ast.FunctionDef)}


def simple_constants(raw):
    result = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name):
                try:
                    result[target.id] = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    pass
    return result


# The current Q changes only five complete immutable binding headers.
# Recover its exact archive parent before applying all original stdout tests.
Q_LOCAL_BINDING_PARENT = {"path":"continuation/main64_recovery_archive_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"33a1970bd65a4da49f6cf0c107b9514b1d1d88e5","bytes":59898,"sha256":"d00953783ccbcebde99e944b57b404e9ff078e93921c95013b29433bc53a4f59"}
LOCAL_BINDING_EDITS = [{"before":"PREFIX = \"continuation/main64_recovery_archive_source_cold_v1/cold-source-adapter-v1/\"\n","after":"PREFIX = \"continuation/main64_recovery_archive_local_compute_source_cold_v1/cold-source-adapter-v1/\"\n"},{"before":"MATERIALIZER = {\"path\":\"continuation/main64_recovery_archive_source_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"052eeda45ced1b3e7bd8491a62467d74e4a767f7\",\"bytes\":56606,\"sha256\":\"3d84b2f4805be8aded7bff9db493b64a2eb5bf81553a39d16a5adef1379cc098\"}\n","after":"MATERIALIZER = {\"path\":\"continuation/main64_recovery_archive_local_compute_source_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"7d9b4ac04b202b4f1230e15cf34dbbe77d390b46\",\"bytes\":56592,\"sha256\":\"930388bf8ca730ec5f4d886045058dc1b1af15524a05d2c82a7d0717ea2eae1d\"}\n"},{"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_recovery_archive_source_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"a45914bcb038b3d9a98f57e1d0ec1223be443252\",\"bytes\":407310,\"sha256\":\"d1d52d179989a5f70342d11e39e7dd0ec13f27ba2d9b37f68378cbe232422c25\"}\n","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_recovery_archive_local_compute_source_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"c055ed0071decc7a818400d0e41faac6f394d841\",\"bytes\":407557,\"sha256\":\"c1027fcc6c6a7a0b37baebd9f3f66affd46540d55761668916c4d2e82e5f01c2\"}\n"},{"before":"SOURCE_BATCH = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"6a2a5f0fd0d517b000e286ba4244f777b63845da\",\"bytes\":47675,\"sha256\":\"1776b95d31898a9be5eae42929269ad3e4a17d3aa6643b2c12996916aa52a601\"}\n","after":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_local_compute_reuse_v1/batch_source.py\",\"blob_sha\":\"4f231b5ba0093f2ce981265fbe501aaf78008012\",\"bytes\":50367,\"sha256\":\"3713514b5da7e08ed32468b8ef221aef214cf2384db4f3fe3d8f48a5d1e48911\"}\n"},{"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/source-cascade-v1/input.json\",\"blob_sha\":\"a6e41f75eca553279d945ece6c8c29164c091164\",\"bytes\":342198,\"sha256\":\"31be4a71d4d4a4811a383b407db22c41a602362f59d0053f82409e62fb0d8cc4\"}\n","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_local_compute_reuse_v1/input.json\",\"blob_sha\":\"d2bbabd0fd77dad9a7b26278cadd8a836aed8927\",\"bytes\":342445,\"sha256\":\"ade71222605d08d1ee4eca70cb6a88474eff339bfc553a95d3042b01624c878a\"}\n"}]
LOCAL_BATCH = {"program":{"path":"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/batch_source.py","blob_sha":"061a2f8152c3c0cd783f9bc60d328b77e7903248","bytes":58290,"sha256":"355a4f3ad3c836e5433b8475add887c1540e9c085005114953d42d4fb86fc012"},"input":{"path":"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/input.json","blob_sha":"193fb0cbb183e095043abe046ca3c8a65b976d86","bytes":342477,"sha256":"626edc4b18667d0c2406b32609b3ac0b6054425e042a621c7f4553f8114a30ff"}}
CURRENT_BATCH = {"program":{"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/batch_source.py","blob_sha":"e2e08e65c494f85a918f3eb5a34c06ee603c08ef","bytes":65002,"sha256":"f912675031abf29c2cfcf6fa622ae78e61fc47bcc505f2fe1eb54dd5a530d4e8"},"input":{"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/input.json","blob_sha":"dc143962b42d6fcf49799a7584576e69c8e0ed56","bytes":356123,"sha256":"6d71e4c258a62f7b7c5ded24734afd092e086f2130c43fa20b7eaedb804f02d3"}}



Q_HEADER_PARENT = {"path":"continuation/main64_recovery_archive_local_compute_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"414040515a0b1e24d5b43419fb549e50122866df","bytes":59912,"sha256":"c8164813ffd399b6c2f3b36bfe647029fad0b5f838a03124fcefaabb812ec37a"}
HEADER_EXACT_EDITS = [{"before":"PREFIX = \"continuation/main64_recovery_archive_local_compute_source_cold_v1/cold-source-adapter-v1/\"\n","after":"PREFIX = \"continuation/main64_source_batch_header_scan_reuse_v1/cold-source-adapter-v1/\"\n","occurrences":1},{"before":"MATERIALIZER = {\"path\":\"continuation/main64_recovery_archive_local_compute_source_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"7d9b4ac04b202b4f1230e15cf34dbbe77d390b46\",\"bytes\":56592,\"sha256\":\"930388bf8ca730ec5f4d886045058dc1b1af15524a05d2c82a7d0717ea2eae1d\"}\n","after":"MATERIALIZER = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"95fa26897abf9f3533ce86c2ddd23dae92d151ce\",\"bytes\":56549,\"sha256\":\"fc0ea18f64544a7b38f752863d204820cbf73207cdf91ba51c8c46fe088ab6f5\"}\n","occurrences":1},{"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_recovery_archive_local_compute_source_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"c055ed0071decc7a818400d0e41faac6f394d841\",\"bytes\":407557,\"sha256\":\"c1027fcc6c6a7a0b37baebd9f3f66affd46540d55761668916c4d2e82e5f01c2\"}\n","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/observing-source-v1/input.json\",\"blob_sha\":\"35e4de3bb24b261ac0862bd9a01b7051f27f8343\",\"bytes\":407597,\"sha256\":\"0915ac782f028663f223f6bc71504bb671573f917412a3b9afd4c6d0ea623d9f\"}\n","occurrences":1},{"before":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_local_compute_reuse_v1/batch_source.py\",\"blob_sha\":\"4f231b5ba0093f2ce981265fbe501aaf78008012\",\"bytes\":50367,\"sha256\":\"3713514b5da7e08ed32468b8ef221aef214cf2384db4f3fe3d8f48a5d1e48911\"}\n","after":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"061a2f8152c3c0cd783f9bc60d328b77e7903248\",\"bytes\":58290,\"sha256\":\"355a4f3ad3c836e5433b8475add887c1540e9c085005114953d42d4fb86fc012\"}\n","occurrences":1},{"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_local_compute_reuse_v1/input.json\",\"blob_sha\":\"d2bbabd0fd77dad9a7b26278cadd8a836aed8927\",\"bytes\":342445,\"sha256\":\"ade71222605d08d1ee4eca70cb6a88474eff339bfc553a95d3042b01624c878a\"}\n","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/input.json\",\"blob_sha\":\"193fb0cbb183e095043abe046ca3c8a65b976d86\",\"bytes\":342477,\"sha256\":\"626edc4b18667d0c2406b32609b3ac0b6054425e042a621c7f4553f8114a30ff\"}\n","occurrences":1}]
# The own-main-thread wrapper is an additional diagnostic binding.  Restore
# the complete HEADER Q before running every original stdout assertion.
Q_MAIN_THREAD_PARENT = {"path":"continuation/main64_source_batch_header_scan_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"b1b0e8c76700dd3e68d715ed67fb80f24833e0e2","bytes":59908,"sha256":"f8578b67ab4455c6376a55205937560a3da05c2a0e4b6785f9db6b1f1b8c2d4e"}
MAIN_THREAD_EXACT_EDITS = [{"name":"explicit diagnostic scope","count":1,"before":"provider; original5771 independent physical-file qualification is not reused.\n","after":"provider; original5771 independent physical-file qualification is not reused.\nOnly the two original 600-second Batch phases use the fixed own-main-thread\nsampler; their original thirteen-word inner argv and all raw streams remain.\nThe optional bounded sidecar never establishes SOURCE or native qualification.\n"},{"name":"new Q prefix","count":1,"before":"PREFIX = \"continuation/main64_source_batch_header_scan_reuse_v1/cold-source-adapter-v1/\"","after":"PREFIX = \"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/cold-source-adapter-v1/\""},{"name":"new Q input schema","count":1,"before":"SCHEMA = \"heptatorch.main64-final-observing-two-cold.input.v1\"","after":"SCHEMA = \"heptatorch.main64-own-main-thread-diagnostic-two-cold.input.v1\""},{"name":"two fixed diagnostic authority constants","count":1,"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/input.json\",\"blob_sha\":\"193fb0cbb183e095043abe046ca3c8a65b976d86\",\"bytes\":342477,\"sha256\":\"626edc4b18667d0c2406b32609b3ac0b6054425e042a621c7f4553f8114a30ff\"}\n","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/input.json\",\"blob_sha\":\"193fb0cbb183e095043abe046ca3c8a65b976d86\",\"bytes\":342477,\"sha256\":\"626edc4b18667d0c2406b32609b3ac0b6054425e042a621c7f4553f8114a30ff\"}\nSOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_source_batch_main_thread_diagnostic_v1/sample_main_thread.py\",\"blob_sha\":\"1360fe740a1722d0537dcbb29f1678f8a4c009c6\",\"bytes\":21913,\"sha256\":\"f5e9965224ac016e5c76a7a72f869ffad14fa05808d15e5b541202e6a81135e2\"}\nSOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_source_batch_main_thread_diagnostic_v1/input.json\",\"blob_sha\":\"5c5f76dd19bfd1f9143e27baffbe908773fe49ac\",\"bytes\":3373,\"sha256\":\"292cc3a384ec1ffdc51233e7f20cf08a59e4fdcdc519d5fd52dca73eedf7e59f\"}\n"},{"name":"complete pins before repository access","count":1,"before":"            (\"source-batch\", SOURCE_BATCH), (\"source-batch-input\", SOURCE_BATCH_INPUT),\n","after":"            (\"source-batch\", SOURCE_BATCH), (\"source-batch-input\", SOURCE_BATCH_INPUT),\n            (\"source-batch-diagnostic\", SOURCE_BATCH_DIAGNOSTIC_PROGRAM),\n            (\"source-batch-diagnostic-input\", SOURCE_BATCH_DIAGNOSTIC_INPUT),\n"},{"name":"exact input and runtime additions","count":1,"before":"                 \"archive_recovery_driver\": RECOVERY_PROVIDER[\"driver\"]}\n","after":"                 \"archive_recovery_driver\": RECOVERY_PROVIDER[\"driver\"],\n                 \"source_batch_diagnostic_program\": SOURCE_BATCH_DIAGNOSTIC_PROGRAM,\n                 \"source_batch_diagnostic_input\": SOURCE_BATCH_DIAGNOSTIC_INPUT}\n"},{"name":"wrap only original batch argv","count":1,"before":"    phases = [(\"retained\", retained, 2040),\n","after":"    # The original twelve option words remain; each phase appends its mode.\n    # The fixed wrapper checks the complete thirteen-word original inner argv.\n    batch = (batch[:4] + [str(repository / SOURCE_BATCH_DIAGNOSTIC_PROGRAM[\"path\"]),\n             \"--diagnostic-input\", str(repository / SOURCE_BATCH_DIAGNOSTIC_INPUT[\"path\"]),\n             \"--diagnostic-input-sha256\", SOURCE_BATCH_DIAGNOSTIC_INPUT[\"sha256\"], \"--\"]\n             + batch[4:])\n    phases = [(\"retained\", retained, 2040),\n"},{"name":"replace PREFIX","count":1,"before":"PREFIX = \"continuation/main64_source_batch_main_thread_diagnostic_cold_v1/cold-source-adapter-v1/\"","after":"PREFIX = \"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/cold-source-adapter-v1/\""},{"name":"replace MATERIALIZER","count":1,"before":"MATERIALIZER = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"95fa26897abf9f3533ce86c2ddd23dae92d151ce\",\"bytes\":56549,\"sha256\":\"fc0ea18f64544a7b38f752863d204820cbf73207cdf91ba51c8c46fe088ab6f5\"}","after":"MATERIALIZER = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"746d581557a836d9d7da40aec1d055b08dc0c49e\",\"bytes\":56563,\"sha256\":\"ba7f8a8cdcd9d6f89bd18627f7a6cd7ac7192ca2f094ffe48176df798b11d727\"}"},{"name":"replace MATERIALIZER_INPUT","count":1,"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/observing-source-v1/input.json\",\"blob_sha\":\"35e4de3bb24b261ac0862bd9a01b7051f27f8343\",\"bytes\":407597,\"sha256\":\"0915ac782f028663f223f6bc71504bb671573f917412a3b9afd4c6d0ea623d9f\"}","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"354c7db1732af681d6bc12c76f1e43b9c53dc6d5\",\"bytes\":408201,\"sha256\":\"5dc67042b5a6cd3299ba44b222d970818fb48e1c89d8e45f0f42df140e17e52c\"}"},{"name":"replace SOURCE_BATCH","count":1,"before":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"061a2f8152c3c0cd783f9bc60d328b77e7903248\",\"bytes\":58290,\"sha256\":\"355a4f3ad3c836e5433b8475add887c1540e9c085005114953d42d4fb86fc012\"}","after":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"fcbbd0dafd3e8e13e2fa277fbd37e023c287ca00\",\"bytes\":61928,\"sha256\":\"731d6cbd95bb24bfc8b21c483feec5cdb9d80a25747692ac4184b2e824283348\"}"},{"name":"replace SOURCE_BATCH_INPUT","count":1,"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/input.json\",\"blob_sha\":\"193fb0cbb183e095043abe046ca3c8a65b976d86\",\"bytes\":342477,\"sha256\":\"626edc4b18667d0c2406b32609b3ac0b6054425e042a621c7f4553f8114a30ff\"}","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/input.json\",\"blob_sha\":\"b411da06d7c9c5d48a8e56fa7091c4e969a63c69\",\"bytes\":343059,\"sha256\":\"b9f2bd4e2daf630ba8cc6f113bfca0e000c052334b3871e0db778dad666bb745\"}"},{"name":"replace SOURCE_BATCH_DIAGNOSTIC_PROGRAM","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_source_batch_main_thread_diagnostic_v1/sample_main_thread.py\",\"blob_sha\":\"1360fe740a1722d0537dcbb29f1678f8a4c009c6\",\"bytes\":21913,\"sha256\":\"f5e9965224ac016e5c76a7a72f869ffad14fa05808d15e5b541202e6a81135e2\"}","after":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/sample_main_thread.py\",\"blob_sha\":\"5e5d13ea050dccf30ccea01881a92e0cda346539\",\"bytes\":21936,\"sha256\":\"8b309989dfab60eb0984027045edede782c6757666e259df4c77cecb2fc9d876\"}"},{"name":"replace SOURCE_BATCH_DIAGNOSTIC_INPUT","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_source_batch_main_thread_diagnostic_v1/input.json\",\"blob_sha\":\"5c5f76dd19bfd1f9143e27baffbe908773fe49ac\",\"bytes\":3373,\"sha256\":\"292cc3a384ec1ffdc51233e7f20cf08a59e4fdcdc519d5fd52dca73eedf7e59f\"}","after":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/input.json\",\"blob_sha\":\"03fcbad0ec098ba752c36aa57ceaee11b2db55c4\",\"bytes\":3396,\"sha256\":\"1784ca912fd9ef74d1d4b23901176483aa00a84c2e864ed78e9809e94c418cb7\"}"},{"name":"replace PREFIX","count":1,"before":"PREFIX = \"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/cold-source-adapter-v1/\"","after":"PREFIX = \"continuation/main64_scalar_frontend_cold_v1/cold-source-adapter-v1/\""},{"name":"replace MATERIALIZER","count":1,"before":"MATERIALIZER = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"746d581557a836d9d7da40aec1d055b08dc0c49e\",\"bytes\":56563,\"sha256\":\"ba7f8a8cdcd9d6f89bd18627f7a6cd7ac7192ca2f094ffe48176df798b11d727\"}","after":"MATERIALIZER = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"a039e0c239d6a8550dfbf0b4a9bd64f1ee495fab\",\"bytes\":89996,\"sha256\":\"d2c71bffa155a37bdd716c4bfb84a132127e9ae6c9321b1c6500afecf4af2f58\"}"},{"name":"replace MATERIALIZER_INPUT","count":1,"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"354c7db1732af681d6bc12c76f1e43b9c53dc6d5\",\"bytes\":408201,\"sha256\":\"5dc67042b5a6cd3299ba44b222d970818fb48e1c89d8e45f0f42df140e17e52c\"}","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"6167d6549c5719100fc6a97c838f3d98b454a101\",\"bytes\":421311,\"sha256\":\"398f174de5f6619ab0d25e3251afecd5fe7261995bec3bde1b03c12fe5f28364\"}"},{"name":"replace SOURCE_BATCH","count":1,"before":"SOURCE_BATCH = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"fcbbd0dafd3e8e13e2fa277fbd37e023c287ca00\",\"bytes\":61928,\"sha256\":\"731d6cbd95bb24bfc8b21c483feec5cdb9d80a25747692ac4184b2e824283348\"}","after":"SOURCE_BATCH = {\"path\":\"continuation/main64_scalar_frontend_source_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"dc6bd3f72b6f2f720de2c1fd4ac1852cc5f2db28\",\"bytes\":61898,\"sha256\":\"8fe2761fdd055c43bf334edb038033d27388024b429e1e4408ad7e9a7977794a\"}"},{"name":"replace SOURCE_BATCH_INPUT","count":1,"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/input.json\",\"blob_sha\":\"b411da06d7c9c5d48a8e56fa7091c4e969a63c69\",\"bytes\":343059,\"sha256\":\"b9f2bd4e2daf630ba8cc6f113bfca0e000c052334b3871e0db778dad666bb745\"}","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_scalar_frontend_source_v1/source-cascade-v1/input.json\",\"blob_sha\":\"959e598c93a79a3e9f8b9e0fe356374b9e0d8845\",\"bytes\":353514,\"sha256\":\"154eaa46433b8aee70281cea75469c63546367247df09c99f421faa83252400b\"}"},{"name":"replace SOURCE_BATCH_DIAGNOSTIC_PROGRAM","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/sample_main_thread.py\",\"blob_sha\":\"5e5d13ea050dccf30ccea01881a92e0cda346539\",\"bytes\":21936,\"sha256\":\"8b309989dfab60eb0984027045edede782c6757666e259df4c77cecb2fc9d876\"}","after":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/diagnostic-v1/sample_main_thread.py\",\"blob_sha\":\"01c9fd8d0f37a5eb2485da3737e8881774b3e155\",\"bytes\":21896,\"sha256\":\"df18d94d0b75ac422ed93c5df3d3b9a2070b7b9e8dd57d9548d75f4d54f5738c\"}"},{"name":"replace SOURCE_BATCH_DIAGNOSTIC_INPUT","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1/input.json\",\"blob_sha\":\"03fcbad0ec098ba752c36aa57ceaee11b2db55c4\",\"bytes\":3396,\"sha256\":\"1784ca912fd9ef74d1d4b23901176483aa00a84c2e864ed78e9809e94c418cb7\"}","after":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/diagnostic-v1/input.json\",\"blob_sha\":\"9ab2a088e37b83e7873a0a17ea83cca2826ccf3e\",\"bytes\":3356,\"sha256\":\"ba3325533c73e1f0789a2b87b7944598948d4e4b62e60e0fd6fbed78967fb3bc\"}"},{"name":"replace FINAL_SOURCE_PROGRAM","count":1,"before":"FINAL_SOURCE_PROGRAM = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/apply_source.py\",\"blob_sha\":\"7b892d6f4588bf7cd04196be91654f6a7f74a759\",\"bytes\":55482,\"sha256\":\"a249c5007bc7328c4c02e59dbe38f9e9c54fe31a9c436f370051ac47583c8327\"}","after":"FINAL_SOURCE_PROGRAM = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/apply_source.py\",\"blob_sha\":\"c4098d484ad614345f9d12c2de9dbb0575f06840\",\"bytes\":91605,\"sha256\":\"8ae484a9e33f30323276aaa33dfed57af35497d658c0cb9936e351c83de739ac\"}"},{"name":"replace FINAL_SOURCE_INPUT","count":1,"before":"FINAL_SOURCE_INPUT = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/input.json\",\"blob_sha\":\"9df114c66600e5ee569b7eaf944848c4ee2ac043\",\"bytes\":356310,\"sha256\":\"07179dc890365d37aed05ab2c308a253081fda6830d7a97decf73bb729c50038\"}","after":"FINAL_SOURCE_INPUT = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/input.json\",\"blob_sha\":\"65b686bd88c0633af0cf30026b7a31389d6c3f3e\",\"bytes\":386049,\"sha256\":\"4002e69157fcdb83743fba4664bdea9d4c2167845960a75f8eb024f0f411e9a4\"}"},{"name":"replace FINAL_SOURCE_DERIVATION","count":1,"before":"FINAL_SOURCE_DERIVATION = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/complete-source-derivation.json\",\"blob_sha\":\"7bf3f12bb744fb3ace6831d9563869c99144f188\",\"bytes\":1023893,\"sha256\":\"d530740159e7430ebe6f26b17456cba59b0cf3688b6f19b64bfbe2ca6b6fe596\"}","after":"FINAL_SOURCE_DERIVATION = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/complete-source-derivation.json\",\"blob_sha\":\"68ff3486b5a1ff2d051b7a7590fc000e76ab7d07\",\"bytes\":325998,\"sha256\":\"b08c3436ca5490dfecce82839157d169d51c4535293ddf6dcaa0f6214e57e074\"}"},{"name":"replace FINAL_SOURCE_READY","count":1,"before":"FINAL_SOURCE_READY = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/READY-source.json\",\"blob_sha\":\"2e3b2fb7f283cb87c933da459b2354cdefaac1a8\",\"bytes\":465842,\"sha256\":\"10c2f00b46df11bf79b7bf5e5d8f78d26cea5d3cc4534b2f993b21a6ede976c8\"}","after":"FINAL_SOURCE_READY = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/READY-source.json\",\"blob_sha\":\"b22b2965aff74d0108603c85da7e6ed1112d6114\",\"bytes\":62597,\"sha256\":\"4b2fc9496ce9ccca509420651bae4068f0a51d3ffea1082d11b4701ea4271254\"}"},{"name":"identity-reuse fixed PREFIX","count":1,"before":"PREFIX = \"continuation/main64_scalar_frontend_cold_v1/cold-source-adapter-v1/\"\n","after":"PREFIX = \"continuation/main64_pure_shrink_scope_cold_v1/cold-source-adapter-v1/\"\n"},{"name":"identity-reuse fixed MATERIALIZER","count":1,"before":"MATERIALIZER = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"a039e0c239d6a8550dfbf0b4a9bd64f1ee495fab\",\"bytes\":89996,\"sha256\":\"d2c71bffa155a37bdd716c4bfb84a132127e9ae6c9321b1c6500afecf4af2f58\"}\n","after":"MATERIALIZER = {\"path\":\"continuation/main64_pure_shrink_scope_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"acd9a722c2a0dda38c3586450516478457dcbf61\",\"bytes\":90046,\"sha256\":\"3b70f0f7b5d2510488b38412f1ba3ce3991e1f2fb10bb629b126d42b7249c43f\"}\n"},{"name":"identity-reuse fixed MATERIALIZER_INPUT","count":1,"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"6167d6549c5719100fc6a97c838f3d98b454a101\",\"bytes\":421311,\"sha256\":\"398f174de5f6619ab0d25e3251afecd5fe7261995bec3bde1b03c12fe5f28364\"}\n","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_pure_shrink_scope_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"46ad4c9e23f9b9dcfbc788dd595369572a8b2699\",\"bytes\":423966,\"sha256\":\"0c24660d56503ef8d7a8926491642f7e044da3bfec12431c8e05fe60a09082b6\"}\n"},{"name":"identity-reuse fixed SOURCE_BATCH","count":1,"before":"SOURCE_BATCH = {\"path\":\"continuation/main64_scalar_frontend_source_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"dc6bd3f72b6f2f720de2c1fd4ac1852cc5f2db28\",\"bytes\":61898,\"sha256\":\"8fe2761fdd055c43bf334edb038033d27388024b429e1e4408ad7e9a7977794a\"}\n","after":"SOURCE_BATCH = {\"path\":\"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/batch_source.py\",\"blob_sha\":\"e2e08e65c494f85a918f3eb5a34c06ee603c08ef\",\"bytes\":65002,\"sha256\":\"f912675031abf29c2cfcf6fa622ae78e61fc47bcc505f2fe1eb54dd5a530d4e8\"}\n"},{"name":"identity-reuse fixed SOURCE_BATCH_INPUT","count":1,"before":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_scalar_frontend_source_v1/source-cascade-v1/input.json\",\"blob_sha\":\"959e598c93a79a3e9f8b9e0fe356374b9e0d8845\",\"bytes\":353514,\"sha256\":\"154eaa46433b8aee70281cea75469c63546367247df09c99f421faa83252400b\"}\n","after":"SOURCE_BATCH_INPUT = {\"path\":\"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/input.json\",\"blob_sha\":\"dc143962b42d6fcf49799a7584576e69c8e0ed56\",\"bytes\":356123,\"sha256\":\"6d71e4c258a62f7b7c5ded24734afd092e086f2130c43fa20b7eaedb804f02d3\"}\n"},{"name":"identity-reuse fixed SOURCE_BATCH_DIAGNOSTIC_PROGRAM","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/diagnostic-v1/sample_main_thread.py\",\"blob_sha\":\"01c9fd8d0f37a5eb2485da3737e8881774b3e155\",\"bytes\":21896,\"sha256\":\"df18d94d0b75ac422ed93c5df3d3b9a2070b7b9e8dd57d9548d75f4d54f5738c\"}\n","after":"SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {\"path\":\"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/sample_main_thread.py\",\"blob_sha\":\"975225683aeaef30a76046e3c444749db24275a4\",\"bytes\":21910,\"sha256\":\"56d9fbf0d4099c9c6490dfb6de7be934f169908a27c0dede904f18a47360248d\"}\n"},{"name":"identity-reuse fixed SOURCE_BATCH_DIAGNOSTIC_INPUT","count":1,"before":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_scalar_frontend_cold_v1/diagnostic-v1/input.json\",\"blob_sha\":\"9ab2a088e37b83e7873a0a17ea83cca2826ccf3e\",\"bytes\":3356,\"sha256\":\"ba3325533c73e1f0789a2b87b7944598948d4e4b62e60e0fd6fbed78967fb3bc\"}\n","after":"SOURCE_BATCH_DIAGNOSTIC_INPUT = {\"path\":\"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/input.json\",\"blob_sha\":\"a8e6a88deffcb2397a7e24c73ac4f5f364309a99\",\"bytes\":3370,\"sha256\":\"b5f3130d883393478dd8426805543197d4f1988143219da976ea60338d5e981a\"}\n"},{"name":"identity-reuse fixed FINAL_SOURCE_PROGRAM","count":1,"before":"FINAL_SOURCE_PROGRAM = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/apply_source.py\",\"blob_sha\":\"c4098d484ad614345f9d12c2de9dbb0575f06840\",\"bytes\":91605,\"sha256\":\"8ae484a9e33f30323276aaa33dfed57af35497d658c0cb9936e351c83de739ac\"}\n","after":"FINAL_SOURCE_PROGRAM = {\"path\":\"continuation/main64_scalar_identity_reuse_source_v1/production-v1/apply_source.py\",\"blob_sha\":\"45b36e76cef345ed04c8905a4a964c90f6cdea66\",\"bytes\":91802,\"sha256\":\"a92db8025f7d7f6ce357e4d2bc93c352ac3d8778d61a812faf9107f1d5e10dd5\"}\n"},{"name":"identity-reuse fixed FINAL_SOURCE_INPUT","count":1,"before":"FINAL_SOURCE_INPUT = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/input.json\",\"blob_sha\":\"65b686bd88c0633af0cf30026b7a31389d6c3f3e\",\"bytes\":386049,\"sha256\":\"4002e69157fcdb83743fba4664bdea9d4c2167845960a75f8eb024f0f411e9a4\"}\n","after":"FINAL_SOURCE_INPUT = {\"path\":\"continuation/main64_scalar_identity_reuse_source_v1/production-v1/input.json\",\"blob_sha\":\"6196944104c0db1e2f311a50b35c4554e9de770e\",\"bytes\":387823,\"sha256\":\"bfabb5b088f89737fe0692dfe775849ff3cd6f1d0c8519523974ac7531e283f5\"}\n"},{"name":"identity-reuse fixed FINAL_SOURCE_DERIVATION","count":1,"before":"FINAL_SOURCE_DERIVATION = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/complete-source-derivation.json\",\"blob_sha\":\"68ff3486b5a1ff2d051b7a7590fc000e76ab7d07\",\"bytes\":325998,\"sha256\":\"b08c3436ca5490dfecce82839157d169d51c4535293ddf6dcaa0f6214e57e074\"}\n","after":"FINAL_SOURCE_DERIVATION = {\"path\":\"continuation/main64_scalar_identity_reuse_source_v1/production-v1/complete-source-derivation.json\",\"blob_sha\":\"dde17b96083f8b7d293023cc01416534b5438363\",\"bytes\":326199,\"sha256\":\"9d368b39c0e35514e421c6515f4367bb8bacc7a639467ee0bf9239dc0355ecd1\"}\n"},{"name":"identity-reuse fixed FINAL_SOURCE_READY","count":1,"before":"FINAL_SOURCE_READY = {\"path\":\"continuation/main64_scalar_frontend_source_v1/production-v1/READY-source.json\",\"blob_sha\":\"b22b2965aff74d0108603c85da7e6ed1112d6114\",\"bytes\":62597,\"sha256\":\"4b2fc9496ce9ccca509420651bae4068f0a51d3ffea1082d11b4701ea4271254\"}\n","after":"FINAL_SOURCE_READY = {\"path\":\"continuation/main64_scalar_identity_reuse_source_v1/production-v1/READY-source.json\",\"blob_sha\":\"734b28714c44ddc62e4eac8f1c1cac5aacff6f90\",\"bytes\":64577,\"sha256\":\"e0b5b415fd03cba4eec86ebc894f0cfe08275d91b2db25b97fdf3430d032eb15\"}\n"}]


Q_COMPACT_PARENT = {"path":"continuation/main64_pure_shrink_scope_cold_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"f0bcbc0f193c325e50befe5267174e7671195721","bytes":61414,"sha256":"0e3152024a48ca0f8eac1579d445157a289d768be239fb421c31abd0199493a2"}
COMPACT_REPORT_EXACT_EDITS = [{"name":"only new Q namespace","count":1,"before":"PREFIX = \"continuation/main64_pure_shrink_scope_cold_v1/cold-source-adapter-v1/\"\n","after":"PREFIX = \"continuation/main64_compact_report_source_cold_v1/cold-source-adapter-v1/\"\n"},{"name":"compact main report encoder writer and exact independently recomputed reader","count":1,"before":"def read_complete(bound, output):\n    require_bound()\n    P = bound[2]\n    result = calculate(bound, output)\n    raw = bound[11].read(output / \"REPORT.json\", limit=64 << 20)\n    require(raw == P.encode(result) and P.same(P.decode(raw), result),\n            \"entire independently recomputed final main64 report bytes/value\")\n    return dict(status=READ_STATUS, report=dict(path=str(output / \"REPORT.json\"), **P.identity(raw)),\n                value=result, numerical_qualification=False,\n                linked_HIA_image_executed=False, public_client_merge_complete=True)\n\n\n","after":"def encode_main_report(P, value):\n    return (P.json.dumps(\n        value, sort_keys=True, separators=(\",\", \":\"),\n        ensure_ascii=True, allow_nan=False) + \"\\n\").encode()\n\n\ndef put_main_report(P, path, value):\n    raw = encode_main_report(P, value)\n    P.need(len(raw) <= P.REPORT_LIMIT,\n           \"complete SOURCE report exceeds its fixed64MiB contract\")\n    path = Path(path)\n    P.no_links(path.parent)\n    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)\n    with os.fdopen(fd, \"wb\") as stream:\n        P.need(stream.write(raw) == len(raw), \"short complete report write\")\n        stream.flush()\n        os.fsync(stream.fileno())\n    check = P.Custody()\n    P.need(check.read(path, P.identity(raw), P.REPORT_LIMIT) == raw,\n           \"complete report write/readback\")\n    return dict(path=str(path), **P.identity(raw))\n\n\ndef read_complete(bound, output):\n    require_bound()\n    P = bound[2]\n    result = calculate(bound, output)\n    raw = bound[11].read(output / \"REPORT.json\", limit=64 << 20)\n    require(raw == encode_main_report(P, result)\n            and P.same(P.decode(raw), result),\n            \"entire independently recomputed final main64 report bytes/value\")\n    return dict(status=READ_STATUS, report=dict(path=str(output / \"REPORT.json\"), **P.identity(raw)),\n                value=result, numerical_qualification=False,\n                linked_HIA_image_executed=False, public_client_merge_complete=True)\n\n\n"},{"name":"only main REPORT writer call","count":1,"before":"        P.put_report(output / \"REPORT.json\", value)\n","after":"        put_main_report(P, output / \"REPORT.json\", value)\n"}]


def restore_compact_report_parent(raw):
    expected = {key: Q_CANDIDATE[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete compact-report Q candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(COMPACT_REPORT_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique compact-report after region")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_COMPACT_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete frozen pre-compact Q identity")
    rebuilt = text
    for edit in COMPACT_REPORT_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique compact-report before region")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete compact-report forward inverse")
    return parent


def restore_main_thread_parent(raw):
    raw = restore_compact_report_parent(raw)
    expected = {key: Q_COMPACT_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete own-main-thread Q candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(MAIN_THREAD_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique own-main-thread after region")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_MAIN_THREAD_PARENT[key]
                for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete HEADER Q parent identity")
    rebuilt = text
    for edit in MAIN_THREAD_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique own-main-thread before region")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete own-main-thread forward inverse")
    return parent


def restore_header_parent(raw):
    raw = restore_main_thread_parent(raw)
    expected = {key: Q_MAIN_THREAD_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete header-reuse cold candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(HEADER_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique header-reuse after fragment")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_HEADER_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete unchanged local-computation parent identity")
    rebuilt = text
    for edit in HEADER_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique header-reuse before fragment")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete header-reuse cold forward inverse")
    return parent

def restore_local_binding(raw):
    raw = restore_header_parent(raw)
    expected = {key: Q_HEADER_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete local-computation Q candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(LOCAL_BINDING_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique complete local-binding after header")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_LOCAL_BINDING_PARENT[key]
                for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete archive Q parent identity")
    rebuilt = text
    for edit in LOCAL_BINDING_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique complete local-binding before header")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete local-binding forward inverse")
    return parent


# Recover the exact diagnostic parent before reusing its original tests.
# The final Q is independently fixed above; every complete archive edit must
# reverse uniquely and rebuild the complete final candidate byte for byte.
Q_ARCHIVE_PARENT = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"443827fa7775e723eeff1cd91352d241b85a8751","bytes":57467,"sha256":"eddc59a9b67bc6f12af1d348aa6d2375d32e2c042ed2619c371f6a1d23120d14"}
ARCHIVE_EXACT_EDITS = [{"before":"PREFIX = \"continuation/main64_source_cli_success_stdout_adapter_v1/cold-source-adapter-v1/\"","after":"PREFIX = \"continuation/main64_recovery_archive_source_cold_v1/cold-source-adapter-v1/\""},{"before":"their original full reports and all original readback gates remain unchanged.\n","after":"their original full reports and all original readback gates remain unchanged.\nRetained recovery uses an explicitly bound archive custody/selected-output\nprovider; original5771 independent physical-file qualification is not reused.\n"},{"before":"MATERIALIZER = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"5bf217d14b14999856cdc42d1b030eea858b3980\",\"bytes\":51821,\"sha256\":\"cdff696cee3389df2fee8ab3b36512df90643df650f37ab59344eaf619235b2b\"}\n","after":"MATERIALIZER = {\"path\":\"continuation/main64_recovery_archive_source_cold_v1/observing-source-v1/materialize_source.py\",\"blob_sha\":\"052eeda45ced1b3e7bd8491a62467d74e4a767f7\",\"bytes\":56606,\"sha256\":\"3d84b2f4805be8aded7bff9db493b64a2eb5bf81553a39d16a5adef1379cc098\"}\n"},{"before":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_nll_projection_reverse_reuse_v1/observing-source-v1/input.json\",\"blob_sha\":\"3c813de50a7e683b3a3b523ad26c97bf4614512b\",\"bytes\":404611,\"sha256\":\"d24de3673de21a6fcdf9f6597c1c6ecc7802f38f5ad0e8169765f41644f669ce\"}\n","after":"MATERIALIZER_INPUT = {\"path\":\"continuation/main64_recovery_archive_source_cold_v1/observing-source-v1/input.json\",\"blob_sha\":\"a45914bcb038b3d9a98f57e1d0ec1223be443252\",\"bytes\":407310,\"sha256\":\"d1d52d179989a5f70342d11e39e7dd0ec13f27ba2d9b37f68378cbe232422c25\"}\n"},{"before":"\nSOURCE_BATCH = ","after":"\nRECOVERY_PROVIDER = {\n  \"program\": {\n    \"path\": \"continuation/main64_recovery_archive_provider_v1/archive_recovery_provider.py\",\n    \"blob_sha\": \"bae711fb242768521de0695277f61374c256ac22\",\n    \"bytes\": 31141,\n    \"sha256\": \"d3a7b9255ef7ec7675d51f243c192c317ffa8d8f9170f5e09159384a053cc47d\"\n  },\n  \"input\": {\n    \"path\": \"continuation/main64_recovery_archive_provider_v1/input.json\",\n    \"blob_sha\": \"5b7e6cc1e03b2994eb00f1494a07b43d7fb0f846\",\n    \"bytes\": 7643,\n    \"sha256\": \"6b1109de2e45db1f5bdff6f3386b1c4c60aaacde6614eb48cb82b887f7f18631\"\n  },\n  \"driver\": {\n    \"path\": \"continuation/main64_recovery_archive_provider_v1/run_recovery.py\",\n    \"blob_sha\": \"c6e3fe7a99ca50e0afe60418b36312d255dba6d1\",\n    \"bytes\": 3213,\n    \"sha256\": \"eb7899959c161bcca364fcc9d8dbdc3428c6b7d9a272261e7dea03af01181504\"\n  }\n}\nSOURCE_BATCH = "},{"before":"    for role, pin in (\n            (\"materializer\", MATERIALIZER), (\"materializer-input\", MATERIALIZER_INPUT),\n","after":"    require(isinstance(RECOVERY_PROVIDER, dict)\n            and set(RECOVERY_PROVIDER) == {\"program\", \"input\", \"driver\"},\n            \"actual explicit archive recovery authority roles\")\n    for role, pin in (\n            (\"recovery-provider\", RECOVERY_PROVIDER[\"program\"]),\n            (\"recovery-provider-input\", RECOVERY_PROVIDER[\"input\"]),\n            (\"recovery-driver\", RECOVERY_PROVIDER[\"driver\"]),\n            (\"materializer\", MATERIALIZER), (\"materializer-input\", MATERIALIZER_INPUT),\n"},{"before":"    batch, batch_binding, MI = binding[3], binding[4], binding[6]\n","after":"    batch, batch_binding, MI = binding[3], binding[4], binding[6]\n    require(P.same(M.RECOVERY_PROVIDER, RECOVERY_PROVIDER)\n            and P.same(MI[\"recovery_provider\"], RECOVERY_PROVIDER)\n            and P.same(P.input[\"program\"], RECOVERY_PROVIDER[\"program\"])\n            and P.same(P.input[\"driver\"], RECOVERY_PROVIDER[\"driver\"])\n            and P._custody is custody\n            and Path(P.original_utility.__file__).resolve(strict=True)\n                == repository / UTILITY[\"path\"],\n            \"the actual old15 P slot is the explicitly bound archive facade\")\n    provider_input_raw = custody.read(\n        repository / RECOVERY_PROVIDER[\"input\"][\"path\"],\n        RECOVERY_PROVIDER[\"input\"], 4 << 20)\n    require(P.same(P.decode(provider_input_raw), P.input),\n            \"whole fresh provider input equals the exact materializer binding\")\n"},{"before":"                 \"final_source_ready\": FINAL_SOURCE_READY}\n","after":"                 \"final_source_ready\": FINAL_SOURCE_READY,\n                 \"archive_recovery_provider\": RECOVERY_PROVIDER[\"program\"],\n                 \"archive_recovery_provider_input\": RECOVERY_PROVIDER[\"input\"],\n                 \"archive_recovery_driver\": RECOVERY_PROVIDER[\"driver\"]}\n"},{"before":"    retained = [interpreter, \"-I\", \"-S\", \"-B\",\n                str(repository / PI[\"fixed\"][\"recovery_driver\"][\"path\"]),\n                \"--repository\", str(repository), \"--input\", str(repository / RI[\"path\"]),\n                \"--input-sha256\", RI[\"sha256\"], \"--retained-root\", str(retained_root),\n                \"--scope\", str(output / \"recovery\")]\n","after":"    retained = [interpreter, \"-I\", \"-S\", \"-B\",\n                str(repository / RECOVERY_PROVIDER[\"driver\"][\"path\"]),\n                \"--repository\", str(repository),\n                \"--input\", str(repository / RECOVERY_PROVIDER[\"input\"][\"path\"]),\n                \"--input-sha256\", RECOVERY_PROVIDER[\"input\"][\"sha256\"],\n                \"--retained-root\", str(retained_root),\n                \"--scope\", str(output / \"recovery\")]\n"}]


def restore_archive_parent(raw):
    expected = {key: Q_LOCAL_BINDING_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete archive candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(ARCHIVE_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique complete archive after fragment")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_ARCHIVE_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete 57467-byte diagnostic parent identity")
    rebuilt = text
    for edit in ARCHIVE_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique complete archive before fragment")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete archive forward inverse")
    return parent


# Restore the complete, independently pinned stdout-adapter parent before
# applying its unchanged eleven-method contract to diagnostic additions.
Q_DIAGNOSTIC_PARENT = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"82013622f792e8f83664830004a2ffd4572cf03b","bytes":52176,"sha256":"a5fdaa1bc6ed483fe3d4fd79047906f2ba2253b7ae14adf4e49f481b18ae9da5"}
DIAGNOSTIC_EXACT_EDITS = [{"before":"def output_tree(P, custody, output):\n    names = [name for name in P.inventory(output) if name not in (\"REPORT.json\", \"FAILURE.json\")]\n    rows, total = {}, 0\n    for name in names:\n        path = P.relative(output, name)\n        raw = custody.read(path, limit=64 << 20)\n        rows[name] = dict(path=str(path), **P.identity(raw))\n        total += len(raw)\n        require(total <= 1 << 30, \"original whole output tree1GiB limit\")\n    require(names == [name for name in P.inventory(output)\n                     if name not in (\"REPORT.json\", \"FAILURE.json\")],\n            \"complete stable output membership\")\n    return dict(files=rows, count=len(rows), bytes=total,\n                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)\n","after":"def output_tree(P, custody, output):\n    names = [name for name in P.inventory(output) if name not in (\"REPORT.json\", \"FAILURE.json\")]\n    rows, total, first_exceeded = {}, 0, None\n    all_initial_files_read = membership_stable = stable_reread = False\n    secondary = secondary_exception = None\n    phase, current_name = \"whole-file-read\", None\n    try:\n        for name in names:\n            current_name = name\n            path = P.relative(output, name)\n            raw = custody.read(path, limit=64 << 20)\n            rows[name] = dict(path=str(path), **P.identity(raw))\n            total += len(raw)\n            if total > 1 << 30 and first_exceeded is None:\n                prefix = dict(files=dict(rows), physical_custody={\n                    key: custody.files[str(P.relative(output, key))] for key in rows})\n                first_exceeded = dict(\n                    path=str(path), relative_path=name,\n                    prefix_count=len(rows), prefix_bytes=total,\n                    prefix_names=list(rows), prefix_identity=P.identity(P.encode(prefix)))\n        all_initial_files_read = True\n        phase, current_name = \"membership-recheck\", None\n        require(names == [name for name in P.inventory(output)\n                          if name not in (\"REPORT.json\", \"FAILURE.json\")],\n                \"complete stable output membership\")\n        membership_stable = True\n        if first_exceeded is not None:\n            phase = \"whole-custody-reread\"\n            custody.stable()\n            stable_reread = True\n    except (OSError, ValueError) as error:\n        if first_exceeded is None:\n            raise\n        secondary_exception = error\n        secondary = dict(phase=phase, relative_path=current_name,\n                         type_module=type(error).__module__,\n                         type=type(error).__name__, message=str(error),\n                         traceback=traceback.format_exc())\n    if first_exceeded is not None:\n        complete = all_initial_files_read and membership_stable and stable_reread and secondary is None\n        groups, identities = {}, {}\n        for name, row in rows.items():\n            group = name.split(\"/\", 1)[0]\n            summary = groups.setdefault(group, dict(count=0, bytes=0))\n            summary[\"count\"] += 1\n            summary[\"bytes\"] += row[\"bytes\"]\n            key = (row[\"bytes\"], row[\"sha256\"], row[\"blob_sha\"])\n            identities.setdefault(key, []).append(name)\n        same_identity = [\n            dict(bytes=key[0], sha256=key[1], blob_sha=key[2], paths=paths)\n            for key, paths in sorted(identities.items()) if len(paths) > 1]\n        audit = dict(\n            schema=\"heptatorch.output-tree-budget-failure.v2\",\n            root=str(output), files=rows, count=len(rows), bytes=total,\n            file_limit_bytes=64 << 20, total_limit_bytes=1 << 30,\n            observed_excess_bytes=total - (1 << 30),\n            total_root_bytes=total if complete else None,\n            first_exceeded=first_exceeded,\n            initial_inventory_count=len(names),\n            initial_unread_names=[name for name in names if name not in rows],\n            observed_top_level_groups=groups,\n            same_observed_whole_file_identity_groups=same_identity,\n            observed_physical_custody={\n                name: custody.files[str(P.relative(output, name))] for name in rows},\n            first_prefix_records_reconstruct_from_prefix_names=True,\n            excluded_top_level=[\"REPORT.json\", \"FAILURE.json\"],\n            ledger_complete=complete,\n            completeness=\"complete\" if complete else \"partial_after_first_overflow\",\n            complete_initial_inventory_read=all_initial_files_read,\n            complete_original_root_read=all_initial_files_read and membership_stable,\n            complete_original_root_membership_stable=membership_stable,\n            every_original_file_stable_reread=stable_reread,\n            secondary_error=secondary,\n            no_evidence_removed_or_reclassified=True,\n            deduplication_performed=False, compression_performed=False,\n            qualification_transferred=False)\n        error = ValueError(\"original whole output tree1GiB limit\")\n        error.complete_output_tree_audit = audit\n        if secondary_exception is not None:\n            raise error from secondary_exception\n        raise error\n    return dict(files=rows, count=len(rows), bytes=total,\n                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)\n"},{"before":"                       linked_HIA_image_executed=False)\n        try:\n            P.put_report(output / \"FAILURE.json\", failure)\n","after":"                       linked_HIA_image_executed=False)\n        if type(error) is ValueError and hasattr(error, \"complete_output_tree_audit\"):\n            audit = error.complete_output_tree_audit\n            failure[\"complete_output_tree_budget_audit\"] = audit\n            failure[\"output_tree_budget_audit_preservation\"] = dict(\n                full_audit_in_this_record=True, ledger_complete=audit[\"ledger_complete\"],\n                original_report_limit_bytes=64 << 20)\n            full_failure_raw = P.encode(failure)\n            if len(full_failure_raw) > 64 << 20:\n                del failure[\"complete_output_tree_budget_audit\"]\n                first = audit[\"first_exceeded\"]\n                failure[\"output_tree_budget_audit_preservation\"] = dict(\n                    full_audit_in_this_record=False, complete_ledger_saved=False,\n                    ledger_computation_complete=audit[\"ledger_complete\"],\n                    original_report_limit_bytes=64 << 20,\n                    full_failure_encoded_bytes=len(full_failure_raw),\n                    unsaved_complete_audit_identity=P.identity(P.encode(audit)),\n                    first_exceeded_summary={key: first.get(key) for key in (\n                        \"path\", \"relative_path\", \"prefix_count\", \"prefix_bytes\", \"prefix_identity\")},\n                    secondary_audit_storage_issue=dict(\n                        phase=\"before_original_put_report\",\n                        reason=\"whole failure record with audit exceeds original 64 MiB report bound\"),\n                    audit_saved_path=None, truncated_audit_claimed_complete=False)\n        try:\n            P.put_report(output / \"FAILURE.json\", failure)\n"}]

def restore_diagnostic_parent(raw):
    expected = {key: Q_ARCHIVE_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(raw) != expected:
        raise AssertionError("complete diagnostic candidate identity")
    text = raw.decode("utf-8")
    for edit in reversed(DIAGNOSTIC_EXACT_EDITS):
        if text.count(edit["after"]) != 1:
            raise AssertionError("unique complete diagnostic after fragment")
        text = text.replace(edit["after"], edit["before"], 1)
    parent = text.encode("utf-8")
    expected = {key: Q_DIAGNOSTIC_PARENT[key] for key in ("blob_sha", "bytes", "sha256")}
    if identity(parent) != expected:
        raise AssertionError("complete 52176-byte stdout-adapter parent identity")
    rebuilt = text
    for edit in DIAGNOSTIC_EXACT_EDITS:
        if rebuilt.count(edit["before"]) != 1:
            raise AssertionError("unique complete diagnostic before fragment")
        rebuilt = rebuilt.replace(edit["before"], edit["after"], 1)
    if rebuilt.encode("utf-8") != raw:
        raise AssertionError("complete diagnostic forward inverse")
    return parent


class AdapterContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pinned(ADAPTER)
        cls.adapter = types.ModuleType("adapter_under_finite_test")
        cls.adapter.__file__ = str(REPOSITORY / ADAPTER["path"])
        exec(compile(cls.raw, cls.adapter.__file__, "exec",
                     dont_inherit=True, optimize=0), cls.adapter.__dict__)

    def test_summary_preserves_every_other_value_without_mutation(self):
        fact = {"path": "/test-only/REPORT.json", "bytes": 123,
                "sha256": "test-only", "physical": {"mtime_ns": (1 << 63) + 7}}
        value = {"test-only-full-report": ["kept-in-original-result"]}
        extension = {"unknown-future-field": [1, 2]}
        result = {"status": TEST_STATUS, "report": {"fact": fact, "value": value},
                  "profile": "test-only", "extension": extension}
        summary = self.adapter.success_summary(result, TEST_STATUS)
        self.assertIsNot(summary, result)
        self.assertEqual(set(summary), set(result))
        self.assertIs(summary["report"], fact)
        self.assertIs(result["report"]["value"], value)
        self.assertEqual(set(result["report"]), {"fact", "value"})
        for key in result.keys() - {"report"}:
            self.assertIs(summary[key], result[key])

    def test_summary_rejects_non_success_and_non_exact_shape(self):
        valid = {"status": TEST_STATUS, "report": {"fact": {}, "value": {}}}
        bad = [
            {"status": "TEST_FAILURE", "report": {"fact": {}, "value": {}}},
            {"status": TEST_STATUS},
            {"status": TEST_STATUS, "report": {"fact": {}}},
            {"status": TEST_STATUS, "report": {"fact": {}, "value": {}, "extra": 1}},
            {"status": TEST_STATUS, "report": {"fact": [], "value": {}}},
            {"status": TEST_STATUS, "report": {"fact": {}, "value": []}},
            [valid],
        ]
        for result in bad:
            with self.subTest(result=result):
                with self.assertRaises(ValueError):
                    self.adapter.success_summary(result, TEST_STATUS)

    def test_every_original_bind_and_action_argument_order(self):
        for spec in self.adapter.SPECS:
            for mode in ("run", "read"):
                with self.subTest(role=spec["role"], mode=mode):
                    with tempfile.TemporaryDirectory(prefix="stdout-adapter-unit-") as temp:
                        root = Path(temp)
                        previous = {}
                        for name in spec["previous"]:
                            path = root / name
                            path.mkdir()
                            previous[name] = str(path)
                        args = types.SimpleNamespace(
                            repository="original-repository-argument",
                            input="original-input-argument",
                            input_sha256="original-sha-argument",
                            mode=mode, output=str(root / "output"), **previous)
                        calls = []
                        encoder = object()
                        slots = [object() for _ in range(spec["binding_slots"])]
                        slots[spec["encoder_index"]] = encoder
                        bound = tuple(slots)
                        sentinel = object()

                        def bind(*values):
                            calls.append(("bind", values))
                            return bound

                        def action(*values):
                            calls.append((mode, values))
                            return sentinel

                        def wrong_action(*values):
                            raise AssertionError("opposite mode was invoked")

                        original = types.SimpleNamespace(bind=bind)
                        setattr(original, spec[mode + "_function"], action)
                        other = "read" if mode == "run" else "run"
                        setattr(original, spec[other + "_function"], wrong_action)
                        got_encoder, got_result = self.adapter.invoke_original(original, spec, args)
                        self.assertIs(got_encoder, encoder)
                        self.assertIs(got_result, sentinel)
                        self.assertEqual(calls[0], ("bind", (
                            args.repository, args.input, args.input_sha256)))
                        expected = (*bound, *(Path(previous[n]).resolve(strict=True)
                                               for n in spec["previous"]),
                                    Path(args.output).resolve())
                        self.assertEqual(calls[1], (mode, expected))
                        self.assertEqual(len(calls), 2)
                        self.assertFalse(Path(args.output).exists())

    def test_original_failure_is_not_converted(self):
        class TestFailure(BaseException):
            pass
        marker = TestFailure("TEST_ONLY_ORIGINAL_FAILURE")
        spec = {"binding_slots": 1, "encoder_index": 0, "previous": [],
                "run_function": "run", "read_function": "read"}
        args = types.SimpleNamespace(repository="test-only", input="test-only",
                                     input_sha256="test-only", mode="run", output=".")

        def fail(*values):
            raise marker

        original = types.SimpleNamespace(bind=lambda *values: (object(),), run=fail)
        with self.assertRaises(TestFailure) as observed:
            self.adapter.invoke_original(original, spec, args)
        self.assertIs(observed.exception, marker)

    def test_complete_program_identity_regular_file_and_hardlink_gate(self):
        with tempfile.TemporaryDirectory(prefix="stdout-adapter-file-") as temp:
            path = Path(temp) / "test-only-source.py"
            raw = b"# test-only bytes; not an original SOURCE program\n"
            path.write_bytes(raw)
            pin = {"path": "test-only-source.py", **identity(raw)}
            self.assertEqual(self.adapter.read_original(path, pin), raw)
            wrong = dict(pin, bytes=pin["bytes"] + 1)
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, wrong)
            path.write_bytes(raw + b"x")
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, pin)
            path.write_bytes(raw)
            link = Path(temp) / "test-only-link.py"
            os.link(path, link)
            with self.assertRaises(ValueError):
                self.adapter.read_original(path, pin)

    def test_parser_keeps_all_original_flags_and_rejects_new_mode(self):
        for spec in self.adapter.SPECS:
            argv = ["/test-only/" + spec["program"]["path"], "--repository", "/test-only",
                    "--input", "/test-only/" + spec["input"]["path"],
                    "--input-sha256", spec["input"]["sha256"], "--output", "/test-only/output",
                    "--mode", "read"]
            for name in spec["previous"]:
                argv.extend(["--" + name.replace("_", "-"), "/test-only/" + name])
            args = self.adapter.parse_args(argv)
            self.assertEqual(args.mode, "read")
            for name in spec["previous"]:
                self.assertEqual(getattr(args, name), "/test-only/" + name)
        # This argument parser admits only the two existing modes.
        mode_action = next(action for action in ast.walk(ast.parse(self.raw))
                           if isinstance(action, ast.Call)
                           and isinstance(action.func, ast.Attribute)
                           and action.func.attr == "add_argument"
                           and action.args
                           and isinstance(action.args[0], ast.Constant)
                           and action.args[0].value == "--mode")
        choices = next(k.value for k in mode_action.keywords if k.arg == "choices")
        self.assertEqual(ast.literal_eval(choices), ("run", "read"))

    def test_original_sources_are_complete_and_keep_report_readback(self):
        for spec in self.adapter.SPECS:
            raw = pinned(spec["program"])
            fs = functions(raw)
            read = fs[spec["read_function"]]
            run = fs[spec["run_function"]]
            main = fs["main"]
            with self.subTest(role=spec["role"]):
                self.assertIn('raw == R.encode(value)', read)
                self.assertIn('R.same(R.decode(raw), value)', read)
                self.assertIn('"report": {"fact": fact, "value": value}', read)
                self.assertIn(spec["status"], read)
                self.assertIn(spec["read_function"] + "(", run)
                self.assertIn('bind(', main)
                self.assertIn('sys.stdout.buffer.write(', main)
                self.assertIn('.encode(result)', main)
                self.assertEqual(len([n for n in ast.walk(ast.parse(main))
                                      if isinstance(n, ast.Call)
                                      and isinstance(n.func, ast.Name)
                                      and n.func.id == "bind"]), 1)
                for name in spec["previous"]:
                    self.assertIn(name.replace("_", "-"), main)

    def test_q_exact_inverse_and_all_untouched_functions(self):
        before, after = pinned(Q_BEFORE), pinned(Q_CANDIDATE)
        after = restore_local_binding(after)
        after = restore_archive_parent(after)
        after = restore_diagnostic_parent(after)
        before_functions, after_functions = functions(before), functions(after)
        self.assertEqual(set(before_functions), set(after_functions))
        changed = {name for name in before_functions
                   if before_functions[name] != after_functions[name]}
        self.assertEqual(changed, {"bootstrap", "commands", "run"})
        self.assertEqual(before_functions["output_tree"], after_functions["output_tree"])
        before_constants, after_constants = simple_constants(before), simple_constants(after)
        for name in ("PROFILE", "SCHEMA", "STATUS", "READ_STATUS", "STAGES",
                     "RUN_PHASE_SECONDS", "PHASE_COUNT", "RUN_SECONDS",
                     "READ_SECONDS", "CONTROLLER_SECONDS"):
            self.assertEqual(before_constants[name], after_constants[name])
        self.assertEqual(after_constants["SOURCE_STDOUT_ADAPTER"], ADAPTER)
        self.assertEqual(before_functions["run"].replace(
            "        value = calculate(bound, output)\n",
            '        phase = "complete-result-validation"\n        value = calculate(bound, output)\n'),
            after_functions["run"])

    def test_q_argv_only_wraps_ten_original_phase_commands(self):
        before, local_raw = pinned(Q_BEFORE), pinned(Q_CANDIDATE)
        archive_raw = restore_local_binding(local_raw)
        after = restore_archive_parent(archive_raw)

        class FakeCustody:
            def read(self, *args):
                return b"TEST_ONLY_RECOVERY_METADATA"

        class TestP:
            Custody = FakeCustody

            @staticmethod
            def decode(raw):
                return {"toolchain_output_directory": "toolchain",
                        "toolchain": {"compiler": {"file": "compiler"},
                                      "linker": {"file": "linker"}}}

            @staticmethod
            def builder_argv(*args):
                return ["TEST_ONLY_BUILDER", *(str(value) for value in args)]

        def command_function(raw):
            namespace = simple_constants(raw)
            namespace["require_bound"] = lambda: None

            def require(ok, message):
                if not ok:
                    raise AssertionError(message)

            namespace["require"] = require
            tree = ast.parse(raw)
            fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                      and n.name == "commands")
            unit = ast.Module(body=[fn], type_ignores=[])
            exec(compile(unit, "<only-test-Q-commands>", "exec"), namespace)
            return namespace["commands"]

        args = (Path("/test-only/repository"), Path("/test-only/retained"), TestP,
                {"main_recovery_input": {"path": "main-input.json", "sha256": "test"},
                 "main_recovery_program": {"path": "main.py"}},
                {"fixed": {"recovery_input": {"path": "recovery-input.json", "sha256": "TEST_ONLY_RECOVERY_INPUT"},
                           "recovery_driver": {"path": "recovery.py"}}},
                Path("/test-only/output"), "/test-only/python3.12")
        old, new = command_function(before)(*args), command_function(after)(*args)
        self.assertEqual(len(old), 16)
        self.assertEqual(len(new), 16)
        self.assertEqual(sum(row[2] for row in new), 10500)
        wrapped = {name + suffix for name in ("source", "client", "adamw", "fourteen", "conv")
                   for suffix in ("", "-read")}
        count = 0
        for (old_label, old_argv, old_seconds), (new_label, new_argv, new_seconds) in zip(old, new):
            self.assertEqual((new_label, new_seconds), (old_label, old_seconds))
            if old_label in wrapped:
                count += 1
                self.assertEqual(new_argv[:4], old_argv[:4])
                self.assertEqual(new_argv[4], str(args[0] / ADAPTER["path"]))
                self.assertEqual(new_argv[5:], old_argv[4:])
                parsed = self.adapter.parse_args(new_argv[5:])
                self.assertEqual(parsed.mode, "read" if old_label.endswith("-read") else "run")
            else:
                self.assertEqual(new_argv, old_argv)
        self.assertEqual(count, 10)

        # Only the archive retained command changes beyond the restored parent.
        # Compare the actual final function separately; it is not treated as
        # equal to the old physical-5771 recovery driver.
        archive = command_function(archive_raw)(*args)
        provider = simple_constants(archive_raw)["RECOVERY_PROVIDER"]
        self.assertEqual(set(provider), {"program", "input", "driver"})
        self.assertEqual(len(archive), len(new))
        self.assertEqual(sum(row[2] for row in archive), 10500)
        retained_count = 0
        for (old_label, old_argv, old_seconds), (label, argv, seconds) in zip(new, archive):
            self.assertEqual((label, seconds), (old_label, old_seconds))
            if label == "retained":
                retained_count += 1
                self.assertEqual(seconds, 2040)
                self.assertEqual(argv, [
                    args[6], "-I", "-S", "-B",
                    str(args[0] / provider["driver"]["path"]),
                    "--repository", str(args[0]),
                    "--input", str(args[0] / provider["input"]["path"]),
                    "--input-sha256", provider["input"]["sha256"],
                    "--retained-root", str(args[1]),
                    "--scope", str(args[5] / "recovery")])
            else:
                self.assertEqual(argv, old_argv)
        self.assertEqual(retained_count, 1)
        # Separately verify the actual current command rows. Only the two
        # Batch argv authorities change; all original phase labels, budgets,
        # archive recovery argv and ten stdout adapter argv remain exact.
        header_raw = restore_main_thread_parent(local_raw)
        current = command_function(header_raw)(*args)
        current_constants = simple_constants(header_raw)
        self.assertEqual(current_constants["SOURCE_BATCH"], LOCAL_BATCH["program"])
        self.assertEqual(current_constants["SOURCE_BATCH_INPUT"], LOCAL_BATCH["input"])
        self.assertEqual(len(current), 16)
        self.assertEqual(sum(row[2] for row in current), 10500)
        rebound = []
        for (old_label, old_argv, old_seconds), (label, argv, seconds) in zip(archive, current):
            self.assertEqual((label, seconds), (old_label, old_seconds))
            if label in ("source-batch", "source-batch-read"):
                rebound.append(label)
                self.assertEqual(seconds, 600)
                self.assertEqual(argv, [
                    args[6], "-I", "-S", "-B",
                    str(args[0] / LOCAL_BATCH["program"]["path"]),
                    "--repository", str(args[0]),
                    "--input", str(args[0] / LOCAL_BATCH["input"]["path"]),
                    "--input-sha256", LOCAL_BATCH["input"]["sha256"],
                    "--scope", str(args[5]),
                    "--output", str(args[5] / "source-cascade"),
                    "--mode", "read" if label.endswith("-read") else "run"])
                self.assertNotEqual(argv, old_argv)
            else:
                self.assertEqual(argv, old_argv)
        self.assertEqual(rebound, ["source-batch", "source-batch-read"])

        # The new candidate must preserve all ten stdout-adapted commands
        # byte-for-byte.  Only the two 600-second Batch rows gain the separate
        # diagnostic wrapper; their complete original thirteen-word argv is
        # still passed after "--", without reordering or translating flags.
        diagnostic = command_function(local_raw)(*args)
        diagnostic_constants = simple_constants(local_raw)
        dp = diagnostic_constants["SOURCE_BATCH_DIAGNOSTIC_PROGRAM"]
        di = diagnostic_constants["SOURCE_BATCH_DIAGNOSTIC_INPUT"]
        pinned(dp)
        pinned(di)
        self.assertEqual(diagnostic_constants["SOURCE_BATCH"], CURRENT_BATCH["program"])
        self.assertEqual(diagnostic_constants["SOURCE_BATCH_INPUT"], CURRENT_BATCH["input"])
        self.assertEqual(len(diagnostic), 16)
        self.assertEqual(sum(row[2] for row in diagnostic), 10500)
        diagnostic_rows = []
        unchanged_stdout_rows = []
        for (old_label, old_argv, old_seconds), (label, argv, seconds) in zip(current, diagnostic):
            self.assertEqual((label, seconds), (old_label, old_seconds))
            if label in ("source-batch", "source-batch-read"):
                diagnostic_rows.append(label)
                self.assertEqual(seconds, 600)
                rebound_argv = list(old_argv)
                rebound_argv[4] = str(args[0] / CURRENT_BATCH["program"]["path"])
                rebound_argv[8] = str(args[0] / CURRENT_BATCH["input"]["path"])
                rebound_argv[10] = CURRENT_BATCH["input"]["sha256"]
                self.assertEqual(argv, rebound_argv[:4] + [
                    str(args[0] / dp["path"]),
                    "--diagnostic-input", str(args[0] / di["path"]),
                    "--diagnostic-input-sha256", di["sha256"], "--"
                ] + rebound_argv[4:])
                self.assertEqual(argv[10:], rebound_argv[4:])
                self.assertEqual(len(argv[10:]), 13)
                self.assertEqual(argv[:4] + argv[10:], rebound_argv)
            else:
                self.assertEqual(argv, old_argv)
                if label in wrapped:
                    unchanged_stdout_rows.append(label)
                    self.assertEqual(argv[4], str(args[0] / ADAPTER["path"]))
        self.assertEqual(diagnostic_rows, ["source-batch", "source-batch-read"])
        self.assertEqual(set(unchanged_stdout_rows), wrapped)
        self.assertEqual(len(unchanged_stdout_rows), 10)
        old_functions, new_functions = functions(header_raw), functions(restore_compact_report_parent(local_raw))
        self.assertEqual(set(old_functions), set(new_functions))
        self.assertEqual({name for name in old_functions
                          if old_functions[name] != new_functions[name]},
                         {"require_bound", "bootstrap", "commands"})
        for name in ("run", "read_complete", "calculate", "output_tree",
                     "source_state", "verify_cold", "compare_builds"):
            self.assertEqual(new_functions[name], old_functions[name])


    def test_subprocess_noise_failure_and_encoder_errors_are_visible(self):
        script = r"""
import json
from pathlib import Path
import sys
import types
a = types.ModuleType("adapter_subprocess_test")
a.__file__ = sys.argv[1]
exec(compile(Path(a.__file__).read_bytes(), a.__file__, "exec"), a.__dict__)
mode = sys.argv[2]
class Encoder:
    def encode(self, value):
        if mode == "encode-error":
            raise RuntimeError("TEST_ENCODER_FAILURE")
        return (json.dumps(value, sort_keys=True) + "\n").encode()
def bind(*args):
    return (Encoder(),)
def run(*args):
    sys.stdout.buffer.write(b"TEST_NOISE_STDOUT\n")
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(b"TEST_NOISE_STDERR\n")
    sys.stderr.buffer.flush()
    if mode == "api-error":
        raise RuntimeError("TEST_API_FAILURE")
    report = {"fact": {"bytes": 7, "extra": [1]}, "value": {"full": "TEST_ONLY"}}
    if mode == "shape-error":
        report["unexpected"] = 1
    return {"status": "TEST_ADAPTER_ONLY", "report": report, "other": 123}
spec = {"binding_slots": 1, "encoder_index": 0, "previous": [],
        "run_function": "run", "read_function": "read"}
args = types.SimpleNamespace(repository="TEST_ONLY", input="TEST_ONLY",
    input_sha256="TEST_ONLY", mode="run", output=".")
encoder, result = a.invoke_original(types.SimpleNamespace(bind=bind, run=run), spec, args)
a.write_success(encoder, result, "TEST_ADAPTER_ONLY")
"""
        for mode in ("success", "api-error", "shape-error", "encode-error"):
            with self.subTest(mode=mode):
                completed = subprocess.run(
                    [sys.executable, "-I", "-S", "-B", "-c", script,
                     str(REPOSITORY / ADAPTER["path"]), mode],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
                self.assertTrue(completed.stdout.startswith(b"TEST_NOISE_STDOUT\n"))
                self.assertTrue(completed.stderr.startswith(b"TEST_NOISE_STDERR\n"))
                suffix = completed.stdout[len(b"TEST_NOISE_STDOUT\n"):]
                if mode == "success":
                    self.assertEqual(completed.returncode, 0)
                    self.assertEqual(json.loads(suffix),
                        {"status": TEST_STATUS, "report": {"bytes": 7, "extra": [1]}, "other": 123})
                else:
                    self.assertNotEqual(completed.returncode, 0)
                    self.assertEqual(suffix, b"")
                    self.assertIn(b"Traceback", completed.stderr)

    def test_adapter_has_no_output_interception_or_failure_translation(self):
        tree = ast.parse(self.raw)
        self.assertFalse(any(isinstance(n, (ast.Try, ast.TryStar)) for n in ast.walk(tree)))
        forbidden = {"runpy", "redirect_stdout", "redirect_stderr"}
        imports = {n.name.split(".")[0] for node in ast.walk(tree)
                   if isinstance(node, ast.Import) for n in node.names}
        self.assertFalse(imports & forbidden)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(node.func.attr, {"truncate", "unlink", "remove", "rename", "replace"})


def main():
    global REPOSITORY
    if sys.version_info[:2] != (3, 12):
        raise SystemExit("These finite tests require CPython 3.12; no SOURCE run is authorized.")
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", required=True)
    args, rest = parser.parse_known_args()
    REPOSITORY = Path(args.repository).resolve(strict=True)
    unittest.main(argv=[sys.argv[0], *rest], verbosity=2)


if __name__ == "__main__":
    main()
