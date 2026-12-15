"""Derive genuine nested training from the entire already declared coupled88 producers."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "nested_reference.py": {
        "parent": "reference.py",
        "sha256": "8e9e9cd720d3f9565f244faa2061cdc4b27ff5d19b8c62e872418e66c1d97b0d",
        "derived_sha256": "327937bb82a86c4b2d0f67f65edf0659cfb598d9e88d4b0b58d6c06acd824efc"
    },
    "nested_coupled.py": {
        "parent": "coupled.py",
        "sha256": "cee1d0dffce3c364b481b93fd0d02e66953228665dbd74d3ab89eaf55e9a096e",
        "derived_sha256": "c555780b9338691636c254c7f29ea3426a3875cb2ea66a93872e16f0c948ad44"
    }
}
EDITS = {
    "nested_reference.py": [
        [
            "\"\"\"Collect fresh actual Torch coupled88, including two real backwards per shared leaf.\"\"\"",
            "\"\"\"Collect fresh actual Torch nested coupled88 with two real views for every backward contribution.\"\"\"",
            1
        ],
        [
            "                    view=p.as_strided(spec[\"shape\"],spec[\"strides\"],0);view.backward(part_seed,retain_graph=True)\n",
            "                    middle=p.as_strided(spec[\"shape\"],spec[\"strides\"],0)\n                    view=middle.as_strided(spec[\"shape\"],spec[\"strides\"],0);view.backward(part_seed,retain_graph=True)\n                    globals()[\"_NESTED_CREATED\"]+=2;globals()[\"_NESTED_BACKWARDS\"]+=1\n",
            1
        ],
        [
            "                view=p.as_strided(spec[\"shape\"],spec[\"strides\"],0);view.backward(seed,retain_graph=True)\n",
            "                middle=p.as_strided(spec[\"shape\"],spec[\"strides\"],0)\n                view=middle.as_strided(spec[\"shape\"],spec[\"strides\"],0);view.backward(seed,retain_graph=True)\n                globals()[\"_NESTED_CREATED\"]+=2;globals()[\"_NESTED_BACKWARDS\"]+=1\n",
            1
        ],
        [
            "    module.__file__ = str(ORIGINAL)\n",
            "    module.__file__ = str(ORIGINAL)\n    module._NESTED_CREATED = module._NESTED_BACKWARDS = 0\n",
            1
        ],
        [
            "ordinary_cases_keep_the_original_single_backward=True",
            "ordinary_cases_use_two_real_views_and_one_backward=True",
            1
        ],
        [
            "    paths = [Path(__file__).resolve(), HERE / \"cases.py\", fixtures.ORIGINAL, ORIGINAL, custody_path, core_path]\n",
            "    paths = [Path(__file__).resolve(), HERE / \"cases.py\", fixtures.ORIGINAL, ORIGINAL, custody_path, core_path,\n             _NESTED_ORIGINAL_PATH, _NESTED_HELPER_PATH, _NESTED_INHERIT_PATH]\n",
            1
        ],
        [
            "    report = dict(schema=\"heptatorch.dual-options.coupled-actual-reference.v1\",",
            "    need(reference._NESTED_CREATED == 1776 and reference._NESTED_BACKWARDS == 888,\n         \"all actual nested view constructions and real backward contributions completed\")\n    report = dict(schema=\"heptatorch.nested-dual-options.coupled-actual-reference.v1\",",
            1
        ],
        [
            "PASS_ACTUAL_TORCH_DUAL_OPTIONS_REFERENCE88",
            "PASS_ACTUAL_TORCH_NESTED_DUAL_OPTIONS_REFERENCE88",
            1
        ],
        [
            "        reference_derivation=proof, custody_derivation=custody_proof,",
            "        reference_derivation=proof, custody_derivation=custody_proof,\n        nested_reference_source_inverse=_NESTED_SOURCE_PROOF,\n        actual_nested_views=reference._NESTED_CREATED, actual_nested_backwards=reference._NESTED_BACKWARDS,\n        nested_creator_order_labels_are_native_provenance_only=True,",
            1
        ]
    ],
    "nested_coupled.py": [
        [
            "\"\"\"Run both AD engines through one Owner and one SGD optimizer against fresh coupled88.\"\"\"",
            "\"\"\"Train using alternating two-node nested graphs in one Owner and optimizer against fresh actual nested88.\"\"\"",
            1
        ],
        [
            "import importlib.util\n",
            "import importlib.util\nimport inspect\nimport textwrap\n",
            1
        ],
        [
            "heptatorch.dual-options.coupled-actual-reference.v1",
            "heptatorch.nested-dual-options.coupled-actual-reference.v1",
            1
        ],
        [
            "PASS_ACTUAL_TORCH_DUAL_OPTIONS_REFERENCE88",
            "PASS_ACTUAL_TORCH_NESTED_DUAL_OPTIONS_REFERENCE88",
            1
        ],
        [
            "    producer = HERE / \"reference.py\"\n",
            "    producer = HERE / \"nested_reference.py\"\n",
            1
        ],
        [
            "    _, original, derived, proof = reference.derive()\n",
            "    _, original, derived, proof = reference.derive()\n    need(report[\"nested_reference_source_inverse\"] == reference._NESTED_SOURCE_PROOF\n         and report[\"actual_nested_views\"] == 1776 and report[\"actual_nested_backwards\"] == 888,\n         \"whole nested reference derivation and executed actual two-view backward census\")\n",
            1
        ],
        [
            "    class Case(Parent):\n",
            "    call_original = inspect.getsource(base.Case.call)\n    need(call_original.count(\"def call(\") == 1 and call_original.count(\"self.refusals += 1\") == 1,\n         \"the entire original complete-Owner transactional call method\")\n    call_derived = call_original.replace(\"def call(\", \"def nested_call(\", 1).replace(\n        \"self.refusals += 1\", \"self.nested_refusals += 1\", 1)\n    need(call_derived.replace(\"self.nested_refusals += 1\", \"self.refusals += 1\", 1).replace(\n         \"def nested_call(\", \"def call(\", 1) == call_original,\n         \"whole original status, ordered reply, full Owner, pointer and no-partial-publication predicates\")\n    namespace = dict(base.__dict__)\n    exec(compile(textwrap.dedent(call_derived), str(Path(base.__file__)) + \":separate-nested-counter\",\n                 \"exec\", dont_inherit=True, optimize=0), namespace)\n\n    class Case(Parent):\n        nested_call = namespace[\"nested_call\"]\n        nested_call_inverse = dict(original_sha256=sha(call_original.encode()),\n            derived_sha256=sha(call_derived.encode()), complete_original_method_inverse=True,\n            all_original_transaction_predicates_preserved=True, separate_counter_only=True)\n\n",
            1
        ],
        [
            "            self.mixed_steps = []\n",
            "            self.mixed_steps = []\n            self.nested_refusals = 0\n            self.nested_graphs = []\n",
            1
        ],
        [
            "        def bind_round(self, index):\n",
            "        def nested_graph(self, parameter, middle, root, order, private, label):\n            memory = self.observer.Memory(self.owner(label)[\"bytes\"])\n            leaf = self.borrowed.decode(memory, parameter, True, self.observer)\n            views = [self.borrowed.decode(memory, middle, not private, self.observer),\n                     self.borrowed.decode(memory, root, True, self.observer)]\n            evidence = []\n            for depth, (value, action) in enumerate(zip(views, order), 1):\n                node = value[\"descriptor\"]\n                parent = leaf if depth == 1 else views[0]\n                hold = memory.row(6, node[34])\n                storage, raw = memory.storage(hold[2])\n                words = captured.words(raw)\n                tag = 0x4849414358323137 if action == 11 else 0x4849414348323231\n                need(hold[3:] == (1, 0, 0, 0, 0) and storage[3] == 64 and storage[5:8] == (1, 1, 0)\n                     and words == [tag, 1, value[\"node\"], node[40], parent[\"node\"],\n                                   parent[\"descriptor\"][40], depth, leaf[\"node\"]],\n                     \"all eight actual metadata words and the entire private Hold/Storage record\")\n                need(node[4] == node[9] == node[51] == node[83] == 1 and node[5] == 44\n                     and node[6] == parent[\"node\"] and node[80] == leaf[\"node\"]\n                     and node[81] == leaf[\"descriptor\"][40] and node[82] == leaf[\"version\"][2]\n                     and node[27:29] == leaf[\"descriptor\"][27:29]\n                     and node[11] == 0 and node[26] == int(depth == 1)\n                     and value[\"image\"][\"shape\"] == leaf[\"image\"][\"shape\"]\n                     and value[\"image\"][\"strides\"] == leaf[\"image\"][\"strides\"]\n                     and value[\"image\"][\"logical_hex\"] == leaf[\"image\"][\"logical_hex\"],\n                     \"actual immediate-parent edge, leaf UID, Version, shared Storage and complete nested geometry\")\n                evidence.append(dict(node=value[\"node\"], descriptor=list(node), image=value[\"image\"],\n                                     metadata_hold=list(hold), metadata_storage=list(storage), metadata_words=words))\n            need(views[0][\"descriptor\"][25] == int(not private) and views[1][\"descriptor\"][25] == 1,\n                 \"intermediate public-wrapper lifetime and actual retained private parent are explicit\")\n            return dict(private_intermediate=private, leaf_node=leaf[\"node\"], views=evidence)\n\n        def bind_round(self, index):\n",
            1
        ],
        [
            "                    opcode, action = (218, 1) if engine == \"A\" else (221, 7)\n                    result, = self.call([(opcode, 1, action, self.tokens[\"parameter:\" + name],\n                        self.wire.Payload(geometry), len(geometry), 0, 0)], label + \"-view-\" + engine + \"-\" + name)\n                    need(result[\"value\"] and not result[\"payload\"] and result[\"value\"] not in self.tokens.values(),\n                         \"distinct actual view from the selected real AD engine\")\n                    self.tokens[view_role] = result[\"value\"]\n                    command = ((218, 1, 3, self.tokens[view_role], self.tokens[seed_role], 0, 0, 0)\n                               if engine == \"A\" else\n                               (221, 1, 1, self.tokens[view_role], self.tokens[seed_role], 1, 0, 0))\n                    self.ack([command], label + \"-backward-\" + engine + \"-\" + name)\n                    self.backend_calls[engine] += 1\n                    release = (211, 4) if engine == \"A\" else (221, 10)\n                    self.ack([(release[0], 1, release[1], self.tokens.pop(view_role), 0, 0, 0, 0),\n                              (147, 1, 5, self.tokens.pop(seed_role), 0, 0, 0, 0)],\n                             label + \"-release-seed-view-\" + engine + \"-\" + name)\n",
            "                    order = (11, 7) if engine == \"A\" else (7, 11)\n                    parameter = self.tokens[\"parameter:\" + name]\n                    middle_role = \"nested-middle:\" + name\n                    middle = None\n                    late = (2300, 1, 99, parameter, 0, 0, 0, 0)\n                    for depth, action in enumerate(order, 1):\n                        parent = parameter if depth == 1 else middle\n                        command = (2300, 1, action, parent, self.wire.Payload(geometry), len(geometry), 0, 0)\n                        self.nested_call([command, late], label + \"-nested-create-late-\" + str(depth) + \"-\" + name,\n                                         error=7)\n                        result, = self.call([command], label + \"-nested-create-\" + str(depth) + \"-\" + name)\n                        need(result[\"value\"] and not result[\"payload\"] and result[\"value\"] not in self.tokens.values(),\n                             \"one distinct real view for each of the two alternating creator nodes\")\n                        if depth == 1:\n                            middle = result[\"value\"]\n                            self.tokens[middle_role] = middle\n                        else:\n                            self.tokens[view_role] = result[\"value\"]\n                    root = self.tokens[view_role]\n                    self.nested_graph(parameter, middle, root, order, False, label + \"-public-chain-\" + name)\n                    self.ack([(2300, 1, 10, self.tokens.pop(middle_role), 0, 0, 0, 0)],\n                             label + \"-drop-intermediate-public-wrapper-\" + name)\n                    witness = self.nested_graph(parameter, middle, root, order, True,\n                                                label + \"-retained-private-intermediate-\" + name)\n                    command = (2300, 1, 1, root, self.tokens[seed_role], 1, 0, 0)\n                    self.nested_call([command, late], label + \"-nested-backward-then-late-error-\" + name, error=7)\n                    self.ack([command], label + \"-nested-backward-\" + engine + \"-\" + name)\n                    self.backend_calls[engine] += 1\n                    self.ack([(2300, 1, 10, self.tokens.pop(view_role), 0, 0, 0, 0),\n                              (147, 1, 5, self.tokens.pop(seed_role), 0, 0, 0, 0)],\n                             label + \"-release-nested-root-and-seed-\" + name)\n                    memory = self.observer.Memory(self.owner(label + \"-both-nested-descriptors-reclaimed-\" + name)[\"bytes\"])\n                    for item in witness[\"views\"]:\n                        retired = memory.node(item[\"node\"])\n                        need(retired[25] == retired[30] == retired[38] == 0,\n                             \"root release actually reclaims both the root and privately retained intermediate\")\n                    witness.update(creator_order_label=engine, actual_backward_completed=True,\n                                   both_descriptors_reclaimed=True)\n                    self.nested_graphs.append(witness)\n",
            1
        ],
        [
            "                getter = 217 if engines[-1] == \"A\" else 221\n",
            "                getter = 2300\n",
            1
        ],
        [
            "heptatorch.dual-options.coupled-native.v1",
            "heptatorch.nested-dual-options.coupled-native.v1",
            1
        ],
        [
            "        inputs.read(Path(__file__).resolve())\n",
            "        inputs.read(Path(__file__).resolve())\n        for path in (_NESTED_ORIGINAL_PATH, _NESTED_HELPER_PATH, _NESTED_INHERIT_PATH):\n            inputs.read(path)\n        report[\"complete_nested_training_source_inverse\"] = _NESTED_SOURCE_PROOF\n",
            1
        ],
        [
            "        for name in (\"cases.py\", \"reference.py\", \"binding.py\"):\n",
            "        for name in (\"cases.py\", \"nested_reference.py\", \"binding.py\"):\n",
            1
        ],
        [
            "                 \"each actual trajectory executes both AD engines\")\n",
            "                 \"each actual trajectory executes both alternating nested creator orders\")\n            need(current.nested_refusals == 3 * sum(current.backend_calls.values())\n                 and len(current.nested_graphs) == sum(current.backend_calls.values())\n                 and sum(bool(row[\"expected_status\"]) for row in current.calls) == current.refusals + current.nested_refusals,\n                 \"complete independent nested success, late-rollback and actual failed-frame census\")\n",
            1
        ],
        [
            "                original_training_case_completed=True)\n",
            "                original_training_case_completed=True,\n                nested_graphs=current.nested_graphs, nested_exact_owner_refusals=current.nested_refusals,\n                nested_transaction_method_inverse=current.nested_call_inverse)\n",
            1
        ],
        [
            "actual_backwards_by_engine",
            "nested_backwards_by_creator_order",
            2
        ],
        [
            "backwards_by_engine",
            "nested_backwards_by_creator_order",
            2
        ],
        [
            "        readback = cas_module.Reader(output / \"owner-cas\")\n",
            "        nested_backs = sum(sum(row[\"nested_backwards_by_creator_order\"].values()) for row in report[\"cases\"])\n        nested_rollbacks = sum(row[\"nested_exact_owner_refusals\"] for row in report[\"cases\"])\n        need(nested_backs == 888 and nested_rollbacks == 2664\n             and sum(len(row[\"nested_graphs\"]) for row in report[\"cases\"]) == 888,\n             \"all actual alternating nested training graphs and extra complete-Owner rollbacks\")\n        report.update(nested_backwards=nested_backs, nested_views_created=2 * nested_backs,\n            private_intermediate_lifecycles=nested_backs, nested_extra_exact_owner_refusals=nested_rollbacks,\n            creator_order_labels={\"A\": [217, 220], \"B\": [220, 217]},\n            actual_backward_entry_opcode=2300, independent_backend_218_backwards_claimed=False)\n        readback = cas_module.Reader(output / \"owner-cas\")\n",
            1
        ],
        [
            "PASS_ACTUAL_TORCH_AND_NATIVE_COUPLED_DUAL_OPTIONS88",
            "PASS_ACTUAL_TORCH_AND_NATIVE_NESTED_COUPLED_DUAL_OPTIONS88",
            1
        ],
        [
            "FAIL_COUPLED_DUAL_OPTIONS",
            "FAIL_NESTED_COUPLED_DUAL_OPTIONS",
            1
        ]
    ]
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive(name):
    need(__debug__ and name in PINS, "fixed complete nested training producer")
    pin = PINS[name]
    path = ROOT / "tests/dual_options_training_v1" / pin["parent"]
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == pin["sha256"], "entire original coupled88 producer")
    helper_path = HERE / "inherit.py"
    spec = importlib.util.spec_from_file_location("nested_training_whole_source_inverse", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    body, proof = helper.changed(raw, EDITS[name])
    need(identity(body)["sha256"] == pin["derived_sha256"], "fixed complete nested training derivation")
    proof.update(schema="heptatorch.nested-dual-options.training-producer-inverse.v1",
        original_path=str(path), adapter_path=str(Path(__file__).resolve()),
        complete_original_source_inverse=True,
        all_original8_step19_event_parameter_gradient_state_and_owner_predicates_preserved=True,
        original_captured_exception_and_atomic_mode0_populations_preserved=True,
        two_actual_views_per_backward_contribution=True,
        both_creator_orders_and_shared_leaf_trajectories=True,
        original_independent_engine_coupled88_replaced=False,
        source_only=True, original_runtime_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    return path, body, proof


def module(name, location):
    location = Path(location).resolve(strict=True)
    path, body, proof = derive(name)
    value = types.ModuleType("nested2330_complete_" + name.removesuffix(".py"))
    value.__file__ = str(location)
    value._NESTED_SOURCE_PROOF = proof
    value._NESTED_ORIGINAL_PATH = path
    value._NESTED_HELPER_PATH = Path(__file__).resolve()
    value._NESTED_INHERIT_PATH = HERE / "inherit.py"
    sys.modules[value.__name__] = value
    exec(compile(body, str(path) + ":two-real-nested-views-and-original-optimizer-predicates",
                 "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value, proof


def invoke(name, value, proof, location):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    location = Path(location).resolve(strict=True)
    producer, helper = location.read_bytes(), Path(__file__).read_bytes()
    value.main()
    need(derive(name)[2] == proof and location.read_bytes() == producer
         and Path(__file__).read_bytes() == helper, "whole nested producer inverse and all sources unchanged")
    report = dict(proof, producer=dict(path=str(location), **identity(producer)),
                  helper=dict(path=str(Path(__file__).resolve()), **identity(helper)))
    with (args.output / "nested-training-source-inverse.json").open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
