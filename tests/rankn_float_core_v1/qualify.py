#!/usr/bin/env python3
"""Run and replay all four unchanged arithmetic families on the exact shared float-core1563 image.

The original F32/F64 native.execute functions, case populations and replay
adapters are imported from SHA-pinned complete files. Only the outer collector
and cold-build selection change. No numeric, lifetime, physical-owner, framing
or EOF predicate in those original case checkers is modified. Each execution
retains complete source originals, fixed inputs, raw traffic and whole Owners.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PINS = {'tests/rankn_f32_binary/build_binding.py': '07192113484dc2736348915530273bc71324d0ab6906ddaeb668b817c20b2e50', 'tests/rankn_f32_binary/cases.py': '49a1ab227f6539ac903783930fd494ef273edb3d51f652c0558a5b8cf85d29c9', 'tests/rankn_f32_binary/collect_reference.py': 'e5b8589b8ac5ac409b7f495bb813eb05da872ac56b9f7831dfc741e42f8b12f3', 'tests/rankn_f32_binary/collect_reference_local.py': '671255a39ee4c1b67b1477f10a4c2a39514306f5dbb7fe17b8d6e9b618677075', 'tests/rankn_f32_binary/compare_reference.py': 'a8036d6fed227047ceb487f6818a084c11a8d24463625bf6437b25311fa6de43', 'tests/rankn_f32_binary/independent.py': 'a6273fe72a42c3a7b1a051abb8cf34c4303e161495286f15122c1bd509908a98', 'tests/rankn_f32_binary/native.py': '6a16351d1209538328504ea49b1de097ec222a5684a7981f8e0298661a6d6196', 'tests/rankn_f32_binary/native_replay.py': '1e559bf2436b50c1f912663a3c51161f61781607d34a61449ab52fac0b0eb8ff', 'tests/rankn_f32_binary/read_reference.py': '8b0e33241278ae7b40105ebad90c94a7cfc33f105a9dd425d1d795fdbc9c89c1', 'tests/rankn_f32_binary/reference.py': 'b740aa0d8f850b2d0d0f96e91759766d71d5db704b159f976723b29b55c48219', 'tests/rankn_f32_binary/reference_identity.py': '388b493bdafc36500b725e8516b1e3bb839272e8a74db14b687bc1825a3b3730', 'tests/rankn_f32_binary/test_independent_reader.py': 'ba9a02f81ae2090db0232f47b1e87d5b1fc5399c91103611a4aa5e7e031239a3', 'tests/rankn_f32_binary/verify_archive.py': 'f6b7c400880790ae8897a71c22598317b9c5086379dc3315387b2809a3890585', 'tests/rankn_f32_division_v1/build_binding.py': 'b18c5b3e5759af3ba22277371ad83c58ad747d55dc54483dc2605c3afdd08c29', 'tests/rankn_f32_division_v1/cases.py': 'd2abfdbf02574989fb0d093ec9a33a3016e6efb88c7eb3ec4ec69e6e9d04843c', 'tests/rankn_f32_division_v1/collect_reference.py': '389c438e47f89343f38bb57f53abfccad94ba8ee9b69eb4730ff9ec20736219f', 'tests/rankn_f32_division_v1/compare_reference.py': '12b9abf824890d0da74d993e64b5333f3833dd0f55dbbb72009fec9ff31047f7', 'tests/rankn_f32_division_v1/controls.py': 'd0771b2a0be214cbf17fccdfa9b0e77b31d6663d6b2e083697bed6529fe3d5e7', 'tests/rankn_f32_division_v1/controls_replay.py': '1525afb4cbdc6bc90d063268f9d1c43808a4fa757d76308d076c380ec4f781a3', 'tests/rankn_f32_division_v1/ieee_division.py': 'f5a7d6d437e9a9373b7da806d8b4271a868f8dd06d7c4d86b5e64db8b39e0d96', 'tests/rankn_f32_division_v1/native.py': '9eb4563bd3f95f6502cecb02b323a6e7f6dd7535518f6d1182cefb04a5ac8f32', 'tests/rankn_f32_division_v1/native_replay.py': '888db744d75dbd380281a01fd38c2af61e783f1bce34e3cef40fa7b47682990b', 'tests/rankn_f32_division_v1/oracle.py': '3bb3a01dedd67e405020f7400371b740b5f65e281dbac0fabab00e5f00ab393a', 'tests/rankn_f32_division_v1/parent_f32_regression.py': '7b1db60f0c447150a28ee68766c9edf2af4bd2c94c81e184fc4a453856a85c0d', 'tests/rankn_f32_division_v1/reference.py': '3e61041748c0ac438f54b02b9767678aa9285474365a2928710462a6276f5f3f', 'tests/rankn_f64_binary_v1/build_binding.py': '2e015d3b1fc969b452522f082def8fc96689e297faca146ff7037a99fad34f4a', 'tests/rankn_f64_binary_v1/cases.py': '9d61a32342452c5f7d5f3e6c991c26d070f1f2a56c874807699c0340b72e4cd8', 'tests/rankn_f64_binary_v1/collect_reference.py': '86fb09a811978054f82e407ae170db0ad04c77f675070e3537696951a1d90d71', 'tests/rankn_f64_binary_v1/compare_reference.py': 'a525a3a98c24e10b6b27f79aabd80b8c7bf34fc03534dce73fc660fb56faa28a', 'tests/rankn_f64_binary_v1/controls.py': 'd92832c2e71b0b3cd6a7ec15ca4ae8034ab6fa99815ee35b408b7c286ab8442c', 'tests/rankn_f64_binary_v1/controls_replay.py': '53a099506a600e460e741eab9659121874e39e61dfda5dea4f1829c537899670', 'tests/rankn_f64_binary_v1/independent.py': 'a6273fe72a42c3a7b1a051abb8cf34c4303e161495286f15122c1bd509908a98', 'tests/rankn_f64_binary_v1/native.py': 'b96318b9a45ef72a11d3372e972482af62ecfbfd00d1a25da09c5bc90f65651e', 'tests/rankn_f64_binary_v1/native_replay.py': 'f9ab5727c1aac720bb9aa57e8ead4ceab5f6b375f02cd8429c6ac8887db2954d', 'tests/rankn_f64_binary_v1/oracle.py': '98c143ce249dc41fb00dcb6611cb7863d81f0b1c7d94bb5dcbf8afbe46c66aec', 'tests/rankn_f64_binary_v1/parent_f32_regression.py': '5c40000bd8bb91332123fc10694e5e4e2dbfb5dca40d1bf587ff71b4774a4a5b', 'tests/rankn_f64_binary_v1/read_reference.py': '95891d0feded4a3c0c0e2ca97d3afee32424a0af152d2dbd85d5a6d6ebf58330', 'tests/rankn_f64_binary_v1/reference.py': '8d4fa3881e3605f34f48551d5ce67ed8bbcad9ca191fae00731c2d6f370dbfd1', 'tests/rankn_f64_binary_v1/reference_identity.py': '9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949', 'tests/rankn_f64_binary_v1/test_oracle.py': '2709379446224fbc062b54af81b507a5477535b538578432cd28eca4c5379341', 'tests/rankn_f64_binary_v1/test_reference_reader.py': '48cff189d6981dffca4b9f5bd0de9c615772dd730e26b9a04f60fe6909e41c19', 'tests/rankn_f64_division_v1/build_binding.py': '71f6923397f43c79d9c8cb2228d95371286c12fad84953a7389eac571ea4a5b6', 'tests/rankn_f64_division_v1/cases.py': '9a1ec07cee202dcdc661e4319471a75aa04bf1fce95fa8b4e6726e29746dc6d0', 'tests/rankn_f64_division_v1/collect_reference.py': '4411a2b2ea368f1c442dde86501df26d75a1724d0af06d07749c6fee18488fff', 'tests/rankn_f64_division_v1/compare_reference.py': '0f1faad47d79c94aec411760e5da419a0decee5c6bd792815a4b9851d666b0cd', 'tests/rankn_f64_division_v1/controls.py': 'ac4951b8c5107e7558e053c6cb4fd908e852765e638e27982ba9710c3ef0987b', 'tests/rankn_f64_division_v1/controls_replay.py': '47674da96585dfea9f35c7fa154e2047659ef855a6470a1ae8718b34dd4d4ed3', 'tests/rankn_f64_division_v1/native.py': 'd15a4639fc95def0821421cb0b60f6716880974cce43c0c56a813a11d35cc50d', 'tests/rankn_f64_division_v1/native_replay.py': '62db37351612c65231671cedc6af662ce445b10be99e905a60044395989765a2', 'tests/rankn_f64_division_v1/oracle.py': '38456e7ce678472964335a71fb529d2f5e4f8e0cd354e4c249048fcbe29cc988', 'tests/rankn_f64_division_v1/parent_regression.py': '77522e85bba01e5ee649034047cb5a197073b660c756113ba9a34e7461f5aab0', 'tests/rankn_f64_division_v1/reference.py': '76be804e08a90e5c0eb2d947d130be07e6da64c68b12a0a7f8dd58975a4c0451', 'tests/rankn_f64_division_v1/test_oracle.py': 'd77d7e68f9597cd8bc962b615f84d8c475f457707977ed061f89397fc4cab476', 'tests/rankn_index_views/support.py': '5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c', 'tests/rankn_shape_views/native_replay.py': '40665cce304da46d58f6d2a648a5474803c5a4a27e7464a079b2eff1a8777f63'}
PROFILES = {'f32_binary': {'directory': 'rankn_f32_binary', 'cases': 496, 'sessions': 31, 'frames': 3503, 'owners': 3472, 'population': '9b4d58453fe1db364027065f37ad00b0443558342d9c5e4de7d6d10b61908bc7', 'operations': 3}, 'f64_binary': {'directory': 'rankn_f64_binary_v1', 'cases': 512, 'sessions': 32, 'frames': 3616, 'owners': 3584, 'population': '742a5ff88b5cb31354c45b8cb523a2d50ecc05be8c1aee2b14b6b7b8b206f5a2', 'operations': 3}, 'f32_div': {'directory': 'rankn_f32_division_v1', 'cases': 572, 'sessions': 36, 'frames': 2896, 'owners': 2860, 'population': '56aada004ef671b7f2663f0438317a94da78768cd9e6154566a5262c8624a6f0', 'operations': 1}, 'f64_div': {'directory': 'rankn_f64_division_v1', 'cases': 588, 'sessions': 37, 'frames': 2977, 'owners': 2940, 'population': 'cc956b31d64a70788cfe25d0dd3f859a230439189ceb4e9c3041963c61cc1284', 'operations': 1}}

PINS.update({'tests/rankn_float_unary_v1/test_validation.py': 'c81683d45523712bf27b81aff25a9b5da2eefb3272f613179d3e8a36e042dd53', 'tests/rankn_float_unary_v1/scope.py': '56a936a371fd0de0f8909d795db73f0e9c62d3fdb6e8e8d48c98a3a5ecd4f4c2', 'tests/rankn_float_unary_v1/retain_records.py': '5d8f280ed7c0182efedb0e69938fa1d6ab1ca09d226e3932ec9922128e01a187', 'tests/rankn_float_unary_v1/reference_identity.py': 'cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4', 'tests/rankn_float_unary_v1/reference.py': 'db6498310fad9bb61468efd279a4c25829934007dfd468eb7cadb6945daf97ce', 'tests/rankn_float_unary_v1/read_reference.py': 'bc6503b4d6062ac6d60b3d87769a6e9d021a0e4861529720d17ff0de8abbd4cc', 'tests/rankn_float_unary_v1/native_replay.py': '953065ae006d206a5669f75d833389e804f2ae45f8a37aad5a25dc7ce4d1bc6b', 'tests/rankn_float_unary_v1/native.py': 'ba774b9ad2d7499d912e870d93a2e2b8567bd2f01f1d2e72e952852b3bad7211', 'tests/rankn_float_unary_v1/controls_replay.py': 'ac3cbb1f4e73744b323078c14c7107bc725f5e39c3974526fa3718441165b530', 'tests/rankn_float_unary_v1/controls.py': 'd9f066b780bf49615aee7bc7d5ba79daa8e5a4a925131c3d2d418f98e2e1e22b', 'tests/rankn_float_unary_v1/compare_reference.py': 'e206f98eac36788e45ddcd9b81e0d2fac5a13350f6c3d59bbc5f42d3518c0d14', 'tests/rankn_float_unary_v1/collect_reference.py': '44ceffae76bbc5cd7d9a5ef933b54e42802d1cc808f02d4436c18a568bfcc2ea', 'tests/rankn_float_unary_v1/cases.py': '4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656', 'tests/rankn_float_unary_v1/build_binding.py': '4c893b137dea712c0cd79ffb12607a3caa0cf83d190bd5f5ba98931b92354bf2'})
PROFILES["unary"] = {'directory': 'rankn_float_unary_v1', 'cases': 564, 'sessions': 36, 'frames': 3984, 'owners': 3948, 'population': '0f25bb038881c0384c51bcb6a705927ef80df7f933bbba8657742be173dbf9e8', 'operations': 3}
UNARY_ORIGINAL_POPULATION = '8e4ebce71aa02d873986b856c2a1973a81287d8e1f24fe8f48dbeaf7eba39e3c'
UNARY_CONSTRUCTION_BOUNDARIES = ('f32-huge-empty0', 'f32-huge-empty1', 'f32-huge-empty2', 'f64-huge-empty0', 'f64-huge-empty1', 'f64-huge-empty2')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def inputs(dtype):
    profile = PROFILES[dtype]
    for relative, digest in PINS.items():
        need(sha((REPO / relative).read_bytes()) == digest, "entire frozen dependency " + relative)
    parent = module(HERE.parent / profile["directory"] / "native.py", "unchanged_" + dtype + "_parent1551")
    parent.s.pin_helpers()
    samples = parent.fixtures.cases()
    parent.case_indices = list(range(len(samples)))
    if dtype == "unary":
        need(len(samples) == 570 and parent.fixtures.digest(samples) == UNARY_ORIGINAL_POPULATION,
             "all original570 unary inputs, including six explicit constructor differences")
        parent.case_indices = [n for n, row in enumerate(samples) if row["id"] not in UNARY_CONSTRUCTION_BOUNDARIES]
        samples = [samples[n] for n in parent.case_indices]
    need(len(samples) == profile["cases"] and parent.fixtures.digest(samples) == profile["population"],
         "entire original " + dtype + " input population")
    need(parent.fixtures.ACTIONS == ({1: "neg", 2: "abs", 3: "sign"} if dtype == "unary" else {1: "add", 2: "sub", 3: "mul"} if profile["operations"] == 3 else {1: "div"}), "complete original operation population")
    inventory = dict(PINS)
    inventory.update(parent.s.PINS)
    inventory["tests/rankn_float_core_v1/qualify.py"] = sha(Path(__file__).read_bytes())
    inventory["tests/rankn_float_core_v1/check_build.py"] = sha((HERE / "check_build.py").read_bytes())
    for relative, digest in inventory.items():
        need(sha((REPO / relative).read_bytes()) == digest, "complete dependency inventory " + relative)
    return parent, samples, inventory


def retain_sources(output, inventory):
    for relative, digest in sorted(inventory.items()):
        raw = (REPO / relative).read_bytes()
        need(sha(raw) == digest, "frozen source retained " + relative)
        path = output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def status(dtype, replay=False):
    return "PASS_ALL" + str(PROFILES[dtype]["cases"]) + "_PARENT_" + dtype.upper() + "_ON_FLOAT_CORE_1563" + ("_PHYSICAL_REPLAY" if replay else "")


def run(dtype, binary, build_report, output):
    profile = PROFILES[dtype]
    parent, samples, inventory = inputs(dtype)
    s = parent.s
    binder = module(HERE / "check_build.py", "parent_new_candidate_binding")
    bound = binder.bind_build(build_report, binary)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "parent_live_wire")
    observer = s.load("tests/rankn_views/observer.py", "parent_physical_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "parent_cas")
    output.mkdir(parents=True, exist_ok=False)
    retain_sources(output, inventory)
    population = canonical(samples)
    need(sha(population) == profile["population"], "whole literal input population")
    (output / "case-population.json").write_bytes(population)
    s.save(output / "inputs.json", dict(build=bound, source_files=inventory,
                                        dtype=dtype, batch_cases=16,
                                        case_population_sha256=profile["population"]))
    cas = storage.Writer(output / "owner-cas")
    active, completed, sessions = None, 0, []
    try:
        with (output / "cases.jsonl").open("x") as records:
            for number, sample in enumerate(samples):
                if active is None:
                    active = s.Run(binary, output / f"batch-{len(sessions):04d}", cas, wire, observer)
                    active.call([], label="initialize")
                row = parent.execute(active, sample, parent.case_indices[number])
                row["session"] = active.path.name
                records.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
                records.flush()
                completed += 1
                if completed % 16 == 0:
                    sessions.append(dict(active.finish(), name=active.path.name))
                    active = None
                    print(json.dumps(dict(stage="parent-" + dtype + "-on-float-core1563", cases=completed)), flush=True)
            if active is not None:
                sessions.append(dict(active.finish(), name=active.path.name))
                active = None
        frames = sum(row["frames"] for row in sessions)
        owners = sum(row["owner_observations"] for row in sessions)
        need(completed == profile["cases"] and len(sessions) == profile["sessions"], "all original cases and children")
        need(frames == profile["frames"] and owners == profile["owners"], "all original frames and physical observations")
        need(inputs(dtype)[2] == inventory and binder.bind_build(build_report, binary) == bound,
             "all sources and complete cold build unchanged")
        for relative, digest in inventory.items():
            need(sha((output / "producer" / relative).read_bytes()) == digest, "retained source unchanged " + relative)
        need((output / "case-population.json").read_bytes() == population, "retained original case bytes unchanged")
        report = dict(schema="heptatorch.float-core-family-regression.v1", status=status(dtype),
                      build=bound, dtype=dtype, cases=completed, calls=profile["operations"] * completed,
                      frames=frames, owner_observations=owners, sessions=sessions, owner_cas=cas.report(),
                      parent_case_checker_unchanged=True, parent_input_population_unchanged=True,
                      original_reference_cases=570 if dtype == "unary" else completed,
                      open_constructor_boundaries=list(UNARY_CONSTRUCTION_BOUNDARIES) if dtype == "unary" else [],
                      parent_replay_adapter_unchanged=True, native_executed=True, torch_executed=False,
                      original35_qualified=False, autograd_qualified=False,
                      whole_native_image_qualified=False, full_pytorch_rewrite_complete=False)
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", dict(status="FAIL_PARENT_ON_FLOAT_CORE_1563", dtype=dtype,
                                             completed=completed, traceback=traceback.format_exc()))
        raise


def replay(dtype, execution, build_report):
    profile = PROFILES[dtype]
    parent, samples, inventory = inputs(dtype)
    old = json.loads((execution / "inputs.json").read_bytes())
    report = json.loads((execution / "report.json").read_bytes())
    need(old["dtype"] == dtype and old["batch_cases"] == 16 and old["source_files"] == inventory
         and old["case_population_sha256"] == profile["population"], "entire executed input/source inventory")
    for relative, digest in inventory.items():
        need(sha((execution / "producer" / relative).read_bytes()) == digest,
             "complete retained source original " + relative)
    need((execution / "case-population.json").read_bytes() == canonical(samples), "entire original fixed input bytes")
    binder = module(HERE / "check_build.py", "parent_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(old["build"] == report["build"], "selected original build receipt")
    for key in bound:
        if key != "report_path":
            need(bound[key] == old["build"][key], "the exact shared float-core1563 image candidate cold build: " + key)
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "parent_independent_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "parent_replay_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "parent_replay_cas")
    adapter = module(HERE.parent / profile["directory"] / "native_replay.py", "parent_original_replay_adapter")
    cas = storage.Reader(execution / "owner-cas")
    records = [json.loads(row) for row in (execution / "cases.jsonl").read_bytes().splitlines()]
    need(len(records) == profile["cases"] and len(report["sessions"]) == profile["sessions"], "whole actual parent execution")
    frames = owners = cumulative = 0
    for batch in range(profile["sessions"]):
        session = wire.Session(execution / f"batch-{batch:04d}", bound, cas, observer, report["sessions"][batch])
        session.call([], "initialize")
        for number in range(batch * 16, min((batch + 1) * 16, profile["cases"])):
            row = parent.execute(adapter.RetainedRun(session, wire, observer), samples[number], parent.case_indices[number])
            row["session"] = session.path.name
            need(row == records[number], "entire original case reconstructed from original wire and Owner")
        session.finish()
        frames += session.at
        owners += session.owner_at
        cumulative += sum(row["length"] for row in session.owners)
    need(frames == report["frames"] == profile["frames"]
         and owners == report["owner_observations"] == profile["owners"], "every original frame and Owner consumed")
    owner_paths = list((execution / "owner-cas/owners").iterdir())
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    need({p.stem for p in owner_paths} == cas.used_owners and {p.stem for p in block_paths} == cas.used_blocks,
         "entire original CAS consumed")
    store = report["owner_cas"]
    need(store["schema"] == "heptatorch.whole-owner-cas.v1" and store["block_bytes"] == 65536
         and store["unique_owners"] == len(owner_paths) and store["unique_blocks"] == len(block_paths)
         and store["actual_observations"] == owners and store["full_raw_owner_bytes_retained"] is True
         and store["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in block_paths)
         and store["cumulative_raw_bytes"] == cumulative, "complete physical evidence store census")
    need(report["schema"] == "heptatorch.float-core-family-regression.v1"
         and report["status"] == status(dtype) and report["dtype"] == dtype
         and report["cases"] == profile["cases"] and report["calls"] == profile["operations"] * profile["cases"]
         and report["parent_case_checker_unchanged"] is True and report["parent_input_population_unchanged"] is True
         and report["parent_replay_adapter_unchanged"] is True
         and report["native_executed"] is True and report["torch_executed"] is False
         and report["original35_qualified"] is False and report["autograd_qualified"] is False
         and report["whole_native_image_qualified"] is False and report["full_pytorch_rewrite_complete"] is False,
         "unchanged bounded original execution claims")
    need(inputs(dtype)[2] == inventory, "frozen replay source inventory unchanged")
    return dict(status=status(dtype, True), dtype=dtype, cases=profile["cases"], calls=profile["operations"] * profile["cases"],
                frames=frames, owner_observations=owners, cumulative_owner_bytes=cumulative,
                all_original_parent_predicates_preserved=True, all_original_bytes_consumed=True,
                independent_wire_reconstruction=True, semantic_checker_shared_with_native_controller=True,
                second_independent_numerical_oracle=False, build=bound, native_executed=False,
                torch_executed=False, original35_qualified=False, autograd_qualified=False,
                whole_native_image_qualified=False, full_pytorch_rewrite_complete=False,
                execution_report_sha256=sha((execution / "report.json").read_bytes()),
                reader_sha256=sha(Path(__file__).read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(PROFILES), required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose actual native execution or pure replay")
    if args.replay is None:
        result = run(args.family, args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
    else:
        result = replay(args.family, args.replay.resolve(), args.build_report.resolve())
        with args.output.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("sessions", "owner_cas")}, sort_keys=True))


if __name__ == "__main__":
    main()
