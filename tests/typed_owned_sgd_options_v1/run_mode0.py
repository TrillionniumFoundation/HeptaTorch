#!/usr/bin/env python3
"""Run all 280 successful frozen options trajectories through atomic mode zero.

The complete original 320-case reader and numerical/state/Owner predicates are
retained by a checked source inverse. The 40 trajectories containing caught
Torch exceptions are identified explicitly and remain covered by run.py mode 1.
"""
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE / "run.py"
PARENT_SHA = "e71f22e1ea01d8885565dd9942c1d563956d4513365fee1b3bc333d6bad9882b"
EDITS = [
    ("\"\"\"Compare frozen actual options320 against one named native owned-SGD runtime.\"\"\"",
     "\"\"\"Compare every complete successful original options trajectory in atomic mode zero.\"\"\""),
    ("    class Case(Parent):\n        def bind_round(self,index):",
     "    class Case(Parent):\n        def command(self):\n            return (72,self.optimizer,0,0,0,0,0,0)\n        def bind_round(self,index):"),
    ("            expected,=[s for s in self.reference[\"steps\"] if s[\"label\"]==label]\n",
     "            expected,=[s for s in self.reference[\"steps\"] if s[\"label\"]==label]\n            need(expected[\"status\"]==\"succeeded\" and expected[\"error\"] is None,\n                \"atomic success gate selects only whole observed no-exception trajectories\")\n"),
    ("            self.call([self.command(),self.bad()],label+\"-caught-then-protocol-error\",error=7)\n",
     "            self.call([self.command(),self.bad()],label+\"-atomic-then-protocol-error\",error=7)\n"),
    ("            want=expected_wire(self.sample,expected)\n            need(result[\"value\"]==want[\"value\"] and words(result[\"payload\"])==want[\"words\"],\n                (\"exact observed exception stage/location/coefficient\",self.sample[\"id\"],label,\n                 words(result[\"payload\"]),want))\n            outcome=client.decode_response(0,result);error=None\n",
     "            need(result[\"opcode\"]==72 and result[\"value\"]==1 and result[\"payload\"]==b\"\",\n                (\"exact atomic step acknowledgement\",self.sample[\"id\"],label,result))\n            outcome=client.StepOutcome(True,0,0,0,0,0);error=None\n"),
    ("PASS_NATIVE_AND_ACTUAL_TYPED_SGD_OPTIONS_CASE",
     "PASS_NATIVE_AND_ACTUAL_TYPED_SGD_OPTIONS_MODE0_CASE"),
    ("heptatorch.typed-owned-sgd-options.native.v1",
     "heptatorch.typed-owned-sgd-options.native-mode0.v1"),
    ("        mode1_caught_exception_comparison=True,mode0_exception_side_effect_equivalence_claimed=False)\n",
     "        mode1_caught_exception_comparison=False,mode0_exception_side_effect_equivalence_claimed=False,\n        native_step_mode=0,complete_successful_population280=False,mode0_derivation=MODE0_DERIVATION)\n"),
    ("        sources=[HERE/name for name in (\"cases.py\",\"reference.py\",\"run.py\")]\n",
     "        sources=[HERE/name for name in (\"cases.py\",\"reference.py\",\"run.py\",\"run_mode0.py\")]\n"),
    ("        selected=list(range(len(samples)))\n        if args.case:\n            need(set(args.case)<={s[\"id\"] for s in samples},\"all requested frozen cases exist\")\n            selected=[i for i in selected if samples[i][\"id\"] in args.case]\n",
     "        successful=[];exception_ids=[]\n        for index,row in enumerate(observation_rows(args.reference)):\n            if all(step[\"status\"]==\"succeeded\" and step[\"error\"] is None for step in row[\"steps\"]):\n                successful.append(index)\n            else:exception_ids.append(samples[index][\"id\"])\n        need(len(successful)==280 and len(exception_ids)==40,\n            \"all 280 successful original trajectories and all 40 exception trajectories accounted\")\n        need({category:sum(samples[i][\"category\"]==category for i in successful)\n              for category in (\"normal\",\"ieee\",\"alpha\",\"mixed\")}==dict(normal=192,ieee=64,alpha=24,mixed=0),\n            \"frozen successful normal/IEEE/alpha population\")\n        report.update(complete_actual_reference_cases=320,successful_actual_trajectory_count=280,\n            exception_trajectory_count=40,exception_case_ids=exception_ids,\n            exception_trajectories_qualified_by_this_run=False)\n        selected=list(successful)\n        if args.case:\n            need(set(args.case)<={samples[i][\"id\"] for i in successful},\n                \"diagnostic case must be a whole successful original trajectory\")\n            selected=[i for i in selected if samples[i][\"id\"] in args.case]\n"),
    ("status=\"PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS\",cases_executed=len(selected),complete320=len(selected)==320,",
     "status=\"PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS_MODE0\",cases_executed=len(selected),complete320=False,\n            complete_successful_population280=len(selected)==280,"),
    ("status=\"FAIL_TYPED_OWNED_SGD_OPTIONS\",",
     "status=\"FAIL_TYPED_OWNED_SGD_OPTIONS_MODE0\","),
    ("(\"status\",\"cases_executed\",\"complete320\",\"reference_mismatches\",\"frames\")",
     "(\"status\",\"cases_executed\",\"complete_successful_population280\",\"reference_mismatches\",\"frames\")"),
]


def derive():
    original = PARENT.read_bytes()
    if hashlib.sha256(original).hexdigest() != PARENT_SHA:
        raise ValueError("complete frozen options320 reader identity changed")
    actual = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        if actual.count(a) != 1 or b in actual:
            raise ValueError("non-unique explicit mode-zero derivation: " + before)
        actual = actual.replace(a, b, 1)
    inverse = actual
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        if inverse.count(b) != 1:
            raise ValueError("non-unique complete mode-zero inverse: " + after)
        inverse = inverse.replace(b, a, 1)
    if inverse != original:
        raise ValueError("complete options320 source inverse failed")
    return actual, dict(
        schema="heptatorch.typed-owned-sgd-options.mode0-derivation.v1",
        original_sha256=PARENT_SHA,
        derived_sha256=hashlib.sha256(actual).hexdigest(),
        complete_original_inverse=True,
        explicit_edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        original_numerical_metadata_state_lifetime_owner_predicates_preserved=True,
        selected_original_successful_trajectories=280,
        original_exception_trajectories_retained_as_separate_scope=40,
        original_reference_population=320,
        mode0_exception_side_effect_equivalence_claimed=False,
    )


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use Python -I -S -B with assertions enabled")
    body, proof = derive()
    scope = dict(__file__=str(Path(__file__).resolve()),
                 __name__="options_atomic_success_derived",
                 MODE0_DERIVATION=proof)
    exec(compile(body, str(Path(__file__).resolve()), "exec", dont_inherit=True, optimize=0), scope)
    scope["main"]()
    if hashlib.sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError("complete original options320 reader changed during execution")


if __name__ == "__main__":
    main()
