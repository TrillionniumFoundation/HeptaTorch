"""Complete population and honest process accounting for the main2817 application."""
import collections


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def evaluate(cases, models, reports):
    specifications = cases.population(models)
    wanted = cases.counts(models)
    need(len(reports) == len(specifications) == wanted["processes"] == 136,
         "all 120 release-order and all 16 separate protocol/late control processes")
    totals = dict(frames=0,command_records=0,committed_success_response_records=0,
                  rejected_frames=0,complete_owner_observations=0)
    formal_edges, cleanup_edges = collections.Counter(), collections.Counter()
    incarnations, worker_incarnations, processes, runtime = set(), set(), [], None
    kinds = collections.Counter()
    owner_storage = dict(cumulative_raw_bytes=0,actual_observations=0,
        sum_per_process_unique_owners=0,sum_per_process_unique_blocks=0,
        stored_compressed_block_bytes=0)
    for specification, report in zip(specifications,reports):
        need(report["schema"] == "heptatorch.main2817.coexist225.native-case.v1"
             and report["status"] == "PASS_COMPLETE_SELECTED_MAIN2817_NATIVE_APPLICATION_CASE"
             and report["specification"] == specification
             and report["native_executed"] is True
             and report["actual_PyTorch_executed"] is False
             and report["complete_3104_qualified"] is False
             and report["triangle_and_backward_qualified"] is False
             and report["public_qualification"] == "HOLD",
             "every complete actual selected case passed with its exact bounded scope")
        result, execution = report["result"], report["execution"]
        need(result["schema"] == "heptatorch.main2817.coexist225.actual-case.v1"
             and result["specification"] == specification
             and result["frames"] == execution["frames"]
             and result["rejected_frames"] == execution["rollback_frames"]
             and result["full_final_state_equal"] is True
             and result["complete_3104_qualified"] is False
             and result["triangles_and_backward_qualified"] is False
             and result["actual_handles"] == {
                 name:int(value) for name,value in models["state"]["handles"].items()},
             "entire actual case result, all five handles and original runtime counts")
        need(execution["owner_observations"]
                 == 1 + 2*(result["frames"]-1) + 2*result["rejected_frames"]
             and execution["exit_code"] == 0
             and execution["stdout_EOF"] is execution["stderr_EOF"] is True,
             "all required original and added Owner reads and actual terminal EOFs")
        storage = execution["owner_storage"]
        initial_bytes = models["controls"]["complete_initialization"]["after"]["bytes"]
        expanded_bytes = len(models["state"]["state"])
        need(storage["schema"] == "heptatorch.whole-owner-cas.v1"
             and storage["block_bytes"] == 65536
             and storage["actual_observations"] == execution["owner_observations"]
             and storage["cumulative_raw_bytes"] == 4*initial_bytes
                 + (execution["owner_observations"]-4)*expanded_bytes
             and storage["full_raw_owner_bytes_retained"] is True,
             "all four initial-size reads and every expanded whole Owner are counted separately")
        for name in ("cumulative_raw_bytes","actual_observations","stored_compressed_block_bytes"):
            owner_storage[name] += storage[name]
        owner_storage["sum_per_process_unique_owners"] += storage["unique_owners"]
        owner_storage["sum_per_process_unique_blocks"] += storage["unique_blocks"]
        before,after = report["native_incarnation_before"],report["native_incarnation_after"]
        host = report["host"]
        need(before["ppid"] == after["ppid"] == host["pid"]
             and before["start_ticks"] == after["start_ticks"] > 0
             and before["start_ticks"] >= host["process"]["start_ticks"] > 0
             and before["session"] == after["session"] == host["process"]["session"]
             and before["process_group"] == after["process_group"] == host["process"]["process_group"],
             "actual same-session native child and stable PID incarnation")
        native_incarnation = (execution["pid"],before["start_ticks"])
        worker_incarnation = (host["pid"],host["process"]["start_ticks"])
        need(native_incarnation not in incarnations
             and worker_incarnation not in worker_incarnations
             and native_incarnation != worker_incarnation,
             "every selected case uses one fresh owned host and native process incarnation")
        incarnations.add(native_incarnation)
        worker_incarnations.add(worker_incarnation)
        processes.append(dict(index=specification["index"],kind=specification["kind"],
            native_pid=native_incarnation[0],native_start_ticks=native_incarnation[1],
            host_pid=worker_incarnation[0],host_start_ticks=worker_incarnation[1],
            frames=execution["frames"],owner_observations=execution["owner_observations"],
            rollback_frames=execution["rollback_frames"]))
        if runtime is None:
            runtime = report["runtime_identity"]
        need(report["runtime_identity"] == runtime
             and execution["native_sha256"] == runtime["sha256"],
             "one complete admitted production image across all actual processes")
        for name in ("frames","command_records","committed_success_response_records","rejected_frames"):
            totals[name] += result[name]
        totals["complete_owner_observations"] += execution["owner_observations"]
        kinds[specification["kind"]] += 1
        if specification["kind"] == "release-order":
            need(result["complete_release_edge_indices"] == specification["edge_indices"]
                 and result["frames"] == 13 and result["command_records"] == 12
                 and result["rejected_frames"] == 0,
                 "each complete formal release order and all 12 successful command records")
            formal_edges.update(result["complete_release_edge_indices"])
        else:
            cleanup_edges.update(result["complete_release_edge_indices"])
    need(all(totals[name] == wanted[name] for name in totals)
         and kinds == {"release-order":120,"legacy-protocol":15,"late-frame-rollback":1},
         "all actual native counts equal the entire input-derived population")
    expected_edges = collections.Counter(index
        for row in models["release"]["complete_graph"]["complete_orders"]
        for index in row["edge_indices"])
    need(formal_edges == expected_edges and set(formal_edges) == set(range(80))
         and sum(formal_edges.values()) == 600
         and sum(cleanup_edges.values()) == wanted["cleanup_release_requests"] == 78,
         "all 80 original source transitions are covered by all 600 formal releases")
    need(owner_storage["cumulative_raw_bytes"] == wanted["cumulative_raw_owner_bytes"] == 2201917440
         and owner_storage["actual_observations"] == 3456,
         "complete logical Owner read bytes are distinct from unique compressed CAS disk bytes")
    need(not incarnations.intersection(worker_incarnations),
         "separate actual supervisor hosts and production ELF children")
    return dict(schema="heptatorch.main2817.coexist225.application-population.v1",
        status="PASS_COMPLETE_ACTUAL_MAIN2817_FINITE_APPLICATION_POPULATION",
        expected_population=wanted,actual_population=totals,
        actual_native_processes=processes,complete_native_process_count=136,
        formal_release_processes=120,formal_release_calls=600,
        legacy_protocol_processes=15,late_frame_processes=1,
        cleanup_release_calls=78,total_release_calls=678,
        total_release_calls_excludes_legacy_protocol_probes=True,
        successful_legacy_protocol_release_probes=2,
        formal_release_edge_coverage=[dict(index=index,occurrences=formal_edges[index])
                                     for index in range(80)],
        cleanup_release_edge_coverage=[dict(index=index,occurrences=cleanup_edges[index])
                                      for index in sorted(cleanup_edges)],
        production_image=runtime,distinct_original_case12_recipes=1,
        complete_owner_storage_accounting=owner_storage,
        initial_owner_observations=544,expanded_owner_observations=2912,
        all_original_protocol_observations_retained=True,
        late_trial_mutation_observed_natively=False,
        late_trial_mutation_model_and_actual_committed_rollback_distinguished=True,
        all61_source_mutations_replayed_natively=False,
        actual_Torch_executed=False,complete_3104_qualified=False,
        triangle_and_backward_qualified=False,public_qualification="HOLD")
