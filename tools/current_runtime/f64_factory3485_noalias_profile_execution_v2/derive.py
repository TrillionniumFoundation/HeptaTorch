"""Derive a separately named executor for the reviewed isolated-pair profile.

This transformation binds a completed fresh component deployment. It does not
execute profiles, replay cold readers, or transfer a numerical qualification.
"""
import ast
import hashlib
import json
import re
from pathlib import PurePosixPath

BASIS = {
    "execute.py": (11564, "c3febdc0ae4d291d08d94a9cd956336b7013ff5ee365b058021f85caee7fdf58"),
    "preserve.py": (9338, "8c24068ea15b5b37a468d6ae2d39347286b3df3140f85c161878f1d0c834171f"),
}
ORIGINAL_MANIFEST = (80560, "45f49dbcb3731be1bb8c432268694e634b00cf34e65780932cc07413d6b9ec4f")
PROFILE_PATH = "tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
READER_PATH = "tools/current_runtime/portable_f64_factory3485_noalias_pair_v2"
SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
ORIGINAL_PROFILE = "882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597"
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("explicit isolated-pair profile execution derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def source_record(raw):
    return dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=blob(raw), mode=0o644)


def parse(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "no duplicate JSON fields")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("invalid non-finite JSON constant " + value)
    need(type(raw) is bytes, "whole raw JSON bytes")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def manifest_rows(value):
    need(type(value) is dict and type(value.get("files")) is list,
         "complete declared component manifest")
    rows = {}
    for row in value["files"]:
        need(type(row) is dict and type(row.get("path")) is str, "whole component path")
        path = PurePosixPath(row["path"])
        need(str(path) == row["path"] and not path.is_absolute() and ".." not in path.parts
             and "\\" not in row["path"] and row["path"] not in rows,
             "one ordinary canonical component path")
        need(type(row.get("bytes")) is int and row["bytes"] >= 0
             and type(row.get("mode")) is int and row["mode"] == 0o644,
             "entire ordinary component length and mode")
        for key, size in (("sha256", 64), ("git_blob_sha1", 40)):
            need(type(row.get(key)) is str
                 and re.fullmatch("[0-9a-f]{" + str(size) + "}", row[key]) is not None,
                 "whole component " + key)
        rows[row["path"]] = row
    need(type(value.get("files_count")) is int and value["files_count"] == len(rows)
         and type(value.get("files_bytes")) is int
         and value["files_bytes"] == sum(row["bytes"] for row in rows.values()),
         "exact component population and whole byte sum")
    need(value.get("source_sha256") == SOURCE
         and value.get("numerical_qualification_transferred") is False,
         "same E48 source-only component scope")
    return rows


def definitions(raw):
    text = raw.decode("utf-8")
    return [(node.name, ast.get_source_segment(text, node))
            for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]


def replace_exact(raw, edits):
    result, proof = raw, []
    for label, before, after in edits:
        left, right = before.encode(), after.encode()
        need(result.count(left) == 1 and right not in result, "unique whole anchor: " + label)
        offset = result.index(left)
        result = result[:offset] + right + result[offset + len(left):]
        proof.append(dict(label=label, offset=offset, before=before, after=after))
    restored = result
    for row in reversed(proof):
        offset, left, right = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[offset:offset + len(right)] == right, "exact complete inverse span")
        restored = restored[:offset] + left + restored[offset + len(right):]
    need(restored == raw, "all original source bytes restored")
    compile(result, "<derived-isolated-profile-execution>", "exec", dont_inherit=True, optimize=0)
    old, new = definitions(raw), definitions(result)
    need([x[0] for x in old] == [x[0] for x in new], "every complete definition retained")
    return result, dict(edits=proof, whole_inverse_exact=True,
        original=source_record(raw), derived=source_record(result),
        changed_complete_definitions=[a[0] for a,b in zip(old,new,strict=True) if a != b],
        unchanged_complete_definitions=[a[0] for a,b in zip(old,new,strict=True) if a == b])


def derive(basis, original_manifest_raw, manifest_raw, deployment_raw, integration_manifest_raw, profile_raw, reader_files):
    need(type(basis) is dict and set(basis) == set(BASIS), "both original complete executor sources")
    for name, expected in BASIS.items():
        need(type(basis[name]) is bytes and (len(basis[name]),sha(basis[name])) == expected,
             "whole unchanged 64803 source " + name)
    need(type(original_manifest_raw) is bytes
         and (len(original_manifest_raw),sha(original_manifest_raw)) == ORIGINAL_MANIFEST,
         "whole original 209 component manifest")
    original, current = parse(original_manifest_raw), parse(manifest_raw)
    old_rows, rows = manifest_rows(original), manifest_rows(current)
    need(len(old_rows) == 209 and original["files_bytes"] == 6170795,
         "fixed complete original population")
    need(type(reader_files) is dict and {"read_pair.py","inputs.json"} <= set(reader_files),
         "complete actual new source-owned reader")
    readers = {}
    for relative, raw in reader_files.items():
        need(type(relative) is str and type(raw) is bytes, "whole reader source bytes")
        path = PurePosixPath(relative)
        need(str(path) == relative and not path.is_absolute() and ".." not in path.parts
             and "\\" not in relative, "ordinary complete reader source spelling")
        readers[READER_PATH + "/" + relative] = source_record(raw)
    need(set(rows) == set(old_rows) | set(readers) and not set(old_rows) & set(readers),
         "only one replaced profile and the entire new reader are added")
    for path, old in old_rows.items():
        if path == PROFILE_PATH:
            need({key: rows[path][key] for key in source_record(profile_raw)} == source_record(profile_raw)
                 and sha(profile_raw) != ORIGINAL_PROFILE,
                 "exact whole explicitly derived profile bytes")
        else:
            need(rows[path] == old, "every other original component is unchanged: " + path)
    for path, expected in readers.items():
        need({key:rows[path][key] for key in expected} == expected,
             "every whole explicitly added reader source")
    deployed = parse(deployment_raw)
    repository = deployed["repository"]
    path = PurePosixPath(repository)
    need(type(repository) is str and path.is_absolute() and str(path) == repository
         and ".." not in path.parts and "\\" not in repository
         and repository != "/tmp/heptatorch-noalias-original35-components-c10d-v1/repository",
         "fresh explicit component deployment location")
    need(deployed["original_components"] == current
         and set(deployed["deployed_components"]) == set(rows),
         "complete actual deployment binds exactly the explicit manifest")
    for relative, row in rows.items():
        actual = deployed["deployed_components"][relative]
        need(type(actual) is dict and actual.get("path") == str(path / relative)
             and all(actual.get(key) == row[key] for key in ("bytes","sha256","git_blob_sha1","mode")),
             "whole actual deployed component binding")
        identity = actual.get("physical_identity")
        need(type(identity) is dict and set(identity) == set(FIELDS)
             and all(type(identity[key]) is int for key in FIELDS)
             and identity["st_size"] == row["bytes"] and identity["st_nlink"] == 1
             and identity["st_mode"] & 0o170000 == 0o100000
             and identity["st_mode"] & 0o7777 == 0o644,
             "complete original seven-field actual physical record")
    need(deployed.get('schema') == 'heptatorch.noalias3485.actual-complete-components-subset-deployment.v1'
         and deployed.get('status') == 'PASS_COMPLETE_SOURCE_COMPONENT_SUBSET_DEPLOYMENT_ONLY'
         and deployed.get('exact_component_membership') is True
         and 'exact_deployed_population' not in deployed,
         'explicit component subset, without relabelling the entire integration tree')
    for key in ('every_whole_file_rechecked','all_whole_git_blobs_matched','all_actual_physical_identities_rechecked'):
        need(deployed.get(key) is True, 'every actual complete component checked: ' + key)
    need(deployed['files_count'] == current['files_count']
         and deployed['files_bytes'] == current['files_bytes']
         and deployed['complete_manifest_sha256'] == sha(manifest_raw),
         'complete manifest binding in the actual subset report')
    integration = parse(integration_manifest_raw)
    integration_record = deployed['integration_manifest']
    need(all(integration_record.get(key) == value for key,value in source_record(integration_manifest_raw).items())
         and integration_record['path'] == str(path.parent / 'integration-manifest.json'),
         'entire actual integration manifest and its fixed physical role')
    need(integration['schema'] == 'heptatorch.noalias3485.complete-integration-input-manifest.v1'
         and integration['repository'] == repository and integration['source_sha256'] == SOURCE
         and type(integration['files']) is dict,
         'complete independently checked integration input manifest')
    need(integration['files_count'] == len(integration['files']) == deployed['integration_repository_files']
         and integration['files_bytes'] == sum(row['bytes'] for row in integration['files'].values())
             == deployed['integration_repository_bytes']
         and integration['census'] == deployed['complete_integration_census']
         and integration['census']['files'] == integration['files_count'],
         'exact complete integration population, bytes and census')
    for relative,row in deployed['deployed_components'].items():
        need({key:integration['files'][relative][key] for key in row} == row,
             'the component and complete integration records name the same complete physical file')
    profile_sha, manifest_sha, deployment_sha = sha(profile_raw),sha(manifest_raw),sha(deployment_raw)
    edits = [
        ("describe the separately named isolated-pair execution",
         '"""Run the complete original E48 profile CLI over two actual cold builds."""\n',
         '"""Run the explicitly derived isolated-pair E48 profile over two actual cold builds."""\n'),
        ("pin the exact derived whole profile",
         "PROFILE='" + ORIGINAL_PROFILE + "'\n", "PROFILE='" + profile_sha + "'\n"),
        ("pin the entire actual new component manifest",
         "MANIFEST='45f49dbcb3731be1bb8c432268694e634b00cf34e65780932cc07413d6b9ec4f'\n",
         "MANIFEST='" + manifest_sha + "'\n"),
        ("pin the entire completed actual new deployment",
         "DEPLOYMENT='a7ccc8622f96ae64cadfac9152e23beff5a5e03b198c3bc768413618e9d79bcc'\n",
         "DEPLOYMENT='" + deployment_sha + "'\n"),
        ("retain exact actual repository identity in a fresh deployment",
         "    need(repo==Path('/tmp/heptatorch-noalias-original35-components-c10d-v1/repository'),\n"
         "         'the actual original fully deployed component repository')\n",
         "    need(repo==Path(" + repr(repository) + "),\n"
         "         'the actual fresh fully deployed component repository')\n"),
        ("verify the complete explicit component population",
         "    need(deployed['original_components']==manifest and manifest['files_count']==209\n"
         "         and manifest['files_bytes']==6170795 and deployed['repository']==str(repo),\n"
         "         'all actual original 209 components and their full deployment receipt')\n",
         "    need(deployed['original_components']==manifest and manifest['files_count']==" + str(len(rows)) + "\n"
         "         and manifest['files_bytes']==" + str(current["files_bytes"]) + " and deployed['repository']==str(repo),\n"
         "         'all actual explicit components and their full deployment receipt')\n"),
        ("name the independent execution lock schema",
         "lock['schema']=='heptatorch.noalias3485.complete-profile-execution-inputs.v1'",
         "lock['schema']=='heptatorch.noalias3485.isolated-pair-profile-execution-inputs.v2'"),
        ("name the actual derived execution plan",
         "plan=dict(schema='heptatorch.noalias3485.original-complete-profile-command.v1',",
         "plan=dict(schema='heptatorch.noalias3485.isolated-pair-profile-command.v2',"),
        ("identify the executed profile and its complete original basis separately",
         "        original_components_deployment_sha256=DEPLOYMENT,original_profile_sha256=PROFILE,\n",
         "        components_deployment_sha256=DEPLOYMENT,profile_implementation_sha256=PROFILE,\n"
         "        original_profile_basis_sha256='" + ORIGINAL_PROFILE + "',\n"),
        ("name the actual successful derived executor schema",
         "    return dict(schema='heptatorch.noalias3485.actual-original-profile-execution.v1',\n",
         "    return dict(schema='heptatorch.noalias3485.actual-isolated-pair-profile-execution.v2',\n"),
        ("name successful source-only execution without transferring the old result",
         "status='PASS_ORIGINAL_E48_TWO_COLD_PROFILE_EXECUTION_ONLY',original_profile_summary=summary,",
         "status='PASS_ISOLATED_PAIR_E48_TWO_COLD_PROFILE_EXECUTION_ONLY',original_profile_summary=summary,"),
        ("retain source derivation identity explicitly",
         "complete_inputs_after=after,all_wrapper_inputs_unchanged=True,original_cli_source_unchanged=True,\n",
         "complete_inputs_after=after,all_wrapper_inputs_unchanged=True,original_cli_source_unchanged=False,\n"
         "        explicit_isolated_pair_profile_routing=True,original_profile_basis_sha256='" + ORIGINAL_PROFILE + "',\n"),
        ("name the actual failed derived executor schema",
         "        failed=True;report=dict(schema='heptatorch.noalias3485.actual-original-profile-execution.v1',\n",
         "        failed=True;report=dict(schema='heptatorch.noalias3485.actual-isolated-pair-profile-execution.v2',\n"),
        ("preserve failures from the independent executor",
         "status='FAIL_ORIGINAL_E48_PROFILE_EXECUTION',complete_traceback=traceback.format_exc(),",
         "status='FAIL_ISOLATED_PAIR_E48_PROFILE_EXECUTION',complete_traceback=traceback.format_exc(),"),
    ]
    subset_anchor = "    manifest=json.loads(manifest_raw);deployed=json.loads(deployed_raw)\n"
    subset_checks = subset_anchor + """    need(deployed['schema']=='heptatorch.noalias3485.actual-complete-components-subset-deployment.v1'
         and deployed['status']=='PASS_COMPLETE_SOURCE_COMPONENT_SUBSET_DEPLOYMENT_ONLY'
         and deployed['exact_component_membership'] is True
         and 'exact_deployed_population' not in deployed,
         'explicit component subset of the complete independently checked integration tree')
    need(deployed['files_count']==manifest['files_count'] and deployed['files_bytes']==manifest['files_bytes']
         and deployed['complete_manifest_sha256']==MANIFEST
         and all(deployed[key] is True for key in ('every_whole_file_rechecked',
             'all_whole_git_blobs_matched','all_actual_physical_identities_rechecked')),
         'complete actual component file population and physical rechecks')
    integration_expected=deployed['integration_manifest']
    integration_path=Path(integration_expected['path'])
    need(integration_path==repo.parent/'integration-manifest.json','actual whole integration manifest location')
    integration_raw,integration_record=read(integration_path,integration_expected['sha256'])
    need(integration_record=={key:integration_expected[key] for key in integration_record}
         and hashlib.sha1(b'blob '+str(len(integration_raw)).encode()+b'\\0'+integration_raw).hexdigest()
             ==integration_expected['git_blob_sha1'],'whole original integration manifest and physical identity')
    integration=json.loads(integration_raw)
    need(integration['schema']=='heptatorch.noalias3485.complete-integration-input-manifest.v1'
         and integration['repository']==str(repo) and integration['source_sha256']==SOURCE
         and type(integration['files']) is dict,
         'exact entire integration input manifest with its original source identity')
    need(integration['files_count']==len(integration['files'])==deployed['integration_repository_files']
         and integration['files_bytes']==sum(row['bytes'] for row in integration['files'].values())
             ==deployed['integration_repository_bytes']
         and integration['census']==deployed['complete_integration_census']
         and integration['census']['files']==integration['files_count'],
         'complete original integration file/byte counts and whole census')
    initial[str(integration_path)]=integration_record
"""
    component_anchor = "        expected=deployed['deployed_components'][row['path']]\n"
    component_check = component_anchor + """        need(expected=={key:integration['files'][row['path']][key] for key in expected},
             'same complete component record inside the full integration manifest')
"""
    edits.extend([
        ("bind the explicit subset receipt and complete actual integration manifest",subset_anchor,subset_checks),
        ("compare every component with its complete actual integration record",component_anchor,component_check),
    ])
    execute, execution_proof = replace_exact(basis["execute.py"], edits)
    preserve, preserve_proof = replace_exact(basis["preserve.py"], [
        ("recognize only the actual successful independent executor status",
         "accepted=report['status']=='PASS_ORIGINAL_E48_TWO_COLD_PROFILE_EXECUTION_ONLY'",
         "accepted=report['status']=='PASS_ISOLATED_PAIR_E48_TWO_COLD_PROFILE_EXECUTION_ONLY'"),
        ("retain an actual independent executor failure for whole archival",
         "report['status']=='FAIL_ORIGINAL_E48_PROFILE_EXECUTION'",
         "report['status']=='FAIL_ISOLATED_PAIR_E48_PROFILE_EXECUTION'"),
    ])
    need(execution_proof["changed_complete_definitions"] == ["execute","main"]
         and preserve_proof["changed_complete_definitions"] == ["main"],
         "only explicit executor routing and archive status dispatch change")
    for anchor in (
        "        need(record=={k:expected[k] for k in record} and len(raw)==row['bytes']\n",
        "              and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\\0'+raw).hexdigest()==row['git_blob_sha1'],\n",
        "    terminal=runner.process(command,repo,out/'process')\n",
        "        original_process_sha256=RUNNER,timeout_seconds=1200,cleanup_seconds=15,\n",
        "        address_space_bytes=4*(1<<30),original_single_cpu_selection=True,complete_inputs=initial)\n",
        "    need(after==initial,'all complete wrapper inputs and original physical identities unchanged');inputs.recheck()\n",
    ):
        need(basis["execute.py"].count(anchor.encode()) == 1 and execute.count(anchor.encode()) == 1,
             "unchanged complete custody, original process limits and final input equality")
    lock = encoded(dict(
        schema="heptatorch.noalias3485.isolated-pair-profile-execution-inputs.v2",
        source_sha256=SOURCE,
        files={name:dict(bytes=len(raw),sha256=sha(raw))
               for name,raw in (("execute.py",execute),("preserve.py",preserve))}))
    proof = dict(
        schema="heptatorch.noalias3485.isolated-pair-profile-executor-inverse.v2",
        original_manifest=source_record(original_manifest_raw),
        actual_manifest=source_record(manifest_raw),
        actual_deployment=source_record(deployment_raw),
        actual_integration_manifest=source_record(integration_manifest_raw),
        actual_repository=repository,
        original_components=209,
        original_components_unchanged_except_profile=208,
        explicit_added_reader_sources=readers,
        components_count=len(rows),components_bytes=current["files_bytes"],
        actual_profile=source_record(profile_raw),
        execution=execution_proof,preservation=preserve_proof,
        entire_original_64803_sources_recovered=True,
        original_1200_second_deadline_unchanged=True,
        original_4GiB_address_space_unchanged=True,
        original_single_CPU_selection_unchanged=True,
        original_build_source_interpreter_and_inverse_gates_unchanged=True,
        original_complete_input_before_after_comparison_unchanged=True,
        old_physical_component_repository_modified=False,
        old_profile_sources_modified=False,
        actual_deployment_report_consumed=True,
        actual_deployment_reexecuted=False,
        derived_executor_executed=False,profile_admission_executed=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    return {"execute.py":execute,"preserve.py":preserve,"inputs.json":lock},proof
