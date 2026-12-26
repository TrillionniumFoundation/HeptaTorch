function createPSScopeFiveFiniteReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const CONTRACT={"source_root":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","steps":{"preflight":"Verify complete pins and run five PureShrink scope fixtures","finite":"Verify complete pins and run five PureShrink scope fixtures"},"schemas":{"preflight":"heptatorch.ps-scope-local-identity.finite-preflight.v1","finite":"heptatorch.ps-scope-local-identity.finite-result.v1","stdout":"heptatorch.ps-scope-local-identity.complete-finite-stdout.v1"},"preflight_fields":["schema","status","source_files_verified","input_bytes","roster_bytes","checkout_runtime_files","full_source_bytes","python_source_inventory","all_declared_python_compiled","qualification_claimed","scope"],"finite_fields":["schema","status","tests","failures","errors","skipped","expected_failures","unexpected_successes","methods","source_files_verified","full_source_bytes","actual_CPython312","full_verify_hia_calls","production_SOURCE_calls","native_calls","performance_measured","qualification_claimed"],"envelope_fields":["schema","artifact","encoding","bytes","sha256","blob_sha","base64"],"methods":["test_complete_single_region_inverse_and_other_functions","test_scope34_complete_values_bytes_and_unchanged_inputs","test_exact_hash_sequence_and_independent_following","test_original_errors_and_order","test_fresh_return_containers_and_repeated_calls"],"class_name":"ScopeIdentityFinite","runtime":{"files":6,"bytes":227100,"python_files":4,"javascript_files":0,"result_source_files":5,"result_source_bytes":223400,"separate_input_bytes":3700,"roster_bytes":3180},"timeouts":{"shared_preflight_finite_and_envelope_seconds":120,"cleanup_seconds":10,"job_minutes":6},"stdout_envelope":true,"readback_schema":"heptatorch.ps-scope-local-identity.finite-readback","scope":"Only five fixed PureShrink scope-record SOURCE fixtures. The fixtures isolate the exact original scope_records block and compare full before/after SOURCE text; they do not execute full verify_hia, production SOURCE, native code, a cold build or any actual original reader, and do not measure performance or 600-second fit. This candidate is not integrated into the scalar identity-reuse core or cold workflow."};
const SOURCES={"finite_input":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/input.json","blob_sha":"34b7b6e555d8a7ccd35e10c519f147fece0dff9f","bytes":3700,"sha256":"1631f5b63dd1a5d9a81ef0370079ee752b1ee34989f952d331170267eb82a592"},"runtime_roster":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/runtime-roster.json","blob_sha":"ce205d9cae896bc4aa1de9973d1353a1237a7b1d","bytes":3180,"sha256":"9aafcf98e1b551e94d5342adbabda9651193512fa74e1290c00ee9fe85591052"},"finite_test":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/test_scope_records.py","blob_sha":"79d1bc9b25cb6a2a42c89a3c3124a08f5a61c532","bytes":23039,"sha256":"e08af065a7b2a190d10c230066dd225a17192738b2464529985063a7443ad475"},"workflow_candidate":{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/workflow-candidate.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"mandatory_bare_IO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"}};
// Complete genuine PS publication and initial queued metadata are SOURCE-bound below.
// These historical parsed values are not original API serializations or execution results.
// The binding grants no original-call permission; root must separately review and reserve any capture/read/save.
const ACTIVATION_AUTHORITY={"target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51988009880,"run_attempt":1,"job_id":160739479268,"head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","capture_prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"spec":{"run":51988009880,"job":160739479268,"head":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"activation":{"commit":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","parent":"a9ed57d49e559b6321a42769a5bdc8478bacfb88","tree":"f0dd73a452c59b6984117b66abc413751d60caa5","workflow":{"path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"}},"initial_observation":{"pin":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/root-initial-metadata-observation.json","blob_sha":"f96b6c50f8b4de1d84a4b16fed9257ddaa101ce0","bytes":20639,"sha256":"6e58ec3740c565eeabff023a147a36a0aa138882b52f13ce7b80e80ea44b168a"},"complete_value":{"schema":"heptatorch.ps-scope-local-identity.initial-metadata-observation.v1","target":{"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","run_id":51988009880,"run_attempt":1,"job_id":160739479268,"head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","capture_prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"spec":{"run":51988009880,"job":160739479268,"head":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","workflow_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","job_name":"ps-scope-identity-finite","prefix":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/actual-run51988009880-job160739479268/capture/6739684e8f90adfd4c7dd83de86f6dbb01e326b6/160739479268/"},"activation":{"commit":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","parent":"a9ed57d49e559b6321a42769a5bdc8478bacfb88","tree":"f0dd73a452c59b6984117b66abc413751d60caa5","files":74,"branch":"hia/continuation-20261215","changed_tree_nodes":39,"fresh_ref_confirmed":true,"all_complete_paths_verified":true,"original_calls":0,"canonical_PS_finite_activation":true,"canonical_production_activation":false},"activation_release":{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/root-activation-release.json","blob_sha":"7274262fc8991e7a47f39b896f47588f04c7c895","bytes":11333,"sha256":"0750538cccf4c9560e280c497addd0ef361d5a4a32dc8cc8ec54c1ef689f620e"},"workflow":{"path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"},"run":{"id":51988009880,"name":"HIA PureShrink scope identity reuse five finite SOURCE tests","node_id":"WFR_kwLOVvZx0M8AAAAMGroTmA","head_branch":"hia/continuation-20261215","head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","display_title":"perf(source): publish cold cascade and activate scoped identity fixtures","run_number":1,"event":"push","status":"queued","conclusion":null,"workflow_id":469457197,"check_suite_id":140541718032,"check_suite_node_id":"CS_kwDOVvZx0M8AAAAguPBuEA","url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880","html_url":"https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880","pull_requests":[],"created_at":"2026-12-26T18:12:59Z","updated_at":"2026-12-26T18:12:59Z","actor":{"login":"ProfHepta","id":102159240,"node_id":"U_kgDOBhbTiA","avatar_url":"https://avatars.githubusercontent.com/u/102159240?v=4","gravatar_id":"","url":"https://api.github.com/users/ProfHepta","html_url":"https://github.com/ProfHepta","followers_url":"https://api.github.com/users/ProfHepta/followers","following_url":"https://api.github.com/users/ProfHepta/following{/other_user}","gists_url":"https://api.github.com/users/ProfHepta/gists{/gist_id}","starred_url":"https://api.github.com/users/ProfHepta/starred{/owner}{/repo}","subscriptions_url":"https://api.github.com/users/ProfHepta/subscriptions","organizations_url":"https://api.github.com/users/ProfHepta/orgs","repos_url":"https://api.github.com/users/ProfHepta/repos","events_url":"https://api.github.com/users/ProfHepta/events{/privacy}","received_events_url":"https://api.github.com/users/ProfHepta/received_events","type":"User","user_view_type":"public","site_admin":false},"run_attempt":1,"referenced_workflows":[],"run_started_at":"2026-12-26T18:12:59Z","triggering_actor":{"login":"ProfHepta","id":102159240,"node_id":"U_kgDOBhbTiA","avatar_url":"https://avatars.githubusercontent.com/u/102159240?v=4","gravatar_id":"","url":"https://api.github.com/users/ProfHepta","html_url":"https://github.com/ProfHepta","followers_url":"https://api.github.com/users/ProfHepta/followers","following_url":"https://api.github.com/users/ProfHepta/following{/other_user}","gists_url":"https://api.github.com/users/ProfHepta/gists{/gist_id}","starred_url":"https://api.github.com/users/ProfHepta/starred{/owner}{/repo}","subscriptions_url":"https://api.github.com/users/ProfHepta/subscriptions","organizations_url":"https://api.github.com/users/ProfHepta/orgs","repos_url":"https://api.github.com/users/ProfHepta/repos","events_url":"https://api.github.com/users/ProfHepta/events{/privacy}","received_events_url":"https://api.github.com/users/ProfHepta/received_events","type":"User","user_view_type":"public","site_admin":false},"jobs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/jobs","logs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/logs","check_suite_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/check-suites/140541718032","artifacts_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/artifacts","cancel_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/cancel","rerun_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/rerun","previous_attempt_url":null,"workflow_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/workflows/469457197","head_commit":{"id":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","tree_id":"f0dd73a452c59b6984117b66abc413751d60caa5","message":"perf(source): publish cold cascade and activate scoped identity fixtures","timestamp":"2026-12-26T18:12:27Z","author":{"name":"Qian QI","email":"102159240+ProfHepta@users.noreply.github.com"},"committer":{"name":"Qian QI","email":"102159240+ProfHepta@users.noreply.github.com"}},"repository":{"id":1458991568,"node_id":"R_kgDOVvZx0A","name":"HeptaTorch","full_name":"TrillionniumFoundation/HeptaTorch","private":false,"owner":{"login":"TrillionniumFoundation","id":262513357,"node_id":"O_kgDOD6WizQ","avatar_url":"https://avatars.githubusercontent.com/u/262513357?v=4","gravatar_id":"","url":"https://api.github.com/users/TrillionniumFoundation","html_url":"https://github.com/TrillionniumFoundation","followers_url":"https://api.github.com/users/TrillionniumFoundation/followers","following_url":"https://api.github.com/users/TrillionniumFoundation/following{/other_user}","gists_url":"https://api.github.com/users/TrillionniumFoundation/gists{/gist_id}","starred_url":"https://api.github.com/users/TrillionniumFoundation/starred{/owner}{/repo}","subscriptions_url":"https://api.github.com/users/TrillionniumFoundation/subscriptions","organizations_url":"https://api.github.com/users/TrillionniumFoundation/orgs","repos_url":"https://api.github.com/users/TrillionniumFoundation/repos","events_url":"https://api.github.com/users/TrillionniumFoundation/events{/privacy}","received_events_url":"https://api.github.com/users/TrillionniumFoundation/received_events","type":"Organization","user_view_type":"public","site_admin":false},"html_url":"https://github.com/TrillionniumFoundation/HeptaTorch","description":null,"fork":false,"url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch","forks_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/forks","keys_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/keys{/key_id}","collaborators_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/collaborators{/collaborator}","teams_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/teams","hooks_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/hooks","issue_events_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues/events{/number}","events_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/events","assignees_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/assignees{/user}","branches_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/branches{/branch}","tags_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/tags","blobs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs{/sha}","git_tags_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/tags{/sha}","git_refs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/refs{/sha}","trees_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees{/sha}","statuses_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/statuses/{sha}","languages_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/languages","stargazers_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/stargazers","contributors_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/contributors","subscribers_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/subscribers","subscription_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/subscription","commits_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/commits{/sha}","git_commits_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits{/sha}","comments_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/comments{/number}","issue_comment_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues/comments{/number}","contents_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/contents/{+path}","compare_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/compare/{base}...{head}","merges_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/merges","archive_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/{archive_format}{/ref}","downloads_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/downloads","issues_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues{/number}","pulls_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/pulls{/number}","milestones_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/milestones{/number}","notifications_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/notifications{?since,all,participating}","labels_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/labels{/name}","releases_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/releases{/id}","deployments_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/deployments"},"head_repository":{"id":1458991568,"node_id":"R_kgDOVvZx0A","name":"HeptaTorch","full_name":"TrillionniumFoundation/HeptaTorch","private":false,"owner":{"login":"TrillionniumFoundation","id":262513357,"node_id":"O_kgDOD6WizQ","avatar_url":"https://avatars.githubusercontent.com/u/262513357?v=4","gravatar_id":"","url":"https://api.github.com/users/TrillionniumFoundation","html_url":"https://github.com/TrillionniumFoundation","followers_url":"https://api.github.com/users/TrillionniumFoundation/followers","following_url":"https://api.github.com/users/TrillionniumFoundation/following{/other_user}","gists_url":"https://api.github.com/users/TrillionniumFoundation/gists{/gist_id}","starred_url":"https://api.github.com/users/TrillionniumFoundation/starred{/owner}{/repo}","subscriptions_url":"https://api.github.com/users/TrillionniumFoundation/subscriptions","organizations_url":"https://api.github.com/users/TrillionniumFoundation/orgs","repos_url":"https://api.github.com/users/TrillionniumFoundation/repos","events_url":"https://api.github.com/users/TrillionniumFoundation/events{/privacy}","received_events_url":"https://api.github.com/users/TrillionniumFoundation/received_events","type":"Organization","user_view_type":"public","site_admin":false},"html_url":"https://github.com/TrillionniumFoundation/HeptaTorch","description":null,"fork":false,"url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch","forks_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/forks","keys_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/keys{/key_id}","collaborators_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/collaborators{/collaborator}","teams_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/teams","hooks_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/hooks","issue_events_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues/events{/number}","events_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/events","assignees_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/assignees{/user}","branches_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/branches{/branch}","tags_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/tags","blobs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs{/sha}","git_tags_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/tags{/sha}","git_refs_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/refs{/sha}","trees_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees{/sha}","statuses_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/statuses/{sha}","languages_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/languages","stargazers_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/stargazers","contributors_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/contributors","subscribers_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/subscribers","subscription_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/subscription","commits_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/commits{/sha}","git_commits_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits{/sha}","comments_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/comments{/number}","issue_comment_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues/comments{/number}","contents_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/contents/{+path}","compare_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/compare/{base}...{head}","merges_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/merges","archive_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/{archive_format}{/ref}","downloads_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/downloads","issues_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/issues{/number}","pulls_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/pulls{/number}","milestones_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/milestones{/number}","notifications_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/notifications{?since,all,participating}","labels_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/labels{/name}","releases_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/releases{/id}","deployments_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/deployments"}},"jobs":{"total_count":1,"jobs":[{"id":160739479268,"run_id":51988009880,"workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","head_branch":"hia/continuation-20261215","run_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880","run_attempt":1,"node_id":"CR_kwDOVvZx0M8AAAAlbNHO5A","head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/jobs/160739479268","html_url":"https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/job/160739479268","status":"queued","conclusion":null,"created_at":"2026-12-26T18:12:59Z","started_at":"2026-12-26T18:12:59Z","completed_at":null,"name":"ps-scope-identity-finite","steps":[],"check_run_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/check-runs/160739479268","labels":["ubuntu-24.04"],"runner_id":null,"runner_name":null,"runner_group_id":null,"runner_group_name":null}]},"selected_job":{"id":160739479268,"run_id":51988009880,"workflow_name":"HIA PureShrink scope identity reuse five finite SOURCE tests","head_branch":"hia/continuation-20261215","run_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880","run_attempt":1,"node_id":"CR_kwDOVvZx0M8AAAAlbNHO5A","head_sha":"6739684e8f90adfd4c7dd83de86f6dbb01e326b6","url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/jobs/160739479268","html_url":"https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51988009880/job/160739479268","status":"queued","conclusion":null,"created_at":"2026-12-26T18:12:59Z","started_at":"2026-12-26T18:12:59Z","completed_at":null,"name":"ps-scope-identity-finite","steps":[],"check_run_url":"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/check-runs/160739479268","labels":["ubuntu-24.04"],"runner_id":null,"runner_name":null,"runner_group_id":null,"runner_group_name":null},"metadata_endpoints":["/actions/runs/51988009880","/actions/runs/51988009880/jobs?filter=latest&per_page=100"],"parsed_API_metadata_complete":true,"raw_original_API_bytes_reconstructed":false,"observed_run_status":"queued","observed_job_status":"queued","original_log_GETs":0,"entry_calls":0,"actual_finite_result":null,"native_qualification":false,"numerical_qualification":false,"formal_acceptance":"HOLD0/17"}},"canonical_release":{"pin":{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/root-activation-release.json","blob_sha":"7274262fc8991e7a47f39b896f47588f04c7c895","bytes":11333,"sha256":"0750538cccf4c9560e280c497addd0ef361d5a4a32dc8cc8ec54c1ef689f620e"},"complete_value":{"schema":"heptatorch.ps-scope-local-identity.root-canonical-activation-release.v1","status":"APPROVE_EXACT_REVIEWED_FIVE_FINITE_WORKFLOW_CANONICAL_ACTIVATION","branch":"hia/continuation-20261215","head_before_activation":"a9ed57d49e559b6321a42769a5bdc8478bacfb88","canonical_before":null,"canonical_candidate":{"path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"},"complete_SOURCE":[{"path":"continuation/main64_source_scope_identity_reuse_v1/pure_shrink_apply_source.py","blob_sha":"6af29bc75f9e203101947dcdb503f0d56f24beba","bytes":42095,"sha256":"403aebc0529a9ed4a4a21cfa32de5341ed4ed9fb7fae55bf3247fc663177eece"},{"path":"continuation/main64_source_scope_identity_reuse_v1/complete-source-derivation.json","blob_sha":"fd5573274a36fd35b68a8b124dd4f265ae9c1103","bytes":95509,"sha256":"b79cb95488d45bdcd2632d69a9adfde2014575a565ed700c0be015ec6493abd7"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/test_scope_records.py","blob_sha":"79d1bc9b25cb6a2a42c89a3c3124a08f5a61c532","bytes":23039,"sha256":"e08af065a7b2a190d10c230066dd225a17192738b2464529985063a7443ad475"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/input.json","blob_sha":"34b7b6e555d8a7ccd35e10c519f147fece0dff9f","bytes":3700,"sha256":"1631f5b63dd1a5d9a81ef0370079ee752b1ee34989f952d331170267eb82a592"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/runtime-roster.json","blob_sha":"ce205d9cae896bc4aa1de9973d1353a1237a7b1d","bytes":3180,"sha256":"9aafcf98e1b551e94d5342adbabda9651193512fa74e1290c00ee9fe85591052"},{"path":"continuation/main64_source_scope_identity_reuse_v1/HANDOFF.json","blob_sha":"d6b1bb513affb0d41e94ef293d988abd36be9a2b","bytes":17315,"sha256":"1db623204eea6dfb68e0ced5d5a5a2c4e4d02446948ad3a2ed5a321e4b5238d3"},{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/workflow-candidate.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"},{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/complete-workflow-derivation.json","blob_sha":"8ecf030e6c5ec5fc70f6d8dd88abab26f64d2f30","bytes":84458,"sha256":"1c217252287f3f7b163d3a3d78b9797f6cc4d84c1daf9887c2f1e9d4325b02c0"}],"root_review":{"path":"continuation/main64_source_scope_identity_reuse_v1/root-complete-source-and-workflow-review.json","blob_sha":"f678aa286db63db7bc45b03be581df786e3034c5","bytes":26033,"sha256":"f60fa1d93a5847d0b96069ef8d28fe3bfd3c7624de423625b8b99a6cf5b595a9"},"root_relationships":107,"independent_peer":{"path":"continuation/main64_source_scope_identity_reuse_v1/peer-native-activation-complete-source-and-workflow-review.json","blob_sha":"761bf464017d85e3b6c60ea1a96ad51ca39510ec","bytes":51568,"sha256":"097d3230c202cd6d0bf93924888edcfc1ebdc495c8f1c5fffcaae6715988cc7e"},"peer_relationships":165,"path_lease":{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/root-preactivation-path-lease.json","blob_sha":"2aba6fc0cc3d1f2e139bd4f56f71ff65b2d8d0a1","bytes":9408,"sha256":"8c3f088b4b64c8aaf8047050ee76c158abb8c5933939716e48c6b2f29c02dabf"},"complete_checkout":{"canonical_path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","current_path_count":8,"current_paths":[".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","continuation/main64_source_scope_identity_reuse_v1/complete-source-derivation.json","continuation/main64_source_scope_identity_reuse_v1/finite-tests/input.json","continuation/main64_source_scope_identity_reuse_v1/finite-tests/runtime-roster.json","continuation/main64_source_scope_identity_reuse_v1/finite-tests/test_scope_records.py","continuation/main64_source_scope_identity_reuse_v1/pure_shrink_apply_source.py","continuation/main_f32_actual_source_recovery_v1/recover_source.py","continuation/main_f32_current86_pure_shrink_v1/apply_source.py"],"required_complete_pins":[{"path":"continuation/main64_source_scope_identity_reuse_v1/complete-source-derivation.json","blob_sha":"fd5573274a36fd35b68a8b124dd4f265ae9c1103","bytes":95509,"sha256":"b79cb95488d45bdcd2632d69a9adfde2014575a565ed700c0be015ec6493abd7"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/input.json","blob_sha":"34b7b6e555d8a7ccd35e10c519f147fece0dff9f","bytes":3700,"sha256":"1631f5b63dd1a5d9a81ef0370079ee752b1ee34989f952d331170267eb82a592"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/runtime-roster.json","blob_sha":"ce205d9cae896bc4aa1de9973d1353a1237a7b1d","bytes":3180,"sha256":"9aafcf98e1b551e94d5342adbabda9651193512fa74e1290c00ee9fe85591052"},{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/test_scope_records.py","blob_sha":"79d1bc9b25cb6a2a42c89a3c3124a08f5a61c532","bytes":23039,"sha256":"e08af065a7b2a190d10c230066dd225a17192738b2464529985063a7443ad475"},{"path":"continuation/main64_source_scope_identity_reuse_v1/pure_shrink_apply_source.py","blob_sha":"6af29bc75f9e203101947dcdb503f0d56f24beba","bytes":42095,"sha256":"403aebc0529a9ed4a4a21cfa32de5341ed4ed9fb7fae55bf3247fc663177eece"},{"path":"continuation/main_f32_actual_source_recovery_v1/recover_source.py","blob_sha":"9586e813dbbbb8dab01b81f3dc2d668d5bc58ad5","bytes":20724,"sha256":"a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"},{"path":"continuation/main_f32_current86_pure_shrink_v1/apply_source.py","blob_sha":"1110a4c6e16eab3b5c9a04fd8f0321432ae4273e","bytes":42033,"sha256":"62c7aede5e7df4124ca2c1796fb46e81a744719f357ce3af5cf596e1d5013a59"}],"current_branch_presence_checked":false,"fresh_ref_lease_required":true},"workflow_contract":{"name":"HIA PureShrink scope identity reuse five finite SOURCE tests","job":"ps-scope-identity-finite","branch":"refs/heads/hia/continuation-20261215","event_candidates":["push","workflow_dispatch"],"checkout_ref":"github.sha","checkout_action_full_sha":"d23441a48e516b6c34aea4fa41551a30e30af803","permissions":{"contents":"read"},"persist_credentials":false,"fetch_depth":1,"sparse_cone_mode":false,"concurrency_cancel_in_progress":false,"runner":"ubuntu-24.04","interpreter":"python3.12","interpreter_flags":["-I","-S","-B"],"required_interpreter_domain":"actual Linux CPython3.12, isolated/no-site/no-bytecode, optimize zero and assertions enabled","budget":{"process_seconds":120,"kill_grace_seconds":10,"job_minutes":6,"result_bytes":2097152},"checkout_step_minutes":3,"test_step_minutes":3,"combined_preflight_test_envelope_seconds":120,"termination_grace_seconds":10,"job_minutes":6,"preflight_complete_fields":11,"raw_stdout_envelope_fields":7,"raw_stdout_envelope_schema":"heptatorch.ps-scope-local-identity.complete-finite-stdout.v1","raw_stdout_artifact":"FINITE.stdout","each_raw_and_envelope_bound_bytes":2097152,"raw_original_stdout_tee_preserved":true,"raw_original_stderr_inherited_to_Actions_console":true,"raw_envelope_before_finite_or_tee_exit_checks":true,"independent_source_pin_reads_preserved":true,"both_finite_and_tee_nonzero_status_propagated":true},"finite_program":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/test_scope_records.py","blob_sha":"79d1bc9b25cb6a2a42c89a3c3124a08f5a61c532","bytes":23039,"sha256":"e08af065a7b2a190d10c230066dd225a17192738b2464529985063a7443ad475"},"finite_input":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/input.json","blob_sha":"34b7b6e555d8a7ccd35e10c519f147fece0dff9f","bytes":3700,"sha256":"1631f5b63dd1a5d9a81ef0370079ee752b1ee34989f952d331170267eb82a592"},"runtime_roster":{"path":"continuation/main64_source_scope_identity_reuse_v1/finite-tests/runtime-roster.json","blob_sha":"ce205d9cae896bc4aa1de9973d1353a1237a7b1d","bytes":3180,"sha256":"9aafcf98e1b551e94d5342adbabda9651193512fa74e1290c00ee9fe85591052"},"exact_methods":["test_complete_single_region_inverse_and_other_functions","test_scope34_complete_values_bytes_and_unchanged_inputs","test_exact_hash_sequence_and_independent_following","test_original_errors_and_order","test_fresh_return_containers_and_repeated_calls"],"complete_result_fields":["schema","status","tests","failures","errors","skipped","expected_failures","unexpected_successes","methods","source_files_verified","full_source_bytes","actual_CPython312","full_verify_hia_calls","production_SOURCE_calls","native_calls","performance_measured","qualification_claimed"],"permitted_execution":"The fixed isolated five-method SOURCE fixture on Linux CPython3.12 -I -S -B under its reviewed 120-second process plus10-second grace and6-minute job. Complete-source reads and compile-only checks precede the selected scope-block fixtures.","before_ref_update_required":"Verify the complete planned Git tree and every changed subtree; preserve expected parent and compare-and-swap the continuation ref once without force. Confirm the returned commit/ref and exact canonical path.","after_activation_required":"Observe a genuine new run/job/head/attempt. Bind a separately reviewed original reader and durable once intent before any original-log GET or combined entry. Metadata success alone grants no finite PASS.","prior_original_targets":"All prior CLOSED targets remain permanently closed and all unused reservations remain separate.","actual_target":null,"actual_finite_result":null,"original_log_GETs":0,"bound_entry_calls":0,"production_canonical_activated":false,"full_verify_hia_execution_claimed":false,"production_SOURCE_execution_claimed":false,"HIA_execution_claimed":false,"native_qualification":false,"numerical_qualification":false,"measured_speedup":false,"SOURCE600_passed":false,"formal_acceptance":"HOLD0/17"}},"released_workflow":{"path":".github/workflows/hia-ps-scope-identity-reuse-finite-tests.yml","blob_sha":"8136b24df6a635e88f4cb57f26adb42124670542","bytes":11548,"sha256":"40a50d446b5c4b670e7f750867942903b1a7526f15ff2e81f4cbaa9435b33ee0"},"root_exact_publication_SOURCE_reviewed":true,"original_invocation_permission":false};
const B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("ps-scope-five-finite-readback: "+m);}
function object(x){return !!x&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(Object.is(a,b))return true;
 if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(v,k){return object(v)&&same(Object.keys(v).sort(),k.slice().sort());}
function id(v){need(object(v)&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"whole three identity");return Object.fromEntries(IDS.map(k=>[k,v[k]]));}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function rawBody(raw,kind,source,extra={}){need(typeof raw==="string","whole UTF8 raw");return {kind,availability:"COMPLETE_VERIFIED_UTF8",identity:H.identity(raw),raw,source,original_body_reencoded:false,...extra};}
async function whole(IO,p,reads,limit=JSON_LIMIT){
 id(p);need(typeof p.path==="string"&&p.bytes<=limit,"physical path and complete read bound; no clipping");
 const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),p),"physical whole UTF8 three identities");
 reads.push({path:p.path,...id(p)});return raw;
}
async function carrier(IO,c,path,limit,reads,J){
 id(c.identity);need(c.identity.bytes<=limit,"whole carrier resource bound");
 if(c.storage==="whole-file"){
  need(keys(c,["identity","storage","pin"])&&c.pin.path===path&&eq(c.pin,c.identity),"original whole-file carrier");
  return await whole(IO,c.pin,reads,limit);
 }
 need(c.storage==="complete-UTF8-parts"&&keys(c,["identity","storage","manifest","parts"])&&Array.isArray(c.parts)&&c.parts.length>0&&c.parts.length<=Math.ceil(limit/400000)+1&&c.manifest.path===path+".complete-manifest.json","complete physical parts");
 const m=J.parseBody(await whole(IO,c.manifest,reads)).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&m.logical_path===path&&eq(m.whole_identity,c.identity)&&same(m.parts,c.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"exact complete manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<c.parts.length;n++){
  const p=c.parts[n];
  need(keys(p,["ordinal","byte_offset","pin"])&&p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000&&p.pin.path===path+".parts/"+String(n).padStart(4,"0")+".txt"&&!seen.has(p.pin.path),"ordered unique full parts");
  seen.add(p.pin.path);chunks.push(await whole(IO,p.pin,reads,400000));offset+=p.pin.bytes;
 }
 const raw=chunks.join("");need(offset===c.identity.bytes&&eq(H.identity(raw),c.identity),"whole forward join");return raw;
}
function scan(raw,J){
 const lines=[],documents=[],errors=[],pythonMethods=[],pythonSummaries=[],pythonOK=[],pythonFAILED=[],exitStatuses=[];
 let cursor=0,offset=0,depth=0,unmatched=0,excluded=0,active=null;
 function abandon(kind,line){
  if(active){errors.push({line:active.first,end_line:line,kind});active=null;}
 }
 function addJSON(line){
  if(active&&line.payload.startsWith("{"))abandon("INCOMPLETE_JSON_BEFORE_NEXT_TOP_LEVEL_OBJECT",line.ordinal-1);
  if(!active){
   if(!line.payload.startsWith("{"))return;
   active={first:line.ordinal,parts:[],bytes:0,stack:[],quoted:false,escaped:false};
  }
  const a=active;
  a.parts.push(line.payload+line.eol);a.bytes+=H.utf8(line.payload+line.eol).length;
  if(a.bytes>JSON_LIMIT){abandon("OVERSIZED_JSON",line.ordinal);return;}
  let ended=false,bad=false;
  for(const ch of line.payload){
   if(a.quoted){
    if(a.escaped)a.escaped=false;
    else if(ch==="\\")a.escaped=true;
    else if(ch==='"')a.quoted=false;
    continue;
   }
   if(ended){if(!/[ \t\r]/.test(ch))bad=true;continue;}
   if(ch==='"')a.quoted=true;
   else if(ch==="{"||ch==="[")a.stack.push(ch);
   else if(ch==="}"||ch==="]"){
    if(a.stack.pop()!==(ch==="}"?"{":"[")){bad=true;break;}
    if(a.stack.length===0)ended=true;
   }
  }
  if(a.quoted){abandon("UNTERMINATED_JSON_STRING_AT_PHYSICAL_LINE",line.ordinal);return;}
  if(bad){abandon("INVALID_JSON_DELIMITERS_OR_TRAILING_BYTES",line.ordinal);return;}
  if(ended){
   const body=a.parts.join("");
   try{const p=J.parseBody(body);documents.push({line:a.first,end_line:line.ordinal,raw:body,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:a.first,end_line:line.ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
   active=null;
  }
 }
 for(const original of raw.match(/[^\n]*\n|[^\n]+$/g)||[]){
  const ordinal=lines.length,start=cursor,startByte=offset;
  cursor+=original.length;offset+=H.utf8(original).length;
  const eol=original.endsWith("\r\n")?"\r\n":original.endsWith("\n")?"\n":"";
  const core=eol?original.slice(0,-eol.length):original;
  const timestamp=/^(?:\ufeff)?\d{4}-\d\d-\d\dT\S+Z /.exec(core);
  const payload=core.slice(timestamp?timestamp[0].length:0),semantic=payload.replace(/\x1b\[[0-9;]*m/g,"");
  const line={ordinal,start_utf16:start,end_utf16:cursor,byte_offset:startByte,bytes:offset-startByte,original,payload,eol};
  lines.push(line);
  if(/^##\[group\]/.test(semantic)){abandon("GROUP_INTERRUPTS_JSON",ordinal);depth++;excluded++;continue;}
  if(/^##\[endgroup\]/.test(semantic)){abandon("GROUP_INTERRUPTS_JSON",ordinal);if(depth)depth--;else unmatched++;excluded++;continue;}
  if(depth){excluded++;continue;}
  const py=/^(test_[A-Za-z0-9_]+) \(__main__\.([A-Za-z0-9_]+)\.(test_[A-Za-z0-9_]+)\) \.\.\. (.*)$/.exec(semantic);
  if(py)pythonMethods.push({name:py[1],class_name:py[2],qualified_name:py[3],suffix:py[4],line:ordinal});
  const summary=/^Ran ([0-9]+) tests? in ([0-9]+(?:\.[0-9]+)?)s$/.exec(semantic);
  if(summary)pythonSummaries.push({tests_lexeme:summary[1],elapsed_seconds_lexeme:summary[2],line:ordinal});
  if(semantic==="OK")pythonOK.push(ordinal);
  if(/^FAILED(?: \(|$)/.test(semantic))pythonFAILED.push(ordinal);
  const status=/^Finite test exit: ([0-9]+); stdout tee exit: ([0-9]+)$/.exec(semantic);
  if(status)exitStatuses.push({finite_exit_lexeme:status[1],tee_exit_lexeme:status[2],line:ordinal});
  // Strip only the timestamp and the physical line terminator. JSON bytes are never ANSI-cleaned or reserialized.
  addJSON(line);
 }
 if(active)abandon("INCOMPLETE_JSON_AT_TERMINAL_END",lines.length-1);
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return{lines,documents,errors,pythonMethods,pythonSummaries,pythonOK,pythonFAILED,exitStatuses,
  open_groups:depth,unmatched_group_ends:unmatched,excluded_echo_lines:excluded};
}
function unique(s,predicate){const all=s.documents.filter(d=>predicate(d.value));return {count:all.length,document:all.length===1?all[0]:null,lines:all.map(x=>x.line)};}
function elapsed(v){return typeof v==="number"&&Number.isFinite(v)&&v>=0&&!Object.is(v,-0);}
  function unbase64(s,expectedBytes){
    need(Number.isSafeInteger(expectedBytes)&&expectedBytes>=0&&expectedBytes<=JSON_LIMIT,"bounded complete report bytes before allocation");
    need(typeof s==="string"&&s.length===4*Math.ceil(expectedBytes/3)&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 syntax");
    const pad=s.endsWith("==")?2:s.endsWith("=")?1:0;
    need(s.length/4*3-pad===expectedBytes,"declared complete report length before allocation");
    const out=new Uint8Array(expectedBytes);let q=0;
    for(let p=0;p<s.length;p+=4){
      const a=B64.indexOf(s[p]),b=B64.indexOf(s[p+1]),c=s[p+2]==="="?0:B64.indexOf(s[p+2]),d=s[p+3]==="="?0:B64.indexOf(s[p+3]);
      need(a>=0&&b>=0&&c>=0&&d>=0,"base64 alphabet");
      if(p+4===s.length){if(pad===2)need((b&15)===0,"zero base64 two-padding bits");if(pad===1)need((c&3)===0,"zero base64 one-padding bits");}
      const n=(a<<18)|(b<<12)|(c<<6)|d;if(q<out.length)out[q++]=(n>>>16)&255;if(q<out.length)out[q++]=(n>>>8)&255;if(q<out.length)out[q++]=n&255;
    }
    need(q===out.length,"base64 output length");return out;
  }
  function decodeUTF8(a){
    const s=[];let p=0;
    while(p<a.length){
      const lead=a[p++];let cp,n,minimum;
      if(lead<128){s.push(String.fromCharCode(lead));continue;}
      if(lead>=0xc2&&lead<=0xdf){cp=lead&31;n=1;minimum=0x80;}
      else if(lead>=0xe0&&lead<=0xef){cp=lead&15;n=2;minimum=0x800;}
      else if(lead>=0xf0&&lead<=0xf4){cp=lead&7;n=3;minimum=0x10000;}
      else throw Error("stopped-source-decode: invalid UTF8 lead");
      need(p+n<=a.length,"UTF8 complete codepoint");
      for(let j=0;j<n;j++){const b=a[p++];need((b&0xc0)===0x80,"UTF8 continuation");cp=(cp<<6)|(b&63);}
      need(cp>=minimum&&cp<=0x10ffff&&!(cp>=0xd800&&cp<=0xdfff),"canonical UTF8 scalar");
      s.push(String.fromCodePoint(cp));
    }
    const raw=s.join(""),round=H.utf8(raw);need(round.length===a.length&&round.every((b,i)=>b===a[i]),"whole UTF8 byte round trip");return raw;
  }
function preflight(v,rosterPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.preflight_fields),schema:v.schema===CONTRACT.schemas.preflight,
  reported_pass:v.status==="PASS_COMPLETE_FIXED_SOURCE_INPUTS",
  source_files:v.source_files_verified===5,input_bytes:v.input_bytes===3700,
  roster_bytes:v.roster_bytes===rosterPin.bytes&&v.roster_bytes===3180,
  runtime_files:v.checkout_runtime_files===6,source_bytes:v.full_source_bytes===223400,
  Python_inventory:v.python_source_inventory===4,all_declared_Python_compiled:v.all_declared_python_compiled===true,
  no_qualification:v.qualification_claimed===false,
  scope:v.scope==="EXACT_SCOPE_RECORDS_BLOCK_AND_COMPLETE_SOURCE_INVERSE_ONLY"
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function finite(v,inputPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.finite_fields),schema:v.schema===CONTRACT.schemas.finite,
  reported_pass:v.status==="PASS_EXACT_SCOPE_RECORDS_FIVE_FINITE_ONLY",count:v.tests===5,names:same(v.methods,CONTRACT.methods),
  source_file_count:v.source_files_verified===5,source_bytes:v.full_source_bytes===223400,
  actual_CPython312:v.actual_CPython312===true,
  all_bad_counters_positive_zero:["failures","errors","skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  full_verify_hia_calls_positive_zero:Object.is(v.full_verify_hia_calls,0),
  production_SOURCE_calls_positive_zero:Object.is(v.production_SOURCE_calls,0),native_calls_positive_zero:Object.is(v.native_calls,0),
  no_performance_measurement:v.performance_measured===false,no_qualification:v.qualification_claimed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function stepState(job,name){
 const matches=job.steps.filter(x=>x.name===name);
 return{name,count:matches.length,records:matches,completed:matches.length===1&&matches[0].status==="completed",
  success:matches.length===1&&matches[0].conclusion==="success"};
}
async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof IO.forCapture==="function"&&typeof IO.stats==="function"&&same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}),"fixed 71a bareIO required; caller must construct it from the whole verified source, not a global body cache");
 const AA=ACTIVATION_AUTHORITY;
 need(keys(AA,["target","spec","activation","initial_observation","canonical_release","released_workflow","root_exact_publication_SOURCE_reviewed","original_invocation_permission"])&&AA.root_exact_publication_SOURCE_reviewed===true&&AA.original_invocation_permission===false,"fixed genuine PS publication and initial metadata SOURCE authority; this binding grants no original-call permission");
 need(keys(AA.initial_observation,["pin","complete_value"])&&keys(AA.canonical_release,["pin","complete_value"])&&object(AA.initial_observation.complete_value)&&object(AA.canonical_release.complete_value),"complete fixed historical initial observation and single-workflow release values, never reconstructed original API bodies");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema===CONTRACT.readback_schema+".input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec&&I.root_metadata_observation&&I.root_activation_release,"UNBOUND SOURCE cannot read an actual capture");
 const T=I.target,S=I.capture_spec;
 need(same(T,AA.target)&&same(S,AA.spec)&&same(AA.initial_observation.pin,I.root_metadata_observation)&&same(AA.canonical_release.pin,I.root_activation_release),"exact future SOURCE-bound target/spec and two whole authority pins");
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===CONTRACT.workflow_path&&T.job_name===CONTRACT.job_name&&T.workflow_name===CONTRACT.workflow_name,"exact separately registered finite target");
 const actualRoot=CONTRACT.source_root+"actual-run"+T.run_id+"-job"+T.job_id+"/";
 need(T.capture_prefix===actualRoot+"capture/"+T.head_sha+"/"+T.job_id+"/"&&I.persistence_prefix===actualRoot+"root-finite-readback-v1/","fresh target-specific capture and preservation roots");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(same(I.contract,CONTRACT)&&same(I.source_candidate_input,SOURCES.finite_input)&&same(I.source_runtime_roster,SOURCES.runtime_roster)&&same(I.finite_tests,SOURCES.finite_test)&&same(I.workflow_source,SOURCES.workflow_candidate)&&same(I.capture_helper_source,SOURCES.capture_helper)&&same(I.mandatory_bare_IO,SOURCES.mandatory_bare_IO)&&same(I.strict_json_codec,CODEC)&&same(I.root_activation_release,AA.canonical_release.pin),"fixed complete finite source and output contracts");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.physical_part_bytes===400000,"unchanged body and physical part limits");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 need(same(J.parseBody(inputRaw).value,I),"complete strict bound input, no duplicate or reserved keys");
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema===CONTRACT.readback_schema+".registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&same(R.activation,AA.activation)&&R.activation.commit===T.head_sha&&/^[a-f0-9]{40}$/.test(R.activation.tree)&&same(R.source_input,I.source_candidate_input)&&same(R.finite_test_program,I.finite_tests)&&same(R.source_runtime_roster,I.source_runtime_roster)&&same(R.step_contract,CONTRACT.steps)&&same(R.result_contract,CONTRACT)&&same(R.root_metadata_observation,I.root_metadata_observation)&&same(R.root_activation_release,I.root_activation_release)&&R.both_run_and_job_completed_required===true&&R.independent_process_receipt_not_emitted===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.production_SOURCE_and_native_result_claimed===false&&R.registration_is_execution_evidence===false&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable registration, exact finite authorities and once-only bounds");
 const observationRaw=await whole(IO,I.root_metadata_observation,reads),op=J.parseBody(observationRaw),O=op.value;
 const releaseRaw=await whole(IO,I.root_activation_release,reads),lp=J.parseBody(releaseRaw),L=lp.value;
 const observedJobs=Array.isArray(O.jobs?.jobs)?O.jobs.jobs:[],selectedObservedJobs=observedJobs.filter(x=>x.id===T.job_id);
 need(op.unsafe_integer_lexemes.length===0&&keys(O,["schema","target","spec","activation","activation_release","workflow","run","jobs","selected_job","metadata_endpoints","parsed_API_metadata_complete","raw_original_API_bytes_reconstructed","observed_run_status","observed_job_status","original_log_GETs","entry_calls","actual_finite_result","native_qualification","numerical_qualification","formal_acceptance"])&&same(O,AA.initial_observation.complete_value)&&O.schema==="heptatorch.ps-scope-local-identity.initial-metadata-observation.v1"&&same(O.target,T)&&same(O.spec,S)&&same(O.activation_release,I.root_activation_release)&&same(R.observed_run_metadata,O.run)&&same(R.observed_jobs_metadata,O.jobs)&&selectedObservedJobs.length===1&&same(O.selected_job,selectedObservedJobs[0])&&same(R.observed_selected_job,selectedObservedJobs[0]),"whole initial observation and unique job projection from complete jobs, never an independent job response");
 need(O.run.id===T.run_id&&O.run.head_sha===T.head_sha&&O.run.path===T.workflow_path&&O.run.name===T.workflow_name&&O.run.event==="push"&&O.run.head_branch===T.ref.slice("refs/heads/".length)&&O.run.run_attempt===T.run_attempt&&selectedObservedJobs[0].run_id===T.run_id&&selectedObservedJobs[0].head_sha===T.head_sha&&selectedObservedJobs[0].run_attempt===T.run_attempt&&selectedObservedJobs[0].name===T.job_name&&selectedObservedJobs[0].workflow_name===T.workflow_name&&O.activation.commit===T.head_sha&&O.activation.tree===R.activation.tree&&O.run.head_commit.id===T.head_sha&&O.run.head_commit.tree_id===R.activation.tree,"exact real run/job/head/attempt/workflow and publication tree");
 need(keys(O.workflow,["path","blob_sha","bytes","sha256"])&&same(O.workflow,I.workflow)&&O.parsed_API_metadata_complete===true&&O.raw_original_API_bytes_reconstructed===false&&O.observed_run_status===O.run.status&&O.observed_job_status===O.selected_job.status&&Object.is(O.original_log_GETs,0)&&Object.is(O.entry_calls,0)&&O.actual_finite_result===null&&O.native_qualification===false&&O.numerical_qualification===false&&O.formal_acceptance==="HOLD0/17","real flat canonical pin and complete initial queued metadata only; historical counters and metadata never transfer a finite result");
 need(lp.unsafe_integer_lexemes.length===0&&same(L,AA.canonical_release.complete_value)&&L.schema==="heptatorch.ps-scope-local-identity.root-canonical-activation-release.v1"&&L.status==="APPROVE_EXACT_REVIEWED_FIVE_FINITE_WORKFLOW_CANONICAL_ACTIVATION"&&L.branch===T.ref.slice("refs/heads/".length)&&L.head_before_activation===O.activation.parent&&L.canonical_before===null&&R.root_activation_release_whole_pin_reviewed_by_root===true,"complete exact real single-workflow approval and publication parent; no fabricated repository/base_tree/workflows projection");
 const released=AA.released_workflow;
 need(keys(released,["path","blob_sha","bytes","sha256"])&&same(released,O.workflow)&&same(released,I.workflow)&&same(L.canonical_candidate,released)&&same(L.finite_program,I.finite_tests)&&same(L.finite_input,I.source_candidate_input)&&same(L.runtime_roster,I.source_runtime_roster)&&same(L.exact_methods,CONTRACT.methods)&&same(L.complete_result_fields,CONTRACT.finite_fields)&&Array.isArray(L.complete_SOURCE)&&L.complete_SOURCE.length===8&&L.complete_SOURCE.filter(p=>same(p,I.workflow_source)).length===1&&L.workflow_contract.name===T.workflow_name&&L.workflow_contract.job===T.job_name&&L.workflow_contract.branch===T.ref&&L.workflow_contract.preflight_complete_fields===11&&L.workflow_contract.raw_stdout_envelope_fields===7&&L.workflow_contract.raw_stdout_envelope_schema===CONTRACT.schemas.stdout,"actual canonical/test/input/roster and five-method/17-field approval from top-level release fields");
 need(same(L.root_review,{"path":"continuation/main64_source_scope_identity_reuse_v1/root-complete-source-and-workflow-review.json","blob_sha":"f678aa286db63db7bc45b03be581df786e3034c5","bytes":26033,"sha256":"f60fa1d93a5847d0b96069ef8d28fe3bfd3c7624de423625b8b99a6cf5b595a9"})&&L.root_relationships===107&&same(L.independent_peer,{"path":"continuation/main64_source_scope_identity_reuse_v1/peer-native-activation-complete-source-and-workflow-review.json","blob_sha":"761bf464017d85e3b6c60ea1a96ad51ca39510ec","bytes":51568,"sha256":"097d3230c202cd6d0bf93924888edcfc1ebdc495c8f1c5fffcaae6715988cc7e"})&&L.peer_relationships===165&&same(L.path_lease,{"path":"continuation/main64_source_scope_identity_reuse_v1/workflow-v1/root-preactivation-path-lease.json","blob_sha":"2aba6fc0cc3d1f2e139bd4f56f71ff65b2d8d0a1","bytes":9408,"sha256":"8c3f088b4b64c8aaf8047050ee76c158abb8c5933939716e48c6b2f29c02dabf"}),"fixed real107 root and165 independent SOURCE review references and original path-lease reference; no new peer or actual qualification is inferred");
 need(keys(L.complete_checkout,["canonical_path","current_path_count","current_paths","required_complete_pins","current_branch_presence_checked","fresh_ref_lease_required"])&&L.complete_checkout.canonical_path===T.workflow_path&&L.complete_checkout.current_path_count===8&&L.complete_checkout.current_paths.length===8&&L.complete_checkout.required_complete_pins.length===7&&L.complete_checkout.current_branch_presence_checked===false&&L.complete_checkout.fresh_ref_lease_required===true&&same(L.workflow_contract.budget,{process_seconds:120,kill_grace_seconds:10,job_minutes:6,result_bytes:JSON_LIMIT})&&L.workflow_contract.checkout_action_full_sha==="d23441a48e516b6c34aea4fa41551a30e30af803"&&L.workflow_contract.checkout_ref==="github.sha"&&same(L.workflow_contract.permissions,{contents:"read"})&&L.workflow_contract.persist_credentials===false&&L.workflow_contract.fetch_depth===1&&L.workflow_contract.sparse_cone_mode===false&&L.workflow_contract.runner==="ubuntu-24.04"&&L.workflow_contract.interpreter==="python3.12"&&same(L.workflow_contract.interpreter_flags,["-I","-S","-B"])&&L.workflow_contract.combined_preflight_test_envelope_seconds===120&&L.workflow_contract.termination_grace_seconds===10&&L.workflow_contract.job_minutes===6&&L.workflow_contract.each_raw_and_envelope_bound_bytes===JSON_LIMIT&&L.workflow_contract.raw_original_stdout_tee_preserved===true&&L.workflow_contract.raw_original_stderr_inherited_to_Actions_console===true&&L.workflow_contract.raw_envelope_before_finite_or_tee_exit_checks===true&&L.workflow_contract.independent_source_pin_reads_preserved===true&&L.workflow_contract.both_finite_and_tee_nonzero_status_propagated===true,"exact real checkout and original isolated120+10s/6min/individual2MiB stream contract; preactivation lease fields remain historical");
 need(L.actual_target===null&&L.actual_finite_result===null&&Object.is(L.original_log_GETs,0)&&Object.is(L.bound_entry_calls,0)&&L.production_canonical_activated===false&&L.full_verify_hia_execution_claimed===false&&L.production_SOURCE_execution_claimed===false&&L.HIA_execution_claimed===false&&L.native_qualification===false&&L.numerical_qualification===false&&L.measured_speedup===false&&L.SOURCE600_passed===false&&L.formal_acceptance==="HOLD0/17"&&L.prior_original_targets==="All prior CLOSED targets remain permanently closed and all unused reservations remain separate.","original real release remains SOURCE-only; new metadata, a separately reviewed caller and external durable once reservation remain mandatory");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 const rosterRaw=await whole(IO,I.source_runtime_roster,reads),rrp=J.parseBody(rosterRaw),X=rrp.value;
 const finiteLimits={process_seconds:120,kill_grace_seconds:10,job_minutes:6,result_bytes:JSON_LIMIT};
 need(sp.unsafe_integer_lexemes.length===0&&rrp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.ps-scope-local-identity.finite-input.v1"&&X.schema==="heptatorch.ps-scope-local-identity.runtime-roster.v1"&&same(A.program,I.finite_tests)&&same(X.program,I.finite_tests)&&same(X.input,I.source_candidate_input)&&same(A.methods,CONTRACT.methods)&&same(X.methods,CONTRACT.methods)&&A.profile==="PURE_SHRINK_SCOPE_RECORDS_FIVE_FINITE_ONLY"&&A.scope==="EXACT_SCOPE_RECORDS_BLOCK_AND_COMPLETE_SOURCE_INVERSE_ONLY"&&X.scope===A.scope&&same(A.budget,finiteLimits)&&same(X.budget,finiteLimits),"whole fixed five-fixture input, roster, method population and shared original budget");
 const byPath=new Map();
 for(const pin of [...Object.values(A.sources),A.program]){id(pin);need(typeof pin.path==="string"&&(!byPath.has(pin.path)||same(pin,byPath.get(pin.path))),"exact source alias identity");byPath.set(pin.path,pin);}
 const ordered=[...byPath.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 const declared=ordered.concat([I.source_candidate_input]).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(Array.isArray(A.files)&&same(A.files,ordered)&&A.file_count===5&&A.source_bytes===223400&&A.python_files===4&&A.files.length===5&&A.files.reduce((n,p)=>n+p.bytes,0)===223400&&A.files.filter(p=>p.path.endsWith(".py")).length===4&&A.files.filter(p=>p.path.endsWith(".js")).length===0&&A.files.filter(p=>p.path===I.finite_tests.path).length===1&&!byPath.has(I.source_candidate_input.path)&&!byPath.has(I.source_runtime_roster.path),"complete sorted five SOURCE authorities including fixed test, distinct input and roster");
 need(same(X.files,declared)&&X.file_count===6&&X.python_count===4&&X.full_file_bytes===227100&&X.files.reduce((n,p)=>n+p.bytes,0)===227100&&same(A.qualification,{full_verify_hia_executed:false,production_SOURCE_executed:false,native_executed:false,performance_measured:false,actual_600_second_fit:false}),"six-file runtime closure and exact finite-only coverage; no full verify_hia or production SOURCE execution is inferred");
 const checkoutPins=X.files.concat([I.source_runtime_roster]).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(same(L.complete_checkout.required_complete_pins,checkoutPins)&&same(L.complete_checkout.current_paths,[I.workflow.path,...checkoutPins.map(p=>p.path)].sort())&&L.complete_checkout.current_path_count===checkoutPins.length+1,"all seven exact input/roster/runtime checkout pins and canonical agree with the actual release; no descriptor omitted or substituted");
 const fixedBodies={
  fixed_readback_input:rawBody(inputRaw,"FIXED_READER_INPUT_UTF8",inputPin,{execution_output_observed:false}),
  fixed_strict_json_codec:rawBody(codecRaw,"FIXED_READER_SOURCE_UTF8",CODEC,{execution_output_observed:false}),
  fixed_runtime_roster:rawBody(rosterRaw,"FIXED_SOURCE_AUTHORITY_UTF8",I.source_runtime_roster,{execution_output_observed:false}),
  fixed_root_metadata_observation:rawBody(observationRaw,"FIXED_PARSED_METADATA_OBSERVATION_UTF8",I.root_metadata_observation,{execution_output_observed:false,original_API_response_serialization_claimed:false}),
  fixed_root_activation_release:rawBody(releaseRaw,"FIXED_ACTIVATION_RELEASE_UTF8",I.root_activation_release,{execution_output_observed:false})
 };
 for(const [role,pin]of [["fixed_reader_program",I.program],["fixed_saver_program",I.saver],["fixed_capture_helper_source",I.capture_helper_source],["fixed_mandatory_bare_IO",I.mandatory_bare_IO]]){
  fixedBodies[role]=rawBody(await whole(IO,pin,reads),"FIXED_READER_SOURCE_UTF8",pin,{execution_output_observed:false});
 }
 const runtimeRaw=new Map();
 for(let ordinal=0;ordinal<X.files.length;ordinal++){
  const pin=X.files[ordinal],body=pin.path===I.source_candidate_input.path?sourceRaw:await whole(IO,pin,reads);
  need(eq(H.identity(body),pin),"whole declared runtime source before source-contract inspection");
  runtimeRaw.set(pin.path,body);
  fixedBodies["fixed_runtime_source_"+String(ordinal).padStart(4,"0")]=rawBody(body,"FIXED_SOURCE_AUTHORITY_UTF8",pin,{execution_output_observed:false});
 }
 const pythonRaw=runtimeRaw.get(I.finite_tests.path);
 const pythonNames=[...pythonRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 need(same(pythonNames,CONTRACT.methods)&&pythonRaw.includes("class ScopeIdentityFinite(unittest.TestCase):")&&pythonRaw.includes("unittest.TestSuite(ScopeIdentityFinite(name) for name in METHODS)")&&pythonRaw.includes("result.testsRun == len(METHODS) == 5")&&pythonRaw.includes("return 0 if complete else 1")&&pythonRaw.includes("raise SystemExit(main())")&&pythonRaw.includes(CONTRACT.schemas.finite),"whole actual five-method class, explicit suite order and nonzero failure exit");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete fixed candidate");
 fixedBodies.fixed_canonical_workflow=rawBody(workflowRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow,{execution_output_observed:false});
 fixedBodies.fixed_workflow_candidate=rawBody(candidateRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow_source,{execution_output_observed:false});
 for(const [name,pin]of [["INPUT",I.source_candidate_input],["PROGRAM",I.finite_tests],["ROSTER",I.source_runtime_roster]]){
  const row=workflowRaw.split("\n").filter(x=>x.startsWith("          "+name+" = "));
  need(row.length===1&&same(J.parseBody(row[0].slice(("          "+name+" = ").length)).value,pin),"whole fixed workflow input/program/roster literal");
 }
 need(CONTRACT.steps.preflight===CONTRACT.steps.finite&&workflowRaw.split("      - name: "+CONTRACT.steps.finite+"\n").length===2&&workflowRaw.includes("timeout --signal=TERM --kill-after=10s 120s bash --noprofile --norc -euo pipefail")&&workflowRaw.includes("    timeout-minutes: 6")&&workflowRaw.includes(CONTRACT.schemas.preflight)&&workflowRaw.includes(CONTRACT.schemas.stdout)&&workflowRaw.includes("PASS_COMPLETE_FIXED_SOURCE_INPUTS")&&workflowRaw.includes("raw = whole(pin)")&&workflowRaw.includes("assert compiled == 4")&&!workflowRaw.includes("continue-on-error"),"one exact shared preflight/finite/envelope execution step, original source compile census and120+10s/6min");
 need(workflowRaw.includes('finite_statuses=( "${PIPESTATUS[@]}" )')&&workflowRaw.includes('base64=base64.b64encode(raw).decode(\'ascii\')')&&workflowRaw.includes('assert 0 <= before.st_size <= 2097152')&&workflowRaw.includes("assert len(encoded.encode('utf-8')) <= 2097152")&&workflowRaw.includes('exit "${finite_statuses[0]}"')&&workflowRaw.includes('exit "${finite_statuses[1]}"')&&workflowRaw.includes(I.source_candidate_input.sha256),"original complete stdout envelope and both failure exits, individual raw/envelope limits only");
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&run.status==="completed"&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual complete job/run metadata and original conclusions, never inferred");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 const bodies={...fixedBodies,
  capture:rawBody(captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin),
  capture_intent:rawBody(intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent),
  tool_response:rawBody(wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper),
  registered_target:rawBody(registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",I.registered_target,{execution_output_observed:false})};
 let terminalRaw=null,scanResult=null;
 const results=Object.fromEntries(Object.keys(CONTRACT.schemas).map(role=>[role,{count:0,document:null,lines:[]}]));
 const jsonObservations=[];
 const stdoutEvidence={required:CONTRACT.stdout_envelope,observed_envelopes:0,decoded_complete_raw:false,
  decoded_identity:null,decoded_JSON_checks:null,unsafe_integer_lexemes:[],errors:[],
  decoded_raw_equals_complete_finite_document:false,original_file_bytes_observed_only_through_envelope:CONTRACT.stdout_envelope};
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J);
  for(const role of Object.keys(CONTRACT.schemas))results[role]=unique(scanResult,v=>object(v)&&v.schema===CONTRACT.schemas[role]);
  function originalSpan(first,last){
   const a=scanResult.lines[first],b=scanResult.lines[last];
   return terminalRaw.slice(a.start_utf16,b.end_utf16);
  }
  // Every complete outside-echo JSON, duplicate or failed, retains exact payload and full timestamped span.
  for(let n=0;n<scanResult.documents.length;n++){
   const d=scanResult.documents[n],first=scanResult.lines[d.line],suffix=String(n).padStart(4,"0");
   const role="json_document_"+suffix,logRole="json_log_span_"+suffix,logRaw=originalSpan(d.line,d.end_line);
   const semanticRole=Object.keys(CONTRACT.schemas).find(k=>object(d.value)&&d.value.schema===CONTRACT.schemas[k])||"other";
   bodies[role]=rawBody(d.raw,"EXACT_JSON_DOCUMENT_DETIMESTAMPED_LOG_BYTES",{terminal:C.terminal.identity,start_line:d.line,end_line:d.end_line},{physical_JSON_file_observed:false,original_log_span_identity:H.identity(logRaw),semantic_role:semanticRole});
   bodies[logRole]=rawBody(logRaw,"EXACT_COMPLETE_TIMESTAMPED_LOG_SPAN",{terminal:C.terminal.identity,start_line:d.line,end_line:d.end_line,byte_offset:first.byte_offset});
   jsonObservations.push({body_role:role,log_span_role:logRole,semantic_role:semanticRole,line:d.line,end_line:d.end_line,
    raw_identity:H.identity(d.raw),original_log_span_identity:H.identity(logRaw),value:d.value,unsafe_integer_lexemes:d.unsafe});
  }
  for(let n=0;n<scanResult.errors.length;n++){
   const error=scanResult.errors[n],first=scanResult.lines[error.line],last=error.end_line??error.line;
   bodies["invalid_JSON_log_span_"+String(n).padStart(4,"0")]=rawBody(originalSpan(error.line,last),"EXACT_INVALID_INCOMPLETE_OR_OVERSIZED_JSON_LOG_SPAN",{terminal:C.terminal.identity,start_line:error.line,end_line:last,byte_offset:first.byte_offset},{parse_error:error});
  }
  stdoutEvidence.observed_envelopes=results.stdout.count;
  if(results.stdout.document){
   const d=results.stdout.document,E=d.value;
   try{
    need(keys(E,CONTRACT.envelope_fields)&&d.unsafe.length===0&&E.schema===CONTRACT.schemas.stdout&&E.artifact==="FINITE.stdout"&&E.encoding==="base64"&&Number.isSafeInteger(E.bytes)&&E.bytes>=0&&!Object.is(E.bytes,-0)&&E.bytes<=JSON_LIMIT&&H.utf8(d.raw).length<=JSON_LIMIT&&/^[a-f0-9]{40}$/.test(E.blob_sha)&&/^[a-f0-9]{64}$/.test(E.sha256),"exact original seven-field bounded FINITE.stdout envelope");
    const decoded=decodeUTF8(unbase64(E.base64,E.bytes));
    need(eq(H.identity(decoded),E),"complete decoded original stdout three identities");
    stdoutEvidence.decoded_complete_raw=true;stdoutEvidence.decoded_identity=H.identity(decoded);
    bodies.finite_stdout_original_bytes=rawBody(decoded,"ORIGINAL_FINITE_STDOUT_BYTES_DECODED_FROM_LOSSLESS_LOG_ENVELOPE",{terminal:C.terminal.identity,envelope_start_line:d.line,envelope_end_line:d.end_line},{direct_physical_file_GET:false,declared_filename:"FINITE.stdout",original_file_identity_declared_and_raw_verified:true});
    stdoutEvidence.decoded_raw_equals_complete_finite_document=results.finite.document!==null&&results.finite.document.raw===decoded;
    if(decoded.length){
     try{
      const decodedJSON=J.parseBody(decoded);
      stdoutEvidence.decoded_JSON_checks=finite(decodedJSON.value,I.source_candidate_input);
      stdoutEvidence.unsafe_integer_lexemes=decodedJSON.unsafe_integer_lexemes;
      stdoutEvidence.decoded_JSON_value=decodedJSON.value;
     }catch(e){stdoutEvidence.errors.push({kind:"STDOUT_NOT_ONE_COMPLETE_FINITE_JSON",message:String(e.message||e)});}
    }else stdoutEvidence.errors.push({kind:"EMPTY_ORIGINAL_STDOUT"});
   }catch(e){stdoutEvidence.errors.push({kind:"INVALID_STDOUT_ENVELOPE",message:String(e.message||e)});}
  }

  const minLine=xs=>xs.reduce((a,b)=>Math.min(a,b),Infinity),maxLine=xs=>xs.reduce((a,b)=>Math.max(a,b),-Infinity);
  function span(role,first,last,meaning){
   if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last<first||last>=scanResult.lines.length)return;
   const a=scanResult.lines[first];
   bodies[role]=rawBody(originalSpan(first,last),"EXACT_MERGED_TERMINAL_LOG_SPAN",{terminal:C.terminal.identity,start_line:first,end_line:last,byte_offset:a.byte_offset},
    {scope:meaning,separate_physical_stderr_file_observed:false,separate_physical_stdout_file_observed:false});
  }
  const finiteDocs=scanResult.documents.filter(d=>d.value?.schema===CONTRACT.schemas.finite||CONTRACT.stdout_envelope&&d.value?.schema===CONTRACT.schemas.stdout);
  const pySignals=[...scanResult.pythonMethods.map(x=>x.line),...scanResult.pythonSummaries.map(x=>x.line),
   ...scanResult.pythonOK,...scanResult.pythonFAILED,...scanResult.exitStatuses.map(x=>x.line),...finiteDocs.flatMap(d=>[d.line,d.end_line])];
  if(pySignals.length)span("finite_python_diagnostic_log_span",minLine(pySignals),results.finite.document?maxLine(pySignals):scanResult.lines.length-1,"Original merged terminal from first Python diagnostic/result through complete result/envelope/exit, or terminal end if no unique finite result; not an independent stderr file.");
  else if(results.preflight.document&&stepState(job,CONTRACT.steps.finite).records.some(s=>s.conclusion==="failure"))
   span("finite_early_failure_adjacent_log_span",results.preflight.document.end_line+1,scanResult.lines.length-1,"Original phase-adjacent merged terminal after preflight through terminal end; no diagnostic or independent stream is synthesized.");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const checks={
  preflight:preflight(results.preflight.document?.value,I.source_runtime_roster),
  finite:finite(results.finite.document?.value,I.source_candidate_input)
 };
 const steps=Object.fromEntries(Object.entries(CONTRACT.steps).map(([role,name])=>[role,stepState(job,name)]));
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",steps};
 const py=scanResult?.pythonMethods||[],summaries=scanResult?.pythonSummaries||[],oks=scanResult?.pythonOK||[],fails=scanResult?.pythonFAILED||[];
 const pythonExact=py.length===CONTRACT.methods.length&&py.every((x,n)=>x.name===CONTRACT.methods[n]&&x.qualified_name===x.name&&x.class_name===CONTRACT.class_name&&x.suffix==="ok");
 const summaryExact=summaries.length===1&&summaries[0].tests_lexeme===String(CONTRACT.methods.length),okExact=oks.length===1;
 const pythonOrder=pythonExact&&summaryExact&&okExact&&results.finite.document!==null&&
  py.every(x=>x.line<summaries[0].line)&&summaries[0].line<oks[0]&&oks[0]<results.finite.document.line;
 const originalStepOutputOrder=results.preflight.document!==null&&results.finite.document!==null&&
  py.length>0&&results.preflight.document.end_line<py[0].line&&pythonOrder;
 const exits=scanResult?.exitStatuses||[];
 const envelopeGates={
  stdout_envelope_unique:results.stdout.count===1,
  complete_original_stdout:stdoutEvidence.decoded_complete_raw,
  decoded_finite_report:stdoutEvidence.decoded_JSON_checks?.pass===true&&stdoutEvidence.unsafe_integer_lexemes.length===0,
  original_stdout_equals_complete_log_report:stdoutEvidence.decoded_raw_equals_complete_finite_document,
  no_stdout_decode_error:stdoutEvidence.errors.length===0,
  one_original_pipeline_exit:exits.length===1,
  original_python_and_tee_positive_zero:exits.length===1&&exits[0].finite_exit_lexeme==="0"&&exits[0].tee_exit_lexeme==="0",
  original_envelope_and_exit_order:results.finite.document!==null&&results.stdout.document!==null&&exits.length===1&&results.finite.document.end_line<results.stdout.document.line&&results.stdout.document.end_line<exits[0].line
 };

 const diagnostic={
  original_terminal_complete:terminalRaw!==null,
  Python:{observed_methods:py,observed_summaries:summaries,observed_OK_lines:oks,observed_FAILED_lines:fails,
   exact_methods:pythonExact,exactly_one_test_summary:summaryExact,exactly_one_OK:okExact,no_FAILED:fails.length===0,original_output_order:pythonOrder},
  original_step_output_order:originalStepOutputOrder,stdout_envelope:stdoutEvidence,observed_pipeline_exit_lines:exits,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  separate_physical_stdout_file_observed:false,separate_physical_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false
 };
 const localComponents={};
 for(const role of ["preflight","finite"]){
  const bodyGates={JSON_unique:results[role].count===1,JSON_complete:checks[role].pass,
   JSON_safe_numeric_tokens:!!results[role].document&&results[role].document.unsafe.length===0,
   exactly_one_step:steps[role].count===1,step_completed:steps[role].completed,step_success:steps[role].success};
  if(role==="finite")Object.assign(bodyGates,{exact_methods:pythonExact,summary:summaryExact,OK:okExact,no_FAILED:fails.length===0,output_order:pythonOrder,...envelopeGates});
  localComponents[role]={checks:bodyGates,complete_component_observed:Object.values(bodyGates).every(x=>x===true),not_an_overall_or_native_qualification:true};
 }
 const gates={
  complete_terminal:terminalRaw!==null,
  preflight_complete:localComponents.preflight.complete_component_observed,
  finite_Python_complete:localComponents.finite.complete_component_observed,
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success
 };
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&(run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_PS_SCOPE_FIVE_FINITE_ONLY":completeNonSuccess?"COMPLETE_CAPTURED_PS_SCOPE_FIVE_CI_NON_SUCCESS":"INCOMPLETE_PS_SCOPE_FIVE_READBACK";
 const finding={
  schema:CONTRACT.readback_schema+".finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,step_contract:CONTRACT.steps,complete_step_metadata:steps,
  source_authorities:{source_input:I.source_candidate_input,source_programs:A.sources,
   runtime_roster:I.source_runtime_roster,runtime_sources:X.files,finite_tests:I.finite_tests,
   workflow:I.workflow,workflow_source:I.workflow_source,root_metadata_observation:I.root_metadata_observation,
   root_activation_release:I.root_activation_release,mandatory_bare_IO:I.mandatory_bare_IO},
  declared_input_count:CONTRACT.runtime.files,declared_runtime_bytes:CONTRACT.runtime.bytes,
  declared_Python_inventory:CONTRACT.runtime.python_files,declared_JavaScript_inventory:CONTRACT.runtime.javascript_files,
  declared_method_counts:{python:CONTRACT.methods.length},declared_schema_field_counts:{preflight:CONTRACT.preflight_fields.length,finite:CONTRACT.finite_fields.length,...(CONTRACT.stdout_envelope?{stdout_envelope:CONTRACT.envelope_fields.length}:{})},
  reported_source_count_contract:{source_files_verified:CONTRACT.runtime.result_source_files,full_source_bytes:CONTRACT.runtime.result_source_bytes,separate_input_bytes:CONTRACT.runtime.separate_input_bytes},
  source_gate_evidence:{fixed_runtime_pin_set_and_complete_source_verified:true,
   checks_precede_test_dispatch_in_fixed_workflow:true,
   actual_preflight_JSON_expected:true,actual_preflight_unique_complete:localComponents.preflight.complete_component_observed,
   per_file_physical_preflight_receipts_available:false,
   source_inventory_is_not_a_test_count:true,
   fixed_source_bodies_are_not_execution_output:true,
   preregistration_observation_is_not_original_API_serialization:true,
   initial_metadata_status_never_substitutes_for_original_execution_results:true},
  result_JSONs:Object.fromEntries(Object.keys(CONTRACT.schemas).map(role=>[role,
   {count:results[role].count,lines:results[role].lines,checks:checks[role]??null,value:results[role].document?.value??null,
    unsafe_integer_lexemes:results[role].document?.unsafe||[]}])),
  complete_outside_echo_JSON_observations:jsonObservations,local_components:localComponents,
  diagnostics:diagnostic,gates,complete_finite_source_validation:passed,
  missing_or_failed_gates:Object.keys(gates).filter(x=>!gates[x]),
  original_body_availability:Object.fromEntries(Object.entries(bodies).map(([name,b])=>[name,
   {availability:b.availability,kind:b.kind,identity:b.identity,source:b.source,
    ...(Object.prototype.hasOwnProperty.call(b,"execution_output_observed")?{execution_output_observed:b.execution_output_observed}:{})}])),
  merged_Actions_terminal_is_not_separate_streams:true,
  S_execute_or_independent_process_receipt_not_present:true,
  no_original_file_identity_inferred_from_plain_JSON_log_slice:true,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  absence_claim_scope:CONTRACT.scope,
  production_SOURCE_result_available:false,cold_build_result_available:false,
  performance_attribution:false,actual_600_second_SOURCE_completion_claimed:false,
  native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:CONTRACT.readback_schema+".plain-result.v1",finding,
  complete_run_metadata:run,complete_job_metadata:job,complete_capture:C,complete_capture_intent:intent,
  complete_registered_target:R,complete_root_metadata_observation:O,complete_root_activation_release:L,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes,
   root_metadata_observation:op.unsafe_integer_lexemes,root_activation_release:lp.unsafe_integer_lexemes},
  original_raw_bodies:bodies,complete_fixed_input:I,complete_input_raw:inputRaw,physical_reads:reads,
  actual_reader_invocations_claimed:1,native_qualification:false,qualification_transferred:false};
}
return Object.freeze({read});
}
