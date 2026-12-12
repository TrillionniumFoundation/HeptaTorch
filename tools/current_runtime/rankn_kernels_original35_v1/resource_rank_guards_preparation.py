#!/usr/bin/env python3
"""Bind the additive R4 source/domain proof without replacing old predicates."""
import hashlib
import json
from pathlib import Path
import types

HELPER = "2ce5f5c2b0deaabcf5a7ce9992367fd83f7e212248ac0c6137f8db0522e481e7"
CONTROLS = "37474e62f0843368ac3b0ad73ffa53757d69545355545bc77d765f1ed1abb4b5"
RELATIVE = "tools/current_runtime/rankn_kernels_original35_v1/resource_rank_guards.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


def adapter_edits(helper):
    initializer = "        self.saved_get = saved_get_module.SavedGetProof(self, current_admission)\n"
    added_initializer = (initializer +
        "        rank_guard_path = self.repo / '" + RELATIVE + "'\n" +
        "        self.bind(rank_guard_path, '" + HELPER + "')\n" +
        "        self.rank_guard_module = self.plain(rank_guard_path, 'original_resource_rank_public_Hold_domain')\n" +
        "        self.rank_guards = self.rank_guard_module.RankGuardProof(self, current_admission)\n")
    owner = "        self.plain(root / 'case_transport.py', 'case_transport')\n"
    added_owner = ("        if group in ('r4', 'backward'):\n"
        "            self.derive(root / 'case_transport.py', 'case_transport', (\n"
        "                ('observe original raw domain after unchanged snapshot predicates',\n"
        "                 " + repr(helper.MARK_ANCHOR) + ",\n"
        "                 " + repr(helper.MARK_ADDITION) + ", 1),), ('Case',),\n"
        "                dict(resource7_rank_domain=self.rank_guards.observe))\n"
        "        else:\n"
        "            self.plain(root / 'case_transport.py', 'case_transport')\n")
    original_obligation = '        if name == "binary_saved_get":\n'
    added_obligation = ("        if name in ('public_node', 'scalar_peek_public', 'so_audit_records'):\n"
        "            self.obligations.append(self.rank_guards.obligation(parsed,name,old_pin))\n"
        "            return\n" + original_obligation)
    finish = "            original_saved_get_source_and_domain=self.saved_get.finish(),\n"
    return [
        ("bind complete original rank/public/Hold source relationship", initializer, added_initializer),
        ("append independent raw domain observation after unchanged original Case validator", owner, added_owner),
        ("three additional obligations require their own complete function inverse and original domain", original_obligation, added_obligation),
        ("retain actual rank/public/Hold proof separately from all old resource equations", finish,
         finish + "            original_rank_public_hold_source_and_domain=self.rank_guards.finish(),\n"),
        ("replace obsolete no-source-projection literal with exact full route proof and no-compiled-projection admission",
         "                    and route['historical_body_substituted_for_actual_body'] is False,\n",
         "                    and self.rank_guards.verify_current_route(route,parsed) is True,\n"),
    ]


def prepare(candidate_repo, old_candidate, candidate, output, inputs, actual, canonical):
    helper_path = candidate_repo / RELATIVE
    helper_raw = inputs.bind(helper_path, HELPER)
    helper = load(helper_path,helper_raw,"resource_original_rank_guard_proof")
    controls_path = candidate_repo / "tests/rankn_kernels_original35/check_rank_guards.py"
    controls = load(controls_path, inputs.bind(controls_path,CONTROLS),"resource_original_rank_guard_controls")
    fixture = {name:inputs.bind(old_candidate/helper.R4/name) for name in (
        "case_transport.py", "owner_view05.py", "owner_state.py", "source-obligations.json",
        "test_wrapped_scalar_resources.py")}
    relation, scope, negative = controls.evaluate(helper,actual,canonical,fixture)
    if len(negative) != 8 or not all(row["status"] == "REJECTED" for row in negative):
        raise ValueError("all eight actual-source negative controls must reject")
    report = dict(status="PASS_RANK_PUBLIC_HOLD_SOURCE_ONLY",source_relation=relation,
        original_fixture=scope,negative_controls=negative,native_executed=False,Torch_executed=False,
        original_resource_qualification_granted=False,actual_physical_domain_required_during_original_cases=True)
    report_raw = (json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    proof_path = output/"rankn-resource-rank-public-hold-source.json"
    with proof_path.open("xb") as stream:
        stream.write(report_raw)
    inputs.bind(proof_path,sha(report_raw))
    destination = candidate/RELATIVE
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(helper_raw)
    return {RELATIVE:HELPER}, adapter_edits(helper), report
