#!/usr/bin/env python3
"""Fixed retained failure carrier: storage only, UNBOUND until real metadata.
Only the new failed-consumer artifact is downloaded once. Its exact nine files
and the recovered original ZIP/gzip/tar are completely read and identity checked.
Historical original API bodies remain historical; no original GET, reference
worker, Torch, native or comparator is executed. Large verified bytes are kept
separate from the original bodies actually returned within the same packet cap.
"""
import argparse, base64, contextlib, datetime, gzip, hashlib, io, json, os, re
from pathlib import Path, PurePosixPath
import signal, ssl, stat, struct, sys, tarfile, time, urllib.error, urllib.parse
import urllib.request, zipfile, zlib

POLICY = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","reference_input":{"path":"continuation/nll252_fixed_reference_only_v1/input.json","blob_sha":"48cc9d9356019e32da13bfa430cc42c092189957","bytes":13684,"sha256":"6bcdd7fbf242f9a7bc63fc53648707baf59cd6e39856c558aaeb5883751b4936"},"reference_program":{"path":"continuation/nll252_fixed_reference_only_v1/run.py","blob_sha":"b2d4e7dc83fe801a5f794a49e37562e17314d958","bytes":29993,"sha256":"f856febfe06666c283efd7fa3264583cdd4f2a3a400aa0cb7c67757ccff70bdd"},"reference_retention":{"path":"continuation/nll252_fixed_reference_only_v1/retain.py","blob_sha":"6624c6e35724663dccdbba900ace2d03a14c349e","bytes":14132,"sha256":"e4a8f82c7ca4e5ba6f0a92159b8dc6920c7b7ad93deccd358b3e40e76cf83982"},"reference_workflow":{"path":"continuation/nll252_fixed_reference_only_v1/reference-workflow-candidate.yml","blob_sha":"423fa0fbd1b1d4efd689e477d6c42b47a9209c81","bytes":12811,"sha256":"a6c59981d8623af61167f0d2b13ab07f6cc298ae0c921b6c2794a1766c597b1d"},"reference_workflow_path":".github/workflows/hia-nll252-fixed-reference-only.yml","reference_workflow_name":"Fixed original NLL252 reference-only originals and custody","reference_job_name":"fixed-reference-only","branch":"hia/continuation-20261215","source20":[{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},{"path":"compatibility/pytorch-oracle-lock.json","blob_sha":"e6518f36fb7065145d6b2746e458b9d389b662ca","bytes":5018,"sha256":"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"},{"path":"compatibility/pytorch-reference-requirements.txt","blob_sha":"ca2a75b08583618df47b76febea18e00bf104e80","bytes":447,"sha256":"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"},{"path":"compatibility/upstream-lock.json","blob_sha":"8f4933f0e641d12eaaaefdfc72a2412d80296176","bytes":2743,"sha256":"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/comparator.py","blob_sha":"940be8fbbba9eb0cd87d248145a7f1d0d5b4f3d9","bytes":3279,"sha256":"5d1b0d0ee8ef12d32259c05d891f17409c853344dd7a96efb521032f6603f05c"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/CONTROL_SEMANTIC_LOCK.json","blob_sha":"cf6bd6885f2be850f3e8ba0b30e65f9075ed13c4","bytes":275874,"sha256":"cc95411fbaee935c1f00cfc3143a3239184fbb71c4ec65a9895234ff08496234"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/worker.py","blob_sha":"8684cb5d211d521802e6dad4088b57e7b5c7c726","bytes":10564,"sha256":"e0dfde0c2f167045fdcbd330e326f86f51cce6477b89b47e00c2c8aca395c4d8"},{"path":"continuation/nll252_current_runtime_control_layout_v1/reference-environment-location-v1/root-reference-only-resource-bounds.json","blob_sha":"5eb9fb74c3e73950bf436625184296b1d19f2b0d","bytes":3131,"sha256":"d72acaebc3d58763017764e31b0e543dcb82382b59ea748e4e192587138dfe76"},{"path":"continuation/nll252_fixed_reference_only_v1/contract.py","blob_sha":"1a4caa8b38b2f02cf2742941b90f096809d4529e","bytes":14780,"sha256":"5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"},{"path":"continuation/nll252_fixed_reference_only_v1/finite_tests.py","blob_sha":"2cf4d291065cb772bbd0421eca48a7d9ee3c539f","bytes":18550,"sha256":"884e0f7e29a09e763ca8db95853b1ea494a6908f87888534dd67f116332bacba"},{"path":"continuation/nll252_fixed_reference_only_v1/prepare.py","blob_sha":"e71b930a8d1c6172ade32c2f2c401254a40a58a5","bytes":4463,"sha256":"f76de885d5d302139926d9331a9126a64f779dac89ad7d333f9875d25456a501"},{"path":"continuation/nll252_fixed_reference_only_v1/reference_custody.py","blob_sha":"47afbbd01596a7fcacdac91344343828b306d4da","bytes":53061,"sha256":"bd70f8ecdbc0b51512e155a836bbaf1d2614b2671e348180f5690a5acb1733a8"},{"path":"continuation/nll252_fixed_reference_only_v1/reference.py","blob_sha":"b60c25d7bc442d8dec025d5e4c3d92928547d626","bytes":6790,"sha256":"7e1dde4b4ecad78082ff9cfee896143b64c2967c0f16c9bbb0786766062dbaf5"},{"path":"continuation/nll252_fixed_reference_only_v1/retain.py","blob_sha":"6624c6e35724663dccdbba900ace2d03a14c349e","bytes":14132,"sha256":"e4a8f82c7ca4e5ba6f0a92159b8dc6920c7b7ad93deccd358b3e40e76cf83982"},{"path":"continuation/nll252_fixed_reference_only_v1/run.py","blob_sha":"b2d4e7dc83fe801a5f794a49e37562e17314d958","bytes":29993,"sha256":"f856febfe06666c283efd7fa3264583cdd4f2a3a400aa0cb7c67757ccff70bdd"},{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},{"path":"tests/prepare_independent_reference_wheel.py","blob_sha":"d3947affc98b20e4767d14c2f84026d35c9636dd","bytes":4634,"sha256":"33622d27709d77e9beb983404acfda31c7c6665839090b501ef5fd284d8f5cd8"},{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"}],"plan":{"path":"continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},"wheel_anchor":{"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"},"snapshot_members":12567,"snapshot_bytes":751277549,"wheel_bytes":209530490,"wheel_sha256":"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","native_qualification":false,"original_Control_target_reused":false}''')
LIMITS = json.loads(r'''{"work_seconds":1200,"socket_seconds":30,"stream_block_bytes":65536,"api_response_bytes":2097152,"storage_redirects":4,"archive_bytes":2147483648,"inner_archive_bytes":2147483648,"tar_payload_bytes":2147483648,"tar_decoded_bytes":2164260864,"max_tar_members":14000,"member_bytes":1073741824,"index_bytes":16777216,"retention_bytes":2097152,"returned_member_bytes":67108864,"returned_total_bytes":134217728,"max_returned_files":600,"part_bytes":400000,"manifest_bytes":2097152,"receipt_bytes":65536,"console_bytes":2097152,"disk_bytes":5368709120,"max_tar_header_bytes":65536}''')
REPOSITORY = POLICY["repository"]
PROGRAM_PATH = "continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/recover_retained_artifact.py"
SCHEMA = "heptatorch.nll252.retained-failure-carrier-return.v1"
ORIGINAL_SCHEMA = "heptatorch.nll252.fixed-reference-artifact-return.v1"
CARRIER_POLICY = json.loads(r'''{"carrier_target":{"run_id":51906495055,"job_id":160481662778,"run_attempt":1,"head_sha":"1e19637e4eed8a9fa6dff5798b1527ae2f431678","branch":"hia/continuation-20261215","workflow_path":".github/workflows/hia-nll252-reference-artifact-return.yml","workflow_name":"Fixed original NLL252 reference artifact byte return","job_name":"return-fixed-reference-artifact","event":"push","run_conclusion":"failure","job_conclusion":"failure"},"carrier_artifact":{"id":17899433539,"name":"nll252-reference-artifact-return-51906495055-1","bytes":910124263,"sha256":"e5565c677b2c0a3d6312d3496d830c4c6832d60179e798e357991e063ef66789","created_at":"2026-12-26T07:47:42Z","expires_at":"2027-01-09T07:47:34Z"},"original_reference_target":{"run_id":51898436881,"job_id":160455982423,"run_attempt":1,"head_sha":"f7c8336d0e2f4e91d7c3ef919195b091a0e283be","branch":"hia/continuation-20261215","workflow_path":".github/workflows/hia-nll252-fixed-reference-only.yml","workflow_name":"Fixed original NLL252 reference-only originals and custody","job_name":"fixed-reference-only","event":"push","run_conclusion":"success","job_conclusion":"success"},"original_reference_artifact":{"id":17894316738,"name":"nll252-fixed-reference-only-51898436881-1","bytes":455049006,"sha256":"77fa2efff94a89fc44f715bc00784b289602dc96b11e06dfcb436b5562b66bf3","created_at":"2026-12-26T05:27:41Z","expires_at":"2027-01-09T05:27:35Z"},"original_program":{"path":"continuation/nll252_reference_artifact_return_v1/return_artifact.py","blob_sha":"69b0b8aae3e88ef986c0e713399a37a630a326f1","bytes":84504,"sha256":"3413f52e1135a9f36164612365bc493b9009e9ad46824aabe3f7095995b4551f"},"original_input":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/bound-consumer-input.json","blob_sha":"2c1bb61035ce790a41e430fa4974aaa81aadb612","bytes":10469,"sha256":"d5f157dda8d0b1547e16ff672ca275982e1da7d124e66bc4ab43c288d3b70b78"},"original_registry":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/registered-original-artifact.json","blob_sha":"19a101b3c03e94cb20d62d9331383535daa1d1bd","bytes":3117,"sha256":"0bcea8ea1a7fce1219687dc832da5ea651d3e047423610084824900a87821d0c"},"original_retention":{"path":"continuation/nll252_fixed_reference_only_v1/actual-run51898436881-job160455982423/root-reference-log-readback-v1/documents/0011/payload.json","blob_sha":"caff7adfea74c512ed95497374376e1ddb24a773","bytes":1336,"sha256":"ab06127ccf32cfe26bb4c39ffa88a7069a2427f4e8f010fda4fd6f175f7bca06"},"original_artifact_list":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-artifacts-list.json","blob_sha":"984b95cdb1b25c9c7188fe4bacdbab08eb0e19d3","bytes":791,"sha256":"34d3f60595e05e888a6bde365ef0dc3926c3611ddd10c6c3ba9dbba9d090914d"},"original_artifact_projection":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/artifact-object-projection-proof.json","blob_sha":"4f03022a9c9acb9bae0720057cf0fdc01e5d72e4","bytes":1914,"sha256":"0a90637b1ebff1d6ee3efb1a408d44f71aa283accf48705d879f1d2734001de2"},"failure_source":{"path":"continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/root-original-readback-v1/transport/0000.utf8","blob_sha":"ae699b4f12ad5eccb87201dda46030c6842f2592","bytes":3706,"sha256":"329ff141afecd12383d7f937d9b92b74e5be7cca7ead781918a945725e12e895"},"observation_source":{"path":"continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/retained-failure-artifact-observation.json","blob_sha":"aa99455b7314a558a5454e96110265f601673d52","bytes":3501,"sha256":"16dfc075e66f6c9340c40e1dd3cdf7ac3f8af95a9f20c68c0af8d95d124aeda5"},"producer_workflow":{"path":"continuation/nll252_reference_artifact_return_v1/bound-workflow-run51898436881-artifact17894316738/workflow-candidate.yml","blob_sha":"f775b1b88ef23c1568c83a420f900e749b9ea662","bytes":30376,"sha256":"ce0429ef2963d54b0a40b95678b06790c2a996c8385c9266370ac828367226c4"},"expected_members":{"artifact.zip":{"blob_sha":"89197897b0d04f4325079f64385e2dc2f0c4f9e5","bytes":455049006,"sha256":"77fa2efff94a89fc44f715bc00784b289602dc96b11e06dfcb436b5562b66bf3"},"metadata/run.json":{"blob_sha":"c28df245b4f4c47143ff9836196a1ad1e35b1860","bytes":13777,"sha256":"2e26bf1cbf750e339ef4c85a063b7c773df4b1cdfa96a63cedcaaf83f39ab237"},"metadata/jobs.json":{"blob_sha":"f11fdc36620de9e0776ff789f99c014be0176735","bytes":3626,"sha256":"7f5ce6e33a5c74574addec13a1955bf1b16f7fe954a4b81db5022f9e0881fd53"},"metadata/job.json":{"blob_sha":"d34a143ef5b15352bbe8de351b7afd537c667ac6","bytes":3599,"sha256":"b5edf28a4823edc77c17ef7898ee05f4165ca0c41c4b9f843d1fa9b54f77176b"},"metadata/artifact.json":{"blob_sha":"56458851d7d7b53949eba3748a5e2a692ff3045d","bytes":759,"sha256":"3203652921f7de60ecb1bf4bbc050ceb5319d36f25ede4107b01c331defd07cc"},"outer/INDEX.json":{"blob_sha":"490e6b2ee528b86f250c9640ced74bbb4fe4d5ce","bytes":6867112,"sha256":"5db050b6555ea784302667d3318d5189575338b2a73d7ce1192bec605cf47f3d"},"outer/RETENTION.json":{"blob_sha":"caff7adfea74c512ed95497374376e1ddb24a773","bytes":1336,"sha256":"ab06127ccf32cfe26bb4c39ffa88a7069a2427f4e8f010fda4fd6f175f7bca06"},"outer/reference-originals.tar.gz":{"blob_sha":"188c15f2a172ca21a6d2b60558059adde1396b1e","bytes":448180160,"sha256":"d7f306015e32a5890e7dd0e46605a3bb0c2b1cc9e7bdc762ccab272543a65061"},"FAILURE.json":{"blob_sha":"ae699b4f12ad5eccb87201dda46030c6842f2592","bytes":3706,"sha256":"329ff141afecd12383d7f937d9b92b74e5be7cca7ead781918a945725e12e895"}},"expected_member_count":9,"expected_member_bytes":910123081,"recovered_original_archive_GETs":0,"recovery_job_name":"recover-retained-reference-artifact","recovery_checkout":"return-package","recovery_output_prefix":"retained-reference-artifact-return-","source_candidate_does_not_claim_members_observed":true}''')
PREFIX = "OWNED_LEAF"
LIMIT = 2097152
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
STAT_FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")

class RecoveryFailure(ValueError):
    pass

class DeadlineExpired(TimeoutError):
    pass

class UnboundInput(RecoveryFailure):
    pass

def need(condition, code):
    if not condition:
        raise RecoveryFailure(code)


def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right


def identity(raw):
    need(type(raw) is bytes, "identity_requires_original_bytes")
    return dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw,
        usedforsecurity=False).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def pin3(value):
    need(type(value) is dict and type(value.get("bytes")) is int
         and value["bytes"] >= 0 and type(value.get("blob_sha")) is str
         and HEX40.fullmatch(value["blob_sha"]) is not None
         and type(value.get("sha256")) is str and HEX64.fullmatch(value["sha256"]) is not None,
         "complete_original_three_identity")
    return {key: value[key] for key in ("blob_sha", "bytes", "sha256")}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "duplicate_JSON_key")
            result[key] = value
        return result
    def nonfinite(_):
        raise RecoveryFailure("nonfinite_JSON_number")
    need(type(raw) is bytes, "JSON_original_bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)


def relative(name):
    need(type(name) is str and name != "" and "\\" not in name and ":" not in name
         and "\0" not in name and all(ord(c) >= 32 and ord(c) != 127 for c in name),
         "ordinary_relative_path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical_relative_path")
    return path


def stat_value(value):
    return {key: getattr(value, key) for key in STAT_FIELDS}


def read_plain(path, maximum, expected=None):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as handle:
        before = os.fstat(handle.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= maximum, "bounded_single_regular_file")
        raw = handle.read(maximum + 1)
        after = os.fstat(handle.fileno())
    need(len(raw) == before.st_size and len(raw) <= maximum
         and same(stat_value(before), stat_value(after)), "whole_stable_regular_file")
    got = identity(raw)
    if expected is not None:
        need(same(got, pin3(expected)), "complete_file_three_identity_mismatch")
    return raw, dict(path=str(path), **got, physical=stat_value(after))


def packet(kind,value):
    return (PREFIX+"-"+kind+" "+json.dumps(value,sort_keys=True,allow_nan=False)+"\n").encode("ascii")


def whole_file_packets(role, raw, identity):
    need(type(raw) is bytes and len(raw) <= LIMIT,
         "complete original payload within original buffering bound")
    observed = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    need(observed == identity, "complete original bytes and original three identities")

    def frame(payload, compressed_identity=None):
        parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b""]
        header = dict(role=role, identity=identity, parts=len(parts))
        if compressed_identity is not None:
            header.update(encoding="gzip", encoded_identity=compressed_identity,
                          compression_level=9, gzip_mtime=0)
        lines = [packet("COMPLETE", header)]
        for ordinal, part in enumerate(parts):
            lines.append(packet("PART", dict(role=role, index=ordinal, bytes=len(part),
                sha256=hashlib.sha256(part).hexdigest(),
                base64=base64.b64encode(part).decode("ascii"))))
        return b"".join(lines)

    original = frame(raw)
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == raw,
         "whole gzip encoding reverses to every complete original byte")
    compressed_identity = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(compressed)).encode() + b"\0" + compressed).hexdigest(),
        bytes=len(compressed), sha256=hashlib.sha256(compressed).hexdigest())
    if len(compressed) <= LIMIT:
        candidate = frame(compressed, compressed_identity)
        if len(candidate) < len(original):
            return candidate
    return original


def no_links(path):
    path = Path(path).absolute()
    for item in [*reversed(path.parents),path]:
        need(not item.is_symlink(), "no_symlink_path")
    return path

class Clock:
    def __init__(self, seconds=None):
        seconds = LIMITS["work_seconds"] if seconds is None else seconds
        need(type(seconds) is int and 0 < seconds <= LIMITS["work_seconds"], "fixed_clock_bound")
        self.started = time.monotonic()
        self.work_end = self.started + seconds
        self.active_end = self.work_end
        self.stage_name = "bootstrap"
        self.expired = False
        self.previous_handler = signal.getsignal(signal.SIGALRM)
        signal.signal(signal.SIGALRM, self.alarm)
        self.arm()
    def alarm(self, _number, _frame):
        self.expired = True
        raise DeadlineExpired("fixed_recovery_deadline")
    def check(self):
        if self.expired or time.monotonic() >= min(self.work_end, self.active_end):
            self.expired = True
            raise DeadlineExpired("fixed_recovery_deadline")
    def remaining(self):
        self.check()
        return max(0.001, min(self.work_end, self.active_end) - time.monotonic())
    def arm(self):
        signal.setitimer(signal.ITIMER_REAL, max(
            0.001, min(self.work_end, self.active_end) - time.monotonic()))
    @contextlib.contextmanager
    def stage(self, name, seconds):
        self.check()
        prior_end, prior_name = self.active_end, self.stage_name
        self.active_end = min(prior_end, self.work_end, time.monotonic() + seconds)
        self.stage_name = name
        self.arm()
        try:
            yield
            self.check()
        finally:
            self.active_end, self.stage_name = prior_end, prior_name
            if not self.expired:
                self.arm()
    def close(self):
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self.previous_handler)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, _req, _fp, _code, _msg, _headers, _newurl):
        return None



def api_paths(target, artifact):
    base = "/repos/" + REPOSITORY + "/actions/"
    return dict(run=base+"runs/%d/attempts/%d"%(target["run_id"],target["run_attempt"]),
                jobs=base+"runs/%d/attempts/%d/jobs?per_page=100&page=1"%(target["run_id"],target["run_attempt"]),
                job=base+"jobs/%d"%target["job_id"],
                artifact=base+"artifacts/%d"%artifact["id"],
                archive=base+"artifacts/%d/zip"%artifact["id"])

class Network:
    def __init__(self, token, clock, target, artifact, store):
        need(type(token) is str and 0 < len(token) <= 4096
             and all(32 < ord(c) < 127 for c in token), "private_token_shape")
        self.token, self.clock = token, clock
        self.target, self.artifact, self.store = target, artifact, store
        self.paths = api_paths(target, artifact)
        self.records = []
        self.download_body_requests = self.downloaded_bytes = self.archive_requests = 0
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    def api_response(self, method, path):
        need(method == "GET" and path in self.paths.values(), "fixed_readonly_API")
        if path == self.paths["archive"]:
            need(self.archive_requests == 0, "unique_archive_endpoint_no_retry")
            self.archive_requests += 1
        self.clock.check()
        request = urllib.request.Request("https://api.github.com"+path, method="GET", headers={
            "Accept":"application/vnd.github+json", "Accept-Encoding":"identity",
            "User-Agent":"HeptaTorch-fixed-reference-original-return",
            "X-GitHub-Api-Version":"2022-11-28", "Authorization":"Bearer "+self.token})
        try:
            response = self.opener.open(request, timeout=min(LIMITS["socket_seconds"],self.clock.remaining()))
        except urllib.error.HTTPError as error:
            response = error
        record = dict(method="GET",api_path=path,authorization_host="api.github.com",
                      status=response.status,complete=False)
        self.records.append(record)
        return response, record
    def api_json(self, path):
        response,record = self.api_response("GET",path)
        with response:
            need(response.status == 200
                 and response.headers.get("Content-Encoding","identity") == "identity", "metadata_status_encoding")
            raw = response.read(LIMITS["api_response_bytes"]+1)
            need(len(raw) <= LIMITS["api_response_bytes"], "complete_metadata_bound")
        self.clock.check()
        value = decode(raw)
        record.update(complete=True,response_identity=identity(raw))
        return value,raw
    def metadata(self, scope):
        values,rows = {},[]
        for kind in ("run","jobs","job","artifact"):
            value,raw = self.api_json(self.paths[kind])
            fact = self.store.write(scope/"metadata"/(kind+".json"), raw)
            values[kind] = value
            rows.append((kind,raw,fact))
        return values,rows
    def storage_response(self, url):
        need(type(url) is str and 0 < len(url) <= 16384
             and all(ord(c) >= 32 and ord(c) != 127 for c in url),
             "transient_storage_URL_shape")
        parsed = urllib.parse.urlsplit(url)
        host = (parsed.hostname or "").lower()
        need(parsed.scheme == "https" and parsed.username is None and parsed.password is None
             and parsed.port in (None, 443) and not parsed.fragment
             and (host.endswith(".blob.core.windows.net")
                  or host.endswith(".actions.githubusercontent.com")
                  or host.endswith(".githubusercontent.com")),
             "explicit_HTTPS_artifact_storage_host_without_credentials")
        # This is a newly constructed unauthenticated request. No API headers are reused.
        request = urllib.request.Request(url, method="GET", headers={
            "User-Agent": "HeptaTorch-fixed-reference-original-return",
            "Accept": "application/octet-stream", "Accept-Encoding": "identity"})
        self.clock.check()
        record = dict(method="GET", storage_host=host, authorization_sent=False,
                      signed_URL_saved=False, status=None)
        self.records.append(record)
        try:
            response = self.opener.open(request, timeout=min(
                LIMITS["socket_seconds"], self.clock.remaining()))
        except urllib.error.HTTPError as error:
            response = error
        record["status"] = response.status
        return response, record
    def download_once(self, target):
        need(self.download_body_requests == 0 and not target.exists()
             and not target.is_symlink(), "one_new_artifact_download_only")
        response, api_record = self.api_response("GET", self.paths["archive"])
        with response:
            need(response.status == 302, "fixed_archive_endpoint_redirect")
            transient_url = response.headers.get("Location")
            need(type(transient_url) is str and transient_url != "", "archive_transient_location")
        api_record["complete"] = True
        sha1 = hashlib.sha1(b"blob " + str(self.artifact["bytes"]).encode("ascii") + b"\0",
                            usedforsecurity=False)
        sha256 = hashlib.sha256()
        for _hop in range(4):
            storage, record = self.storage_response(transient_url)
            with storage:
                if storage.status in (301, 302, 303, 307, 308):
                    location = storage.headers.get("Location")
                    need(type(location) is str and location != "", "bounded_storage_redirect")
                    transient_url = urllib.parse.urljoin(transient_url, location)
                    continue
                need(storage.status == 200
                     and storage.headers.get("Content-Encoding", "identity") == "identity",
                     "complete_unencoded_artifact_response")
                length = storage.headers.get("Content-Length")
                if length is not None:
                    need(re.fullmatch(r"[0-9]+", length) is not None
                         and int(length) == self.artifact["bytes"], "fixed_artifact_HTTP_size")
                self.download_body_requests += 1
                need(self.download_body_requests == 1, "no_artifact_body_retry")
                with self.store.create(target, self.artifact["bytes"]) as handle:
                    os.chmod(target, 0o600)
                    while True:
                        self.clock.check()
                        block = storage.read(LIMITS["stream_block_bytes"])
                        if not block:
                            break
                        self.downloaded_bytes += len(block)
                        need(self.downloaded_bytes <= self.artifact["bytes"], "archive_size_never_exceeded")
                        sha1.update(block)
                        sha256.update(block)
                        handle.write(block)
                    handle.flush()
                    os.fsync(handle.fileno())
                self.clock.check()
                need(self.downloaded_bytes == self.artifact["bytes"]
                     and sha256.hexdigest() == self.artifact["sha256"], "whole_fixed_archive_size_and_SHA256")
                os.chmod(target, 0o400)
                value = os.lstat(target)
                need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1
                     and value.st_size == self.downloaded_bytes, "complete_retained_archive_file")
                record.update(complete=True, downloaded_bytes=self.downloaded_bytes,
                              original_archive_verified=True)
                return dict(path=str(target), blob_sha=sha1.hexdigest(),
                            bytes=self.downloaded_bytes, sha256=sha256.hexdigest(),
                            physical=stat_value(value))
        raise RecoveryFailure("storage_redirect_count_exhausted")


def bind_metadata(values, target, artifact_expected):
    need(set(values) == {"run", "jobs", "job", "artifact"}, "four_complete_API_records")
    run, jobs, job, artifact = (values[k] for k in ("run", "jobs", "job", "artifact"))
    need(type(run["id"]) is int and run["id"] == target["run_id"]
         and type(run["run_attempt"]) is int and run["run_attempt"] == target["run_attempt"]
         and run["head_sha"] == target["head_sha"] and run["head_branch"] == target["branch"]
         and run["name"] == target["workflow_name"] and run["status"] == "completed"
         and run["conclusion"] == target["run_conclusion"] and run["event"] == target["event"],
         "exact_bound_target_run_attempt")
    workflow_paths = {target["workflow_path"], target["workflow_path"] + "@" + target["branch"],
                      target["workflow_path"] + "@refs/heads/" + target["branch"]}
    need(run["path"] in workflow_paths and run["repository"]["full_name"] == REPOSITORY
         and run["head_repository"]["full_name"] == REPOSITORY
         and type(run["repository"]["id"]) is int and run["repository"]["id"] > 0
         and run["head_repository"]["id"] == run["repository"]["id"],
         "fixed_workflow_and_nonfork_repository")
    need(type(jobs) is dict and type(jobs["total_count"]) is int and jobs["total_count"] == 1
         and type(jobs["jobs"]) is list and len(jobs["jobs"]) == 1
         and all(same(jobs["jobs"][0].get(k), job.get(k)) for k in (
             "id", "run_id", "head_sha", "head_branch", "workflow_name", "name",
             "status", "conclusion", "started_at", "completed_at", "steps")),
         "complete_attempt_specific_job_record")
    need(type(job["id"]) is int and job["id"] == target["job_id"]
         and job["run_id"] == target["run_id"] and job["head_sha"] == target["head_sha"]
         and job["head_branch"] == target["branch"] and job["workflow_name"] == target["workflow_name"]
         and job["name"] == target["job_name"] and job["status"] == "completed"
         and job["conclusion"] == target["job_conclusion"], "fixed_bound_original_job")
    need(type(artifact["id"]) is int and artifact["id"] == artifact_expected["id"]
         and artifact["name"] == artifact_expected["name"] and artifact["expired"] is False
         and type(artifact["size_in_bytes"]) is int and artifact["size_in_bytes"] == artifact_expected["bytes"]
         and artifact["digest"] == "sha256:" + artifact_expected["sha256"]
         and artifact["created_at"] == artifact_expected["created_at"]
         and artifact["expires_at"] == artifact_expected["expires_at"],
         "fixed_bound_reference_artifact_size_digest_and_liveness")
    association = artifact["workflow_run"]
    need(association["id"] == target["run_id"] and association["head_sha"] == target["head_sha"]
         and association["head_branch"] == target["branch"]
         and association["repository_id"] == run["repository"]["id"]
         and association["head_repository_id"] == run["head_repository"]["id"]
         and artifact["archive_download_url"] == "https://api.github.com" + api_paths(target, artifact_expected)["archive"],
         "new_artifact_original_run_head_repository")
    def utc(value):
        need(type(value) is str and value.endswith("Z"), "whole_API_UTC_timestamp")
        return datetime.datetime.fromisoformat(value[:-1] + "+00:00")
    need(utc(run["run_started_at"]) <= utc(artifact["created_at"]) <= utc(run["updated_at"])
         and utc(job["started_at"]) <= utc(artifact["created_at"]) <= utc(job["completed_at"]),
         "artifact_within_bound_original_attempt")
    return dict(repository=REPOSITORY, **target, artifact=dict(artifact_expected),
                metadata_only_does_not_grant_numerical_qualification=True)



class DiskStore:
    """Exclusive files under one fresh root; precharged bounded writes, no unlink."""
    def __init__(self, root):
        self.root = no_links(root)
        need(self.root.is_absolute() and self.root.resolve(strict=True) == self.root
             and self.root.is_dir(), "canonical_new_storage_root")
        self.used = 0
        self.maximum = LIMITS["disk_bytes"] - LIMITS["receipt_bytes"]
    def destination(self, path):
        path = Path(path)
        need(path.is_absolute() and path.is_relative_to(self.root) and path != self.root
             and path.resolve() == path, "file_inside_new_storage_root")
        no_links(path)
        need(not path.exists() and not path.is_symlink(), "never_replace_original_or_partial_file")
        path.parent.mkdir(parents=True, exist_ok=True)
        no_links(path.parent)
        return path
    @contextlib.contextmanager
    def create(self, path, maximum):
        path = self.destination(path)
        need(type(maximum) is int and 0 <= maximum <= LIMITS["disk_bytes"], "file_write_bound")
        owner = self
        with path.open("xb") as raw:
            os.chmod(path, 0o600)
            class Writer:
                count = 0
                def write(inner, block):
                    need(type(block) is bytes and inner.count + len(block) <= maximum
                         and owner.used + len(block) <= owner.maximum, "bounded_complete_write")
                    # Charge before each attempt; partial/failed writes cannot
                    # make later failure retention exceed the aggregate cap.
                    for offset in range(0,len(block),LIMITS["stream_block_bytes"]):
                        piece = block[offset:offset+LIMITS["stream_block_bytes"]]
                        inner.count += len(piece); owner.used += len(piece)
                        need(raw.write(piece) == len(piece), "whole_write")
                    return len(block)
                def flush(inner):
                    return raw.flush()
                def fileno(inner):
                    return raw.fileno()
            writer = Writer()
            try:
                yield writer
            finally:
                raw.flush()
                os.fsync(raw.fileno())
    def write(self, path, raw):
        need(type(raw) is bytes and len(raw) <= LIMITS["index_bytes"], "small_whole_write")
        with self.create(path, len(raw)) as handle:
            handle.write(raw)
        _, fact = read_plain(path, len(raw), identity(raw))
        return fact


def validate_original_binding(value):
    need(type(value) is dict and value.get("schema") == ORIGINAL_SCHEMA + ".input", "fixed_return_input")
    if value.get("binding_status") != "BOUND_REAL_METADATA":
        raise UnboundInput("future_actual_metadata_not_bound_no_network_or_output")
    need(set(value) == {"schema","binding_status","program","policy","limits","target","artifact",
                        "registration_source","retention_receipt_source","qualification_boundary"},
         "explicit_bound_input_fields")
    need(same(value["policy"], POLICY) and same(value["limits"], LIMITS), "fixed_sources_and_resource_caps")
    need(same(value["qualification_boundary"], dict(
        storage_only=True, execute_recovered_programs=False, reference_rerun=False,
        native_qualification=False, numerical_comparison=False, old_Control_target_reused=False,
        existing_reference_budgets_changed=False)), "storage_only_no_original_qualification")
    target, artifact = value["target"], value["artifact"]
    need(type(target) is dict and set(target) == {
        "run_id","job_id","run_attempt","head_sha","branch","workflow_path","workflow_name",
        "job_name","event","run_conclusion","job_conclusion"}, "future_target_exact_fields")
    need(all(type(target[k]) is int and target[k] > 0 for k in ("run_id","job_id","run_attempt"))
         and type(target["head_sha"]) is str and HEX40.fullmatch(target["head_sha"]) is not None,
         "future_real_target_identity")
    need(target["branch"] == POLICY["branch"]
         and target["workflow_path"] == POLICY["reference_workflow_path"]
         and target["workflow_name"] == POLICY["reference_workflow_name"]
         and target["job_name"] == POLICY["reference_job_name"]
         and target["event"] in ("push","workflow_dispatch")
         and all(type(target[k]) is str and re.fullmatch(r"[a-z_]{1,40}", target[k])
                 for k in ("run_conclusion","job_conclusion")), "fixed_original_reference_target_domain")
    need(type(artifact) is dict and set(artifact) == {
        "id","name","bytes","sha256","created_at","expires_at"}, "future_artifact_exact_fields")
    need(type(artifact["id"]) is int and artifact["id"] > 0
         and artifact["name"] == "nll252-fixed-reference-only-%d-%d"%(target["run_id"],target["run_attempt"])
         and type(artifact["bytes"]) is int and 0 < artifact["bytes"] <= LIMITS["archive_bytes"]
         and type(artifact["sha256"]) is str and HEX64.fullmatch(artifact["sha256"]) is not None,
         "real_artifact_id_size_and_mandatory_API_digest")
    for key in ("created_at","expires_at"):
        need(type(artifact[key]) is str and artifact[key].endswith("Z"), "bound_artifact_UTC")
        datetime.datetime.fromisoformat(artifact[key][:-1] + "+00:00")
    for key in ("program","registration_source","retention_receipt_source"):
        pin = value[key]
        need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"},
             "complete_fixed_source_pin")
        relative(pin["path"]); pin3(pin)
    need(same(value["program"], CARRIER_POLICY["original_program"]), "fixed_historical_consumer_source")
    return target, artifact



def validate_binding(value):
    need(type(value) is dict and value.get("schema") == SCHEMA + ".input",
         "fixed_retained_failure_input")
    if value.get("binding_status") != "BOUND_REAL_RETAINED_FAILURE_METADATA":
        raise UnboundInput("retained_failure_metadata_not_bound_no_network_or_output")
    need(set(value) == {"schema","binding_status","program","policy","limits","carrier_policy",
        "carrier_target","carrier_artifact","carrier_registration_source","qualification_boundary"},
        "exact_retained_failure_input_fields")
    need(same(value["policy"], POLICY) and same(value["limits"], LIMITS)
         and same(value["carrier_policy"], CARRIER_POLICY), "all_fixed_source_and_original_caps")
    need(same(value["carrier_target"], CARRIER_POLICY["carrier_target"])
         and same(value["carrier_artifact"], CARRIER_POLICY["carrier_artifact"]),
         "only_new_retained_failure_artifact_17899433539")
    need(value["carrier_artifact"]["id"] != CARRIER_POLICY["original_reference_artifact"]["id"],
         "old_artifact_GET_remains_closed")
    need(same(value["qualification_boundary"], dict(
        storage_only=True,execute_recovered_programs=False,reference_rerun=False,
        native_qualification=False,numerical_comparison=False,old_Control_target_reused=False,
        existing_reference_budgets_changed=False,original_artifact_GET_allowed=False,
        recovered_metadata_is_fresh_API=False)), "explicit_two_provenance_domains")
    for key in ("program","carrier_registration_source"):
        p = value[key]
        need(type(p) is dict and set(p) == {"path","blob_sha","bytes","sha256"},
             "complete_new_source_pin")
        relative(p["path"]); pin3(p)
    need(value["program"]["path"] == PROGRAM_PATH, "isolated_recovery_program_path")
    return value["carrier_target"],value["carrier_artifact"]


def registered_carrier_metadata(values, target, artifact):
    need(type(values) is dict and set(values) == {"run","jobs","artifact_list"},
         "three_genuine_carrier_run_jobs_artifact_list_bodies")
    jobs, listing = values["jobs"],values["artifact_list"]
    need(type(jobs) is dict and type(jobs.get("total_count")) is int and jobs["total_count"] == 1
         and type(jobs.get("jobs")) is list and len(jobs["jobs"]) == 1
         and jobs["jobs"][0].get("id") == target["job_id"], "one_job_from_whole_jobs_body")
    need(type(listing) is dict and set(listing) == {"total_count","artifacts"}
         and type(listing["total_count"]) is int and listing["total_count"] == 1
         and type(listing["artifacts"]) is list and len(listing["artifacts"]) == 1,
         "one_artifact_from_whole_artifact_list")
    derived = dict(run=values["run"],jobs=jobs,job=jobs["jobs"][0],artifact=listing["artifacts"][0])
    bound = bind_metadata(derived,target,artifact)
    return dict(binding=bound,
        job_object_is_projection_of_whole_jobs=True,
        artifact_object_is_projection_of_whole_artifact_list=True,
        independent_registration_job_endpoint_observed=False,
        independent_registration_artifact_endpoint_observed=False)


def original_projection_admission(list_raw, proof_raw, artifact_raw, original_value, metadata_pins):
    projection = decode(proof_raw)
    need(projection["schema"] == "heptatorch.reference-artifact.complete-original-list-object-projection.v1"
         and projection["status"] == "EXACT_ORIGINAL_ARTIFACT_OBJECT_BYTE_SPAN",
         "original_artifact_projection_schema")
    need(same(projection["whole_original_API_response"],CARRIER_POLICY["original_artifact_list"])
         and same(projection["object"],metadata_pins["artifact"])
         and projection["source_url"] == "https://api.github.com/repos/"+REPOSITORY+
             "/actions/runs/%d/artifacts?per_page=100"%original_value["target"]["run_id"],
         "complete_original_artifact_list_and_object_sources")
    need(projection["raw_object_reencoded"] is False and projection["object_is_complete"] is True
         and projection["whole_parent_preserved"] is True
         and projection["independent_individual_endpoint_response_observed"] is False
         and projection["unsupported_individual_endpoint"]["retry_or_endpoint_bypass"] is False,
         "original_artifact_projection_not_independent_endpoint")
    selection,span = projection["selection"],projection["span"]
    need(set(selection) == {"total_count","array_length","artifact_id","artifact_name","root_key","ordinal"}
         and selection["root_key"] == "artifacts" and type(selection["ordinal"]) is int
         and selection["ordinal"] == 0 and type(selection["total_count"]) is int
         and type(selection["array_length"]) is int and selection["total_count"] == selection["array_length"] == 1
         and selection["artifact_id"] == original_value["artifact"]["id"]
         and selection["artifact_name"] == original_value["artifact"]["name"],
         "original_unique_artifact_selection")
    need(set(span) == {"start_utf16","end_utf16","start_byte","end_byte","bytes"}
         and all(type(span[k]) is int and span[k] >= 0 for k in span), "original_exact_byte_span")
    start,end = span["start_byte"],span["end_byte"]
    need(0 <= start < end <= len(list_raw) and span["bytes"] == end-start
         and list_raw[start:end] == artifact_raw and len(artifact_raw) == metadata_pins["artifact"]["bytes"] == span["bytes"]
         and list_raw.count(artifact_raw) == 1, "original_raw_object_span_without_reserialization")
    need(len(list_raw[:start].decode("utf-8").encode("utf-16-le"))//2 == span["start_utf16"]
         and len(list_raw[:end].decode("utf-8").encode("utf-16-le"))//2 == span["end_utf16"],
         "original_UTF16_and_byte_offsets")
    listing,artifact = decode(list_raw),decode(artifact_raw)
    need(type(listing) is dict and set(listing) == {"total_count","artifacts"}
         and type(listing["total_count"]) is int and listing["total_count"] == 1
         and type(listing["artifacts"]) is list and len(listing["artifacts"]) == 1
         and type(listing["artifacts"][0]) is dict and same(listing["artifacts"][0],artifact),
         "complete_original_parent_object_equality")
    need(artifact["id"] == original_value["artifact"]["id"]
         and artifact["name"] == original_value["artifact"]["name"]
         and artifact["size_in_bytes"] == original_value["artifact"]["bytes"]
         and artifact["digest"] == "sha256:"+original_value["artifact"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == original_value["target"]["run_id"]
         and artifact["workflow_run"]["head_sha"] == original_value["target"]["head_sha"],
         "original_projected_artifact_authority")
    return dict(parent=identity(list_raw),proof=identity(proof_raw),object=identity(artifact_raw),
        complete_original_byte_span=dict(span),raw_bytes_reencoded=False,
        independent_original_artifact_endpoint_response_claimed=False)



def source_file(repository, pin, maximum):
    relative(pin["path"])
    return read_plain(no_links(repository / pin["path"]), maximum, pin)


def load_authorities(repository):
    records = {}
    for kind in ("reference_input","plan","wheel_anchor"):
        raw, fact = source_file(repository, POLICY[kind], LIMITS["index_bytes"])
        records[kind] = dict(raw=raw, fact=fact, value=decode(raw))
    original = records["reference_input"]["value"]
    need(original["schema"] == "heptatorch.nll252.fixed-reference-only.input.v1"
         and original["reference_only"] is True and original["native_qualification"] is False
         and same(original["files"], POLICY["source20"])
         and same(original["program"], POLICY["reference_program"])
         and same(original["retention"], POLICY["reference_retention"]),
         "original_fixed_reference_input_twenty_sources")
    plan = records["plan"]["value"]
    need(type(plan["cases"]) is list and len(plan["cases"]) == 252, "original_PLAN_252")
    case_ids = [row["id"] for row in plan["cases"]]
    need(len(set(case_ids)) == 252 and all(
        type(name) is str and len(relative(name).parts) == 1 for name in case_ids),
        "original_252_unique_case_names")
    wheel = records["wheel_anchor"]["value"]
    need(wheel["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1"
         and wheel["member_count"] == 13337 and wheel["file_count"] == 12568
         and wheel["directory_count"] == 769, "fixed_official_wheel_member_source")
    excluded = wheel["captured_core_members"]["original-wheel-RECORD"]
    immutable = {name: row for name,row in wheel["members"].items()
                 if row["kind"] == "file" and name != excluded}
    need(len(immutable) == POLICY["snapshot_members"]
         and sum(row["bytes"] for row in immutable.values()) == POLICY["snapshot_bytes"],
         "complete_fixed_snapshot_descriptor_domain")
    for name,row in immutable.items():
        relative(name)
        need(type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o7777
             and type(row["sha256"]) is str and HEX64.fullmatch(row["sha256"]) is not None,
             "immutable_member_anchor")
    return dict(records=records, case_ids=case_ids, immutable=immutable)



def registered_metadata(values, target, artifact):
    need(type(values) is dict and set(values) == {"run","jobs","artifact"},
         "three_genuine_original_registration_API_bodies")
    jobs = values["jobs"]
    need(type(jobs) is dict and jobs.get("total_count") == 1
         and type(jobs.get("jobs")) is list and len(jobs["jobs"]) == 1
         and jobs["jobs"][0].get("id") == target["job_id"],
         "unique_exact_job_from_complete_original_jobs_body")
    derived = dict(values)
    derived["job"] = jobs["jobs"][0]
    # This object is an explicit projection of the raw jobs body, never a
    # separately acquired raw job response. Fresh consumer API reads remain four.
    return bind_metadata(derived,target,artifact)


def bind_original_reference(repository):
    input_raw,input_fact = source_file(repository,CARRIER_POLICY["original_input"],LIMITS["index_bytes"])
    value = decode(input_raw)
    target,artifact = validate_original_binding(value)
    need(same(target,CARRIER_POLICY["original_reference_target"])
         and same(artifact,CARRIER_POLICY["original_reference_artifact"])
         and same(value["registration_source"],CARRIER_POLICY["original_registry"])
         and same(value["retention_receipt_source"],CARRIER_POLICY["original_retention"]),
         "unchanged_original_reference_binding")
    program_raw,program_fact = source_file(repository,value["program"],LIMITS["index_bytes"])
    registration_raw, registration_fact = source_file(
        repository, value["registration_source"], LIMITS["index_bytes"])
    registration = decode(registration_raw)
    need(type(registration) is dict and set(registration) == {
        "schema","repository","target","artifact","reference_authorities","metadata_source_pins",
        "qualification_claimed"}, "explicit_future_registration_schema")
    need(registration["schema"] == ORIGINAL_SCHEMA + ".actual-original-binding"
         and registration["repository"] == REPOSITORY and same(registration["target"],target)
         and same(registration["artifact"],artifact) and registration["qualification_claimed"] is False
         and same(registration["reference_authorities"],{
             name: POLICY[name] for name in (
                 "reference_program","reference_input","reference_workflow","reference_retention")}),
         "future_original_reference_registration")
    pins = registration["metadata_source_pins"]
    need(type(pins) is dict and set(pins) == {"run","jobs","artifact"},
         "three_genuine_registration_API_raw_pins")
    registered = []
    for kind in ("run","jobs","artifact"):
        raw, fact = source_file(repository, pins[kind], LIMITS["api_response_bytes"])
        registered.append((kind,raw,fact))
    registered_metadata({kind:decode(raw) for kind,raw,_ in registered},target,artifact)
    receipt_raw, receipt_fact = source_file(
        repository, value["retention_receipt_source"], LIMITS["retention_bytes"])
    receipt = decode(receipt_raw)
    need(receipt["schema"] == "heptatorch.nll252.reference-only.retention-receipt.v1"
         and receipt["status"] in (
             "SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER","SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER")
         and receipt["entire_archive_readback_verified"] is True
         and receipt["console_is_complete_payload"] is False
         and receipt["native_qualification"] is False
         and receipt["numerical_comparison_performed"] is False
         and receipt["full_PyTorch_qualification"] is False, "complete_saved_original_retention_receipt")
    inner, index = receipt["archive"], receipt["complete_member_index"]
    pin3(inner); pin3(index)
    need(0 < inner["bytes"] <= LIMITS["inner_archive_bytes"]
         and 0 < index["bytes"] <= LIMITS["index_bytes"], "original_carrier_and_index_bounds")
    original_retained = PurePosixPath(inner["path"]).parent
    need(str(PurePosixPath(inner["path"])) == inner["path"] and original_retained.is_absolute()
         and PurePosixPath(inner["path"]).name == "reference-originals.tar.gz"
         and PurePosixPath(index["path"]).parent == original_retained
         and PurePosixPath(index["path"]).name == "INDEX.json"
         and original_retained.name == "nll252-reference-retained-%d-%d"%(
             target["run_id"],target["run_attempt"]), "fixed_original_retained_sibling_paths")
    authorities = load_authorities(repository)
    metadata_pins = registration["metadata_source_pins"]
    by_kind = {kind:raw for kind,raw,_ in registered}
    list_raw,list_fact = source_file(repository,CARRIER_POLICY["original_artifact_list"],LIMITS["api_response_bytes"])
    proof_raw,proof_fact = source_file(repository,CARRIER_POLICY["original_artifact_projection"],LIMITS["api_response_bytes"])
    projection = original_projection_admission(list_raw,proof_raw,by_kind["artifact"],value,metadata_pins)
    expected_outer = {"reference-originals.tar.gz":pin3(inner),
                      "INDEX.json":pin3(index),"RETENTION.json":identity(receipt_raw)}
    return dict(value=value,target=target,artifact=artifact,input_raw=input_raw,input_fact=input_fact,
        program_fact=program_fact,registration_raw=registration_raw,registration_fact=registration_fact,
        registered=registered,receipt_raw=receipt_raw,receipt_fact=receipt_fact,receipt=receipt,
        authorities=authorities,expected_outer=expected_outer,
        original_artifact_projection=projection,
        original_projection_sources=[list_fact,proof_fact])


def retained_member_contract(failure_raw, receipt_raw, original_target, original_artifact):
    need(same(identity(failure_raw),pin3(CARRIER_POLICY["failure_source"]))
         and same(identity(receipt_raw),pin3(CARRIER_POLICY["original_retention"])),
         "complete_fixed_original_failure_and_retention_bytes")
    failure,receipt = decode(failure_raw),decode(receipt_raw)
    need(failure["schema"] == ORIGINAL_SCHEMA+".failure"
         and failure["status"] == "INCOMPLETE_FIXED_REFERENCE_ARTIFACT_RETURN"
         and failure["error"] == "complete_original_retainer_member_order"
         and failure["complete_raw_return_packet_set"] is False
         and failure["whole_archive_already_verified"] is False
         and failure["tar_summary"] is None
         and failure["partial_original_files_are_preserved_not_promoted"] is True
         and failure["native_qualification"] is False
         and failure["numerical_comparison_performed"] is False
         and failure["original_reference_worker_not_executed"] is True,
         "exact_original_order_failure_not_upgraded")
    archive = failure["archive"]
    pin3(archive)
    need(archive["bytes"] == original_artifact["bytes"] and archive["sha256"] == original_artifact["sha256"],
         "original_downloaded_ZIP_identity")
    recorded = PurePosixPath(archive["path"])
    need(recorded.is_absolute() and str(recorded) == archive["path"] and ".." not in recorded.parts
         and recorded.name == "artifact.zip"
         and recorded.parent.name == "reference-artifact-return-%d-%d"%(
             CARRIER_POLICY["carrier_target"]["run_id"],CARRIER_POLICY["carrier_target"]["run_attempt"]),
         "recorded_original_producer_output_path_only")
    network = failure["network"]
    need(network["archive_GETs"] == network["archive_body_GETs"] == 1
         and network["downloaded_bytes"] == archive["bytes"],
         "original_download_completed_before_order_failure")
    records = network["safe_request_records"]
    need(type(records) is list and len(records) == 6, "fixed_original_request_record_count")
    paths = api_paths(original_target,original_artifact)
    expected = {"artifact.zip":pin3(archive),"FAILURE.json":identity(failure_raw),
        "outer/INDEX.json":pin3(receipt["complete_member_index"]),
        "outer/RETENTION.json":identity(receipt_raw),
        "outer/reference-originals.tar.gz":pin3(receipt["archive"])}
    for ordinal,kind in enumerate(("run","jobs","job","artifact")):
        row = records[ordinal]
        need(row["method"] == "GET" and row["api_path"] == paths[kind]
             and row["authorization_host"] == "api.github.com"
             and row["status"] == 200 and row["complete"] is True,
             "fixed_historical_complete_API_record")
        expected["metadata/"+kind+".json"] = pin3(row["response_identity"])
    need(records[4]["api_path"] == paths["archive"] and records[4]["status"] == 302
         and records[4]["complete"] is True
         and records[5]["authorization_sent"] is False and records[5]["signed_URL_saved"] is False
         and records[5]["status"] == 200 and records[5]["complete"] is True
         and records[5]["original_archive_verified"] is True
         and records[5]["downloaded_bytes"] == archive["bytes"], "historical_one_download_record_only")
    need(same(expected,CARRIER_POLICY["expected_members"]) and len(expected) == 9
         and sum(p["bytes"] for p in expected.values()) == CARRIER_POLICY["expected_member_bytes"],
         "nine_fixed_expected_members_not_an_observation")
    return dict(expected=expected,failure=failure,old_original_archive_GETs_in_this_task=0,
                original_recorded_output=str(recorded.parent),source_only_member_prediction=True)


def bind(args):
    repository = no_links(args.repository)
    need(repository.is_absolute() and repository.resolve(strict=True) == repository
         and Path.cwd().resolve(strict=True) == repository, "canonical_repository_cwd")
    input_raw,input_fact = read_plain(no_links(args.input),LIMITS["index_bytes"])
    need(input_fact["sha256"] == args.input_sha256,"whole_new_input_sha256")
    value = decode(input_raw)
    carrier_target,carrier_artifact = validate_binding(value)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.dont_write_bytecode and sys.flags.optimize == 0,
         "fixed_CPython312_isolated_no_site_no_bytecode_assertions")
    need(Path(__file__).resolve(strict=True) == repository/PROGRAM_PATH, "actual_isolated_recovery_program")
    program_raw,program_fact = source_file(repository,value["program"],LIMITS["index_bytes"])
    registration_raw,registration_fact = source_file(
        repository,value["carrier_registration_source"],LIMITS["index_bytes"])
    registration = decode(registration_raw)
    source_authorities = {k:CARRIER_POLICY[k] for k in (
        "original_input","original_program","original_registry","original_retention",
        "original_artifact_list","original_artifact_projection","failure_source","observation_source","producer_workflow")}
    need(type(registration) is dict and set(registration) == {
        "schema","repository","target","artifact","source_authorities","metadata_source_pins","qualification_claimed"},
        "new_carrier_registration_exact_fields")
    need(registration["schema"] == SCHEMA+".actual-retained-carrier-binding"
         and registration["repository"] == REPOSITORY
         and same(registration["target"],carrier_target) and same(registration["artifact"],carrier_artifact)
         and same(registration["source_authorities"],source_authorities)
         and registration["qualification_claimed"] is False, "fixed_new_carrier_registration")
    pins = registration["metadata_source_pins"]
    need(type(pins) is dict and set(pins) == {"run","jobs","artifact_list"},
         "three_complete_raw_registration_sources")
    registered = []
    for kind in ("run","jobs","artifact_list"):
        raw,fact = source_file(repository,pins[kind],LIMITS["api_response_bytes"])
        registered.append((kind,raw,fact))
    registered_projection = registered_carrier_metadata(
        {kind:decode(raw) for kind,raw,_ in registered},carrier_target,carrier_artifact)
    original = bind_original_reference(repository)
    failure_raw,failure_fact = source_file(repository,CARRIER_POLICY["failure_source"],LIMITS["receipt_bytes"])
    member_contract = retained_member_contract(failure_raw,original["receipt_raw"],original["target"],original["artifact"])
    observation_raw,observation_fact = source_file(
        repository,CARRIER_POLICY["observation_source"],LIMITS["index_bytes"])
    observation = decode(observation_raw)
    observed = observation["selected_artifact"]
    need(observation["metadata_is_parsed_API_object_not_raw_HTTP"] is True
         and observation["original_ZIP_presence_is_not_yet_physically_observed_in_new_artifact"] is True
         and observed["id"] == carrier_artifact["id"] and observed["name"] == carrier_artifact["name"]
         and observed["size_in_bytes"] == carrier_artifact["bytes"]
         and observed["digest"] == "sha256:"+carrier_artifact["sha256"],
         "original_parsed_observation_not_raw_registration_authority")
    workflow_raw,workflow_fact = source_file(repository,CARRIER_POLICY["producer_workflow"],LIMITS["index_bytes"])
    environment = {key:os.environ.get(key) for key in (
        "GITHUB_REPOSITORY","GITHUB_WORKSPACE","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_SHA","GITHUB_JOB")}
    need(environment["GITHUB_REPOSITORY"] == REPOSITORY
         and environment["GITHUB_JOB"] == CARRIER_POLICY["recovery_job_name"]
         and all(type(environment[k]) is str and re.fullmatch(r"[1-9][0-9]*",environment[k])
                 for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT"))
         and type(environment["GITHUB_SHA"]) is str and HEX40.fullmatch(environment["GITHUB_SHA"]) is not None,
         "new_recovery_job_identity")
    workspace = no_links(Path(environment["GITHUB_WORKSPACE"]))
    need(workspace.is_absolute() and workspace.resolve(strict=True) == workspace
         and repository == workspace/CARRIER_POLICY["recovery_checkout"]
         and int(environment["GITHUB_RUN_ID"]) not in (carrier_target["run_id"],original["target"]["run_id"]),
         "distinct_current_recovery_and_two_historical_runs")
    output = no_links(args.output)
    need(output == workspace/(CARRIER_POLICY["recovery_output_prefix"]+
         environment["GITHUB_RUN_ID"]+"-"+environment["GITHUB_RUN_ATTEMPT"])
         and output.resolve() == output and not output.exists(), "fresh_exact_recovery_output")
    return dict(repository=repository,value=value,program_fact=program_fact,input_raw=input_raw,input_fact=input_fact,
        carrier_target=carrier_target,carrier_artifact=carrier_artifact,
        registration_raw=registration_raw,registration_fact=registration_fact,registered=registered,
        registered_projection=registered_projection,original=original,failure_raw=failure_raw,failure_fact=failure_fact,
        member_contract=member_contract,observation_fact=observation_fact,workflow_fact=workflow_fact,
        environment=environment,output=output)



class StreamIdentity:
    def __init__(self, size):
        need(type(size) is int and size >= 0, "declared_stream_size")
        self.expected, self.count = size, 0
        self.git = hashlib.sha1(b"blob "+str(size).encode("ascii")+b"\0", usedforsecurity=False)
        self.sha = hashlib.sha256()
    def add(self, raw):
        need(type(raw) is bytes and self.count+len(raw) <= self.expected, "stream_never_exceeds_size")
        self.count += len(raw); self.git.update(raw); self.sha.update(raw)
    def finish(self, expected=None):
        need(self.count == self.expected, "complete_stream_EOF_size")
        value = dict(blob_sha=self.git.hexdigest(), bytes=self.count, sha256=self.sha.hexdigest())
        if expected is not None:
            need(same(value,pin3(expected)), "complete_stream_three_identity")
        return value


def verify_zip_compressed(physical, item, clock, central_start):
    """Independent bounded check of the entire declared compressed member stream."""
    physical.seek(item.header_offset)
    header = physical.read(30)
    need(len(header) == 30 and header[:4] == b"PK\x03\x04", "complete_local_ZIP_header")
    fields = struct.unpack("<4s5H3I2H",header)
    flags,method,name_bytes,extra_bytes = fields[2],fields[3],fields[-2],fields[-1]
    need(flags == item.flag_bits and method == item.compress_type,
         "local_and_central_ZIP_flags_method")
    name = physical.read(name_bytes)
    extra = physical.read(extra_bytes)
    need(len(name) == name_bytes and len(extra) == extra_bytes
         and name.decode("utf-8" if flags & 0x800 else "cp437") == item.filename,
         "complete_original_local_ZIP_name")
    start = physical.tell()
    need(start+item.compress_size <= central_start, "compressed_member_inside_ZIP_body")
    decoder = zlib.decompressobj(-zlib.MAX_WBITS) if method == zipfile.ZIP_DEFLATED else None
    left, count, crc = item.compress_size, 0, 0
    while left:
        clock.check()
        data = physical.read(min(left,LIMITS["stream_block_bytes"]))
        need(bool(data), "complete_compressed_ZIP_member")
        left -= len(data)
        if decoder is None:
            decoded = data
            count += len(decoded); crc = zlib.crc32(decoded,crc)
            need(count <= item.file_size, "bounded_stored_ZIP_member")
        else:
            while True:
                clock.check()
                decoded = decoder.decompress(data,LIMITS["stream_block_bytes"])
                data = decoder.unconsumed_tail
                count += len(decoded); crc = zlib.crc32(decoded,crc)
                need(count <= item.file_size, "bounded_DEFLATE_member")
                need(not decoder.unused_data, "no_trailing_compressed_member_bytes")
                if not data and (decoder.eof or len(decoded) < LIMITS["stream_block_bytes"]):
                    break
            need(not decoder.eof or left == 0, "no_declared_data_after_DEFLATE_EOF")
    need(decoder is None or decoder.eof and not decoder.unused_data
         and not decoder.unconsumed_tail, "complete_DEFLATE_EOF")
    need(count == item.file_size and crc & 0xffffffff == item.CRC,
         "independent_compressed_stream_size_CRC")
    return dict(compressed_bytes=item.compress_size,bytes=count,CRC32=crc & 0xffffffff,
                full_compressed_stream_EOF=True)


def retained_failure_zip(archive_path, expected, store, clock):
    need(type(expected) is dict and set(expected) == set(CARRIER_POLICY["expected_members"])
         and len(expected) == 9, "exact_nine_fixed_retained_failure_files")
    need(sum(pin3(p)["bytes"] for p in expected.values()) <= LIMITS["archive_bytes"],
         "bounded_complete_retained_failure_payloads")
    source = no_links(archive_path)
    with source.open("rb") as physical:
        before = os.fstat(physical.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 < before.st_size <= LIMITS["archive_bytes"], "bounded_retained_ZIP")
        # Reject appended bytes/ZIP comments. Only the nine original failure-output
        # paths are admitted; no generic extraction or optional extra members.
        need(before.st_size >= 22, "ZIP_end_record_exists")
        physical.seek(-22,2)
        tail = physical.read(22)
        need(tail[:4] == b"PK\x05\x06" and tail[-2:] == b"\0\0", "ZIP_physical_EOF_no_comment")
        physical.seek(0)
        rows, seen, offsets = [], set(), set()
        with zipfile.ZipFile(physical,"r") as archive:
            infos = archive.infolist()
            need(len(infos) == 9, "exact_retained_failure_ZIP_nine_members")
            for item in infos:
                clock.check()
                name = item.filename
                need(item.orig_filename == name and name in expected and name not in seen
                     and not item.is_dir() and str(relative(name)) == name,
                     "exact_unique_outer_names")
                seen.add(name)
                mode = item.external_attr >> 16
                need(stat.S_IFMT(mode) in (0,stat.S_IFREG) and not stat.S_ISLNK(mode)
                     and item.flag_bits & 1 == 0 and item.compress_type in (
                         zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),
                     "regular_unencrypted_supported_ZIP_member")
                need(type(item.header_offset) is int and item.header_offset >= 0
                     and item.header_offset not in offsets and item.header_offset < archive.start_dir
                     and item.file_size == pin3(expected[name])["bytes"]
                     and 0 <= item.compress_size <= before.st_size, "ZIP_fixed_size_and_header")
                offsets.add(item.header_offset)
            need(seen == set(expected) and min(offsets) == 0, "whole_fixed_ZIP_no_prefix")
            for item in sorted(infos,key=lambda x:x.header_offset):
                clock.check()
                wanted = expected[item.filename]
                target = store.root / "retained-failure" / item.filename
                digest, crc = StreamIdentity(wanted["bytes"]), 0
                with archive.open(item,"r") as original, store.create(target,wanted["bytes"]) as out:
                    while True:
                        clock.check()
                        block = original.read(LIMITS["stream_block_bytes"])
                        if not block: break
                        digest.add(block); crc = zlib.crc32(block,crc); out.write(block)
                got = digest.finish(wanted)
                compressed_check = verify_zip_compressed(physical,item,clock,archive.start_dir)
                need(crc & 0xffffffff == item.CRC, "complete_ZIP_member_CRC")
                fact = os.lstat(target)
                need(stat.S_ISREG(fact.st_mode) and fact.st_nlink == 1
                     and fact.st_size == got["bytes"], "whole_outer_member_file")
                rows.append(dict(member=item.filename,identity=got,path=str(target),
                    mode=stat.S_IMODE(fact.st_mode),physical=stat_value(fact),
                    CRC32=item.CRC,compression=item.compress_type,
                    compressed_bytes=item.compress_size,header_offset=item.header_offset,
                    compressed_stream_check=compressed_check))
        need(same(stat_value(before),stat_value(os.fstat(physical.fileno()))), "ZIP_carrier_stable")
    return dict(files=rows, all_nine_members_read=True, all_CRC_complete=True,
                physical_EOF=True, no_extraction_paths_from_untrusted_names=True,
                original_member_set_now_observed_by_complete_decode=True)



def outer_zip(archive_path, expected, store, clock):
    need(type(expected) is dict and set(expected) == {
        "reference-originals.tar.gz","INDEX.json","RETENTION.json"}, "three_fixed_outer_files")
    source = no_links(archive_path)
    with source.open("rb") as physical:
        before = os.fstat(physical.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 < before.st_size <= LIMITS["archive_bytes"], "bounded_retained_ZIP")
        # Reject appended bytes/ZIP comments. Github upload-artifact emits a ZIP
        # with three root-relative ordinary entries; this is not a general extractor.
        need(before.st_size >= 22, "ZIP_end_record_exists")
        physical.seek(-22,2)
        tail = physical.read(22)
        need(tail[:4] == b"PK\x05\x06" and tail[-2:] == b"\0\0", "ZIP_physical_EOF_no_comment")
        physical.seek(0)
        rows, seen, offsets = [], set(), set()
        with zipfile.ZipFile(physical,"r") as archive:
            infos = archive.infolist()
            need(len(infos) == 3, "exact_outer_ZIP_three_members")
            for item in infos:
                clock.check()
                name = item.filename
                need(item.orig_filename == name and name in expected and name not in seen
                     and not item.is_dir() and str(relative(name)) == name,
                     "exact_unique_outer_names")
                seen.add(name)
                mode = item.external_attr >> 16
                need(stat.S_IFMT(mode) in (0,stat.S_IFREG) and not stat.S_ISLNK(mode)
                     and item.flag_bits & 1 == 0 and item.compress_type in (
                         zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),
                     "regular_unencrypted_supported_ZIP_member")
                need(type(item.header_offset) is int and item.header_offset >= 0
                     and item.header_offset not in offsets and item.header_offset < archive.start_dir
                     and item.file_size == pin3(expected[name])["bytes"]
                     and 0 <= item.compress_size <= before.st_size, "ZIP_fixed_size_and_header")
                offsets.add(item.header_offset)
            need(seen == set(expected) and min(offsets) == 0, "whole_fixed_ZIP_no_prefix")
            for item in sorted(infos,key=lambda x:x.header_offset):
                clock.check()
                wanted = expected[item.filename]
                target = store.root / "outer" / item.filename
                digest, crc = StreamIdentity(wanted["bytes"]), 0
                with archive.open(item,"r") as original, store.create(target,wanted["bytes"]) as out:
                    while True:
                        clock.check()
                        block = original.read(LIMITS["stream_block_bytes"])
                        if not block: break
                        digest.add(block); crc = zlib.crc32(block,crc); out.write(block)
                got = digest.finish(wanted)
                compressed_check = verify_zip_compressed(physical,item,clock,archive.start_dir)
                need(crc & 0xffffffff == item.CRC, "complete_ZIP_member_CRC")
                fact = os.lstat(target)
                need(stat.S_ISREG(fact.st_mode) and fact.st_nlink == 1
                     and fact.st_size == got["bytes"], "whole_outer_member_file")
                rows.append(dict(member=item.filename,identity=got,path=str(target),
                    mode=stat.S_IMODE(fact.st_mode),physical=stat_value(fact),
                    CRC32=item.CRC,compression=item.compress_type,
                    compressed_bytes=item.compress_size,header_offset=item.header_offset,
                    compressed_stream_check=compressed_check))
        need(same(stat_value(before),stat_value(os.fstat(physical.fileno()))), "ZIP_carrier_stable")
    return dict(files=rows, all_three_members_read=True, all_CRC_complete=True,
                physical_EOF=True, no_extraction_paths_from_untrusted_names=True)


class GzipStream:
    """One gzip stream, bounded output chunks, complete CRC/trailer and physical EOF."""
    def __init__(self, path, expected, clock):
        self.path, self.expected, self.clock = Path(path),pin3(expected),clock
        self.file = self.path.open("rb")
        self.before = os.fstat(self.file.fileno())
        need(stat.S_ISREG(self.before.st_mode) and self.before.st_nlink == 1
             and self.before.st_size == self.expected["bytes"], "whole_inner_carrier_file")
        self.digest = StreamIdentity(self.expected["bytes"])
        self.decoder = zlib.decompressobj(16+zlib.MAX_WBITS)
        self.pending = b""
        self.need_input = True
        self.buffer = bytearray()
        self.decoded = 0
        self.finished = False
    def _pump(self):
        self.clock.check()
        if self.finished: return
        if self.need_input:
            self.pending = self.file.read(LIMITS["stream_block_bytes"])
            need(self.pending != b"", "complete_gzip_trailer_required")
            self.digest.add(self.pending)
        raw = self.decoder.decompress(self.pending, LIMITS["stream_block_bytes"])
        self.pending = self.decoder.unconsumed_tail
        self.need_input = not self.pending and len(raw) < LIMITS["stream_block_bytes"]
        self.decoded += len(raw)
        need(self.decoded <= LIMITS["tar_decoded_bytes"], "bounded_full_tar_decoding")
        self.buffer.extend(raw)
        if self.decoder.eof:
            need(not self.decoder.unused_data and not self.pending
                 and self.file.read(1) == b"", "single_gzip_stream_no_trailing_or_concatenated_data")
            self.digest.finish(self.expected)
            need(same(stat_value(self.before),stat_value(os.fstat(self.file.fileno()))),
                 "complete_inner_carrier_stable")
            self.finished = True
    def read(self, size):
        need(type(size) is int and 0 < size <= LIMITS["stream_block_bytes"], "bounded_gzip_read")
        while len(self.buffer) < size and not self.finished:
            self._pump()
        count = min(size,len(self.buffer))
        raw = bytes(self.buffer[:count]); del self.buffer[:count]
        return raw
    def exact(self, size):
        need(type(size) is int and 0 <= size <= LIMITS["max_tar_header_bytes"], "bounded_exact_tar_header")
        out = bytearray()
        while len(out) < size:
            block = self.read(min(LIMITS["stream_block_bytes"],size-len(out)))
            need(bool(block), "truncated_tar_record")
            out.extend(block)
        return bytes(out)
    def close(self):
        self.file.close()


def pax_fields(raw):
    need(type(raw) is bytes and 0 < len(raw) <= LIMITS["max_tar_header_bytes"], "bounded_local_PAX")
    fields, offset = {}, 0
    while offset < len(raw):
        space = raw.find(b" ",offset)
        need(space > offset and space-offset <= 12, "PAX_decimal_length")
        token = raw[offset:space]
        need(re.fullmatch(rb"[1-9][0-9]*",token) is not None, "canonical_PAX_length")
        end = offset+int(token)
        need(space < end <= len(raw) and raw[end-1:end] == b"\n", "whole_PAX_record")
        record = raw[space+1:end-1]
        need(b"=" in record, "PAX_key_value")
        key,value = record.split(b"=",1)
        key,value = key.decode("utf-8"),value.decode("utf-8")
        need(key in ("path","uid","gid","size","mtime") and key not in fields,
             "only_original_TarInfo_local_PAX_fields")
        fields[key] = value; offset = end
    need(offset == len(raw), "complete_PAX_bytes")
    return fields


def tar_info(header, pax):
    need(len(header) == 512, "complete_tar_header")
    try:
        info = tarfile.TarInfo.frombuf(header,"utf-8","strict")
    except (tarfile.TarError,ValueError,UnicodeError) as error:
        raise RecoveryFailure("tar_header_checksum_or_format") from error
    if pax:
        need(info.type in (tarfile.REGTYPE,tarfile.AREGTYPE), "PAX_only_precedes_original_regular_file")
        for key,value in pax.items():
            if key == "path":
                info.name = value
            else:
                need(re.fullmatch(r"0|[1-9][0-9]*",value) is not None, "exact_nonnegative_PAX_integer")
                setattr(info,key,int(value))
    return info


def consume_tar(path, index_raw, rows, selected, store, clock, inner_identity):
    stream = GzipStream(path,inner_identity,clock)
    index_identity = identity(index_raw)
    expected = list(rows) + [dict(member="INDEX.json",**index_identity,mode=0o600,uid=0,gid=0)]
    seen, result, ordinal, header_count = set(), [], 0, 0
    pending_pax = None
    payload_total, pax_total = 0, 0
    try:
        while True:
            header = stream.exact(512)
            if header == b"\0"*512:
                need(pending_pax is None and stream.exact(512) == b"\0"*512,
                     "two_complete_tar_end_blocks")
                while True:
                    block = stream.read(LIMITS["stream_block_bytes"])
                    if not block: break
                    need(not any(block), "tar_tail_contains_only_zero_padding")
                need(stream.finished and ordinal == len(expected)
                     and stream.decoded % 10240 == 0, "all_members_and_gzip_EOF")
                break
            header_count += 1
            need(header_count <= 2*(LIMITS["max_tar_members"]+1), "bounded_tar_header_count")
            info = tar_info(header,None)
            if info.type == tarfile.XHDTYPE:
                need(pending_pax is None and 0 < info.size <= LIMITS["max_tar_header_bytes"],
                     "one_bounded_local_PAX_before_member")
                raw = stream.exact(info.size)
                padding = (-info.size)%512
                need(stream.exact(padding) == b"\0"*padding, "zero_PAX_padding")
                pending_pax = pax_fields(raw); pax_total += len(raw)
                need(pax_total <= 16777216, "bounded_all_PAX_metadata")
                continue
            info = tar_info(header,pending_pax); pending_pax = None
            need(ordinal < len(expected), "no_unindexed_tar_member")
            wanted = expected[ordinal]
            name = str(relative(info.name))
            need(name == wanted["member"] and name not in seen
                 and info.type in (tarfile.REGTYPE,tarfile.AREGTYPE)
                 and not info.linkname and not info.sparse, "exact_ordered_regular_tar_members")
            need(info.size == wanted["bytes"] and info.mode == wanted["mode"]
                 and info.uid == wanted["uid"] and info.gid == wanted["gid"]
                 and info.mtime == 0 and info.uname == "" and info.gname == "",
                 "original_member_size_mode_uid_gid_and_fixed_mtime")
            need(info.size <= LIMITS["member_bytes"], "individual_tar_member_bound")
            payload_total += info.size
            need(payload_total <= LIMITS["tar_payload_bytes"], "all_tar_payload_bound")
            digest = StreamIdentity(info.size)
            target = store.root / "members" / Path(*relative(name).parts)
            keep = name in selected
            context = store.create(target,info.size) if keep else contextlib.nullcontext(None)
            embedded_index = bytearray() if name == "INDEX.json" else None
            with context as output:
                remaining = info.size
                while remaining:
                    clock.check()
                    block = stream.read(min(remaining,LIMITS["stream_block_bytes"]))
                    need(bool(block), "whole_tar_member_payload")
                    digest.add(block); remaining -= len(block)
                    if output is not None: output.write(block)
                    if embedded_index is not None: embedded_index.extend(block)
            got = digest.finish(wanted)
            padding = (-info.size)%512
            need(stream.exact(padding) == b"\0"*padding, "zero_original_tar_member_padding")
            if embedded_index is not None:
                need(bytes(embedded_index) == index_raw, "inner_INDEX_exact_original_outer_INDEX_bytes")
            row = dict(member=name,identity=got,original_mode=info.mode,
                       original_uid=info.uid,original_gid=info.gid,
                       payload_read_in_full=True,raw_retained_for_return=keep)
            if keep:
                current = os.lstat(target)
                need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1
                     and current.st_size == info.size, "returned_original_physical_copy")
                row.update(path=str(target),current_physical=stat_value(current))
            result.append(row); seen.add(name); ordinal += 1
        return dict(rows=result, regular_members=ordinal, payload_bytes=payload_total,
                    gzip_decoded_bytes=stream.decoded, local_PAX_bytes=pax_total,
                    whole_gzip_CRC_and_EOF=True, exact_order_and_no_duplicates=True,
                    zero_tar_padding_and_end=True, inner_INDEX_equal=True)
    finally:
        stream.close()


def required_runtime(case_ids):
    required = ["runtime/reference/worker/"+name+"/RESULT.json" for name in case_ids]
    required += ["runtime/reference/worker/REPORT.json",
        "runtime/READBACK.json","runtime/SAVED.json","runtime/reference/REFERENCE.json",
        "runtime/reference/worker-invocation.json","runtime/reference/worker-exit.json"]
    for phase in ("setup","install-torch","install-support","prepare","reference"):
        required.extend("runtime/stages/"+phase+"/"+name for name in (
            "INTENT.json","runner.json","runner.stdout","runner.stderr"))
    required += ["runtime/stages/reference/"+name for name in (
        "process.json","reference-intent.json","supervisor-python.bin","supervisor-script.py")]
    required += ["runtime/stages/setup/FINITE-RESULT.json","runtime/stages/prepare/PREPARATION.json"]
    required += ["runtime/reference/reference-custody/"+name for name in (
        "context.json","reference-inputs.json","torch-import.stdout","torch-import.stderr",
        "installed-before.json","installed-after.json","installed-before.maps","installed-after.maps")]
    required += ["runtime/reference/reference-custody/reference-inputs/"+name for name in (
        "support.py","oracle-lock.json","inventory-lock.json","reference-requirements.txt",
        "python.bin","torch-init.py","torch-version.py","torch-extension.bin","torch-METADATA",
        "torch-RECORD","torch-WHEEL","torch-INSTALLER","torch-direct_url.json",
        "pip-install.json","numpy-pip-install.json")]
    required += ["installation/pytorch-install.json","installation/pytorch-reference-support-install.json"]
    need(len(required) == len(set(required)), "unique_fixed_required_original_names")
    return required


def index_contract(raw, receipt, target, authorities):
    index = decode(raw)
    need(type(index) is dict and set(index) == {
        "schema","status","input","files","file_count","full_file_bytes",
        "required_top_level_missing","saved_independent_reader_status","original_bytes_reencoded",
        "snapshot_modes_preserved","installed_environment_directory_duplicated",
        "installed_environment_relation","console_is_complete_payload","native_qualification",
        "numerical_comparison_performed","full_PyTorch_qualification"}, "original_retainer_INDEX_fields")
    need(index["schema"] == "heptatorch.nll252.reference-only.complete-retention-index.v1"
         and index["status"] == "RETAINED_ALL_PRESENT_ORIGINAL_BYTES"
         and index["original_bytes_reencoded"] is False and index["snapshot_modes_preserved"] is True
         and index["installed_environment_directory_duplicated"] is False
         and index["console_is_complete_payload"] is False
         and index["native_qualification"] is False and index["numerical_comparison_performed"] is False
         and index["full_PyTorch_qualification"] is False, "original_storage_only_INDEX_semantics")
    need(same(pin3(index["input"]),pin3(POLICY["reference_input"])), "INDEX_original_fixed_input")
    input_path = index["input"]["path"]
    suffix = "/" + POLICY["reference_input"]["path"]
    need(type(input_path) is str and input_path.endswith(suffix)
         and PurePosixPath(input_path).is_absolute() and str(PurePosixPath(input_path)) == input_path,
         "original_input_absolute_source_path")
    original_repo = PurePosixPath(input_path[:-len(suffix)])
    need(original_repo.is_absolute() and ".." not in original_repo.parts, "original_repository_path")
    retained = PurePosixPath(receipt["archive"]["path"]).parent
    original_output = retained.parent / ("nll252-reference-%d-%d"%(target["run_id"],target["run_attempt"]))
    rows = index["files"]
    need(type(rows) is list and 0 < len(rows) <= LIMITS["max_tar_members"]
         and type(index["file_count"]) is int and index["file_count"] == len(rows),
         "full_bounded_original_INDEX_member_list")
    fixed = {"package/input.json":POLICY["reference_input"]}
    fixed.update({"source/"+pin["path"]:pin for pin in POLICY["source20"]})
    snapshot_prefix = "installation/pytorch-reference-installed/"
    worker_prefix = "runtime/reference/worker/"
    worker_names = {worker_prefix+"REPORT.json"}
    worker_names.update(worker_prefix+name+"/RESULT.json" for name in authorities["case_ids"])
    installations = ("pytorch-install.json","pytorch-reference-support-install.json","pytorch-reference-wheel.whl")
    names, name_set, actual_snapshots, selected, descriptor, total = [],set(),[],[],[],0
    for row in rows:
        need(type(row) is dict and set(row) == {
            "member","path","blob_sha","bytes","sha256","mode","device","inode","uid","gid"},
            "original_full_member_record_shape")
        name = row["member"]; relative(name); pin3(row)
        need(name not in name_set and name != "INDEX.json"
             and row["bytes"] <= LIMITS["member_bytes"], "unique_bounded_original_members")
        need(all(type(row[k]) is int and row[k] >= 0 for k in ("mode","device","inode","uid","gid"))
             and row["mode"] <= 0o7777 and row["inode"] > 0, "exact_original_integer_physical_metadata")
        original_path = PurePosixPath(row["path"])
        need(type(row["path"]) is str and original_path.is_absolute()
             and str(original_path) == row["path"] and ".." not in original_path.parts,
             "original_absolute_member_path")
        if name in fixed:
            expected = fixed[name]
            need(same(pin3(row),pin3(expected)) and original_path == original_repo/expected["path"],
                 "fixed_source_member_every_original_byte")
            descriptor.append(name)
        elif name.startswith("runtime/"):
            leaf = str(relative(name[len("runtime/"):]))
            need(relative(leaf).parts[0] != "environment"
                 and original_path == original_output / leaf, "original_runtime_domain_excludes_environment")
            if name.startswith(worker_prefix):
                need(name in worker_names, "no_new_worker_case_or_population")
            selected.append(name)
        elif name.startswith(snapshot_prefix):
            leaf = str(relative(name[len(snapshot_prefix):]))
            need(leaf in authorities["immutable"], "only_original_fixed_snapshot_member")
            anchor = authorities["immutable"][leaf]
            need(row["bytes"] == anchor["bytes"] and row["sha256"] == anchor["sha256"]
                 and row["mode"] == (anchor["mode"] & ~0o022)
                 and original_path == original_repo/"build/pytorch-reference-installed"/leaf,
                 "snapshot_whole_bytes_and_original_readonly_mode")
            actual_snapshots.append(leaf); descriptor.append(name)
        elif name in {"installation/"+item for item in installations}:
            leaf = name[len("installation/"):]
            need(original_path == original_repo/"build"/leaf, "original_installation_report_path")
            if leaf == "pytorch-reference-wheel.whl":
                need(row["bytes"] == POLICY["wheel_bytes"] and row["sha256"] == POLICY["wheel_sha256"],
                     "fixed_complete_original_wheel")
                descriptor.append(name)
            else:
                selected.append(name)
        else:
            raise RecoveryFailure("member_outside_original_fixed_retainer_domains")
        names.append(name); name_set.add(name); total += row["bytes"]
        need(total <= LIMITS["tar_payload_bytes"]-len(raw), "bounded_original_member_total")
    need(set(fixed) <= name_set, "complete_twenty_sources_and_original_input_present")
    ordered = ["package/input.json"]+["source/"+p["path"] for p in POLICY["source20"]]
    ordered += sorted((n for n in names if n.startswith("runtime/")),
                      key=lambda name: PurePosixPath(name).parts)
    ordered += ["installation/"+n for n in installations if "installation/"+n in name_set]
    ordered += [snapshot_prefix+n for n in sorted(
        actual_snapshots, key=lambda name: PurePosixPath(name).parts)]
    need(names == ordered, "complete_original_retainer_member_order")
    for name in names:
        need(not any(str(p) in name_set for p in PurePosixPath(name).parents if str(p) != "."),
             "no_regular_member_is_an_ancestor")
    need(type(index["full_file_bytes"]) is int and index["full_file_bytes"] == total
         and receipt["file_count"] == len(rows) and receipt["full_original_bytes"] == total,
         "outer_receipt_INDEX_counts_match_complete_members")
    top = ["runtime/READBACK.json","runtime/reference/REFERENCE.json","runtime/reference/worker/REPORT.json",
           "installation/pytorch-install.json","installation/pytorch-reference-support-install.json",
           "installation/pytorch-reference-wheel.whl"]
    missing_top = [name for name in top if name not in name_set]
    need(same(index["required_top_level_missing"],missing_top)
         and same(receipt["required_top_level_missing"],missing_top)
         and same(index["saved_independent_reader_status"],receipt["saved_independent_reader_status"]),
         "original_retention_missing_and_status_preserved")
    declared_complete = not missing_top and index["saved_independent_reader_status"] == "COMPLETE_STOPPED_FIXED_REFERENCE_ORIGINALS_ONLY"
    need(receipt["status"] == ("SAVED_COMPLETE_REFERENCE_ORIGINAL_CARRIER" if declared_complete
         else "SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER"), "original_retention_status_not_upgraded")
    required = required_runtime(authorities["case_ids"])
    missing = [name for name in required if name not in name_set]
    snapshot_complete = set(actual_snapshots) == set(authorities["immutable"])
    selected_set = set(selected)
    selected_bytes = sum(row["bytes"] for row in rows if row["member"] in selected_set)
    over_member = [row["member"] for row in rows if row["member"] in selected_set
                   and row["bytes"] > LIMITS["returned_member_bytes"]]
    return_possible = (not over_member and len(selected)+6 <= LIMITS["max_returned_files"]
                       and selected_bytes <= LIMITS["returned_total_bytes"])
    return dict(index=index,rows=rows,selected=selected,descriptor_only=descriptor,
        required=required,missing_required=missing, snapshot_complete=snapshot_complete,
        snapshot_present_members=len(actual_snapshots),
        snapshot_present_bytes=sum(row["bytes"] for row in rows if row["member"].startswith(snapshot_prefix)),
        selected_original_bytes=selected_bytes, selected_member_bound_exceeded=over_member,
        complete_return_possible=return_possible,
        original_retention_status=receipt["status"],
        original_readback_status=index["saved_independent_reader_status"],
        reference_task_source_complete_claim=declared_complete,
        numerical_qualification=False,original_live_physical_entities_recreated=False)


class LocalParts:
    def __init__(self, store, clock):
        self.store, self.clock, self.parts = store,clock,{}
    def physical(self, raw):
        self.clock.check()
        need(type(raw) is bytes and len(raw) <= LIMITS["part_bytes"], "physical_original_part_bound")
        raw.decode("utf-8")
        got = identity(raw)
        name = "parts/"+got["blob_sha"]+".utf8"
        if name in self.parts:
            previous = self.parts[name]
            need(same(previous["identity"],got), "same_part_full_identity")
            whole,_ = read_plain(self.store.root/name,LIMITS["part_bytes"],got)
            need(whole == raw, "shared_transport_part_has_all_same_bytes")
            return dict(previous)
        fact = self.store.write(self.store.root/name,raw)
        row = dict(path=name,identity=got,physical=fact["physical"],
                   role="reference-return-part-%06d"%len(self.parts))
        self.parts[name] = row
        return dict(row)
    def logical(self, name, raw, origin):
        relative(name)
        need(type(raw) is bytes and len(raw) <= LIMITS["returned_member_bytes"], "returned_original_bound")
        try:
            raw.decode("utf-8")
            encoded,encoding = (base64.b64encode(raw),"base64") if b"\0" in raw else (raw,"utf-8")
        except UnicodeDecodeError:
            encoded,encoding = base64.b64encode(raw),"base64"
        rows,start = [],0
        while start < len(encoded) or not rows:
            self.clock.check()
            end = min(len(encoded),start+LIMITS["part_bytes"])
            if encoding == "utf-8" and end < len(encoded):
                while end > start and encoded[end] & 0xc0 == 0x80:
                    end -= 1
            need(end > start or not encoded, "complete_nonempty_progress_or_real_empty_part")
            physical = self.physical(encoded[start:end])
            rows.append(dict(index=len(rows),encoded_offset=start,encoded_bytes=end-start,physical=physical))
            start = end
            if start == len(encoded): break
        need(sum(row["encoded_bytes"] for row in rows) == len(encoded), "whole_encoded_body_partition")
        return dict(logical_path=name,original_identity=identity(raw),encoding=encoding,
                    encoded_identity=identity(encoded),parts=rows,origin=origin,
                    original_bytes_not_reserialized=True)


def reconstruct_local(store, body):
    chunks = []
    for number,row in enumerate(body["parts"]):
        need(row["index"] == number and row["encoded_offset"] == sum(len(c) for c in chunks),
             "ordered_contiguous_part_rows")
        raw,_ = read_plain(store.root/row["physical"]["path"],LIMITS["part_bytes"],row["physical"]["identity"])
        need(len(raw) == row["encoded_bytes"], "whole_part_byte_count")
        chunks.append(raw)
    encoded = b"".join(chunks)
    need(same(identity(encoded),body["encoded_identity"]), "complete_encoded_body_identity")
    if body["encoding"] == "utf-8":
        encoded.decode("utf-8"); raw=encoded
    else:
        need(body["encoding"] == "base64", "only_explicit_binary_encoding")
        raw = base64.b64decode(encoded,validate=True)
        need(base64.b64encode(raw) == encoded, "canonical_complete_base64")
    need(same(identity(raw),body["original_identity"]), "complete_original_inverse")
    return raw


def assemble_console(store, parts, manifest, receipt, clock):
    """Nothing is emitted here. Construct the entire bounded packet stream first."""
    manifest_raw, receipt_raw = encode(manifest),encode(receipt)
    need(len(manifest_raw) <= LIMITS["manifest_bytes"]
         and len(receipt_raw) <= LIMITS["receipt_bytes"], "bounded_complete_manifest_and_receipt")
    blocks,total = [],0
    for row in parts.parts.values():
        clock.check()
        raw,_ = read_plain(store.root/row["path"],LIMITS["part_bytes"],row["identity"])
        framed = whole_file_packets(row["role"],raw,row["identity"])
        total += len(framed)
        need(total <= LIMITS["console_bytes"], "all_complete_packets_exceed_2MiB_no_PARTIAL_or_INDEX")
        blocks.append(framed)
    for role,raw in (("reference-return-MANIFEST",manifest_raw),("reference-return-RECEIPT",receipt_raw)):
        clock.check()
        framed = whole_file_packets(role,raw,identity(raw))
        total += len(framed)
        need(total <= LIMITS["console_bytes"], "all_complete_packets_exceed_2MiB_no_PARTIAL_or_INDEX")
        blocks.append(framed)
    combined = b"".join(blocks)
    need(len(combined) == total <= LIMITS["console_bytes"], "entire_new_console_limit")
    return combined,manifest_raw,receipt_raw


def preserve(binding, store, clock, state):
    # The only network object is bound to the NEW failed-consumer artifact.
    token = os.environ.pop("ARTIFACT_READ_TOKEN",None)
    network = Network(token,clock,binding["carrier_target"],binding["carrier_artifact"],store)
    token = None
    state["network"] = network
    current_values,current_metadata = network.metadata(store.root)
    current_metadata_binding = bind_metadata(
        current_values,binding["carrier_target"],binding["carrier_artifact"])
    carrier_fact = network.download_once(store.root/"retained-failure-artifact.zip")
    need(network.archive_requests == network.download_body_requests == 1,
         "one_new_retained_carrier_GET_and_body_no_retry")
    state["carrier_archive"] = carrier_fact
    recovered = retained_failure_zip(store.root/"retained-failure-artifact.zip",
        binding["member_contract"]["expected"],store,clock)
    state["retained_carrier_complete"] = True
    state["retained_carrier_summary"] = recovered
    by_retained = {row["member"]:row for row in recovered["files"]}
    original = binding["original"]
    recovered_metadata,recovered_values = [],{}
    for kind in ("run","jobs","job","artifact"):
        name = "metadata/"+kind+".json"
        raw,fact = read_plain(store.root/"retained-failure"/name,LIMITS["api_response_bytes"],
                             binding["member_contract"]["expected"][name])
        recovered_values[kind] = decode(raw)
        recovered_metadata.append((kind,raw,fact))
    historical_binding = bind_metadata(recovered_values,original["target"],original["artifact"])
    failure_raw,failure_fact = read_plain(
        store.root/"retained-failure/FAILURE.json",LIMITS["receipt_bytes"],CARRIER_POLICY["failure_source"])
    need(failure_raw == binding["failure_raw"], "whole_recovered_original_failure_raw_unchanged")
    state["original_failure_verified"] = True
    archive_row = by_retained["artifact.zip"]
    archive_path = Path(archive_row["path"])
    need(same(stat_value(os.lstat(archive_path)),archive_row["physical"]),
         "recovered_original_ZIP_stable_before_full_read")
    archive_fact = dict(path=str(archive_path),**archive_row["identity"],physical=archive_row["physical"])
    state["original_archive"] = archive_fact
    # No original artifact HTTP request. Read the complete recovered original ZIP.
    outer = outer_zip(archive_path,original["expected_outer"],store,clock)
    need(same(stat_value(os.lstat(archive_path)),archive_row["physical"]),
         "recovered_original_ZIP_stable_after_full_read")
    index_raw,index_fact = read_plain(store.root/"outer/INDEX.json",LIMITS["index_bytes"],
                                     original["expected_outer"]["INDEX.json"])
    retention_raw,retention_fact = read_plain(store.root/"outer/RETENTION.json",LIMITS["retention_bytes"],
                                            original["expected_outer"]["RETENTION.json"])
    need(retention_raw == original["receipt_raw"], "same_complete_original_console_retention_receipt")
    projected = index_contract(index_raw,original["receipt"],original["target"],original["authorities"])
    extra_raw_bytes = (sum(len(raw) for _,raw,_ in current_metadata)
        + sum(len(raw) for _,raw,_ in recovered_metadata)
        + len(failure_raw)+len(index_raw)+len(retention_raw))
    return_possible = (projected["complete_return_possible"]
        and len(projected["selected"])+11 <= LIMITS["max_returned_files"]
        and projected["selected_original_bytes"]+extra_raw_bytes <= LIMITS["returned_total_bytes"])
    selected = set(projected["selected"]) if return_possible else set()
    tar = consume_tar(store.root/"outer/reference-originals.tar.gz",index_raw,projected["rows"],
                      selected,store,clock,original["expected_outer"]["reference-originals.tar.gz"])
    state["complete_archive_read"] = True
    state["tar_summary"] = {k:v for k,v in tar.items() if k != "rows"}
    need(return_possible, "return_set_exceeds_explicit_raw_bounds_all_carrier_bytes_still_verified")
    parts,bodies = LocalParts(store,clock),[]
    total = 0
    def add(name,raw,origin):
        nonlocal total
        clock.check()
        total += len(raw)
        need(total <= LIMITS["returned_total_bytes"] and len(bodies) < LIMITS["max_returned_files"],
             "entire_returned_original_set_bound")
        body = parts.logical(name,raw,origin)
        need(reconstruct_local(store,body) == raw, "whole_original_local_partition_inverse")
        bodies.append(body)
    for kind,raw,fact in current_metadata:
        add("carrier-API/"+kind+".json",raw,dict(kind="current_retained_carrier_API_response",
            source_identity=pin3(fact),source_run=binding["carrier_target"]["run_id"],fresh_in_this_consumer=True))
    for kind,raw,fact in recovered_metadata:
        add("API/"+kind+".json",raw,dict(kind="historical_reference_API_response_recovered_from_retained_carrier",
            source_identity=pin3(fact),original_run=original["target"]["run_id"],
            original_reader_run=binding["carrier_target"]["run_id"],fresh_in_this_consumer=False))
    add("retained-producer/FAILURE.json",failure_raw,dict(
        kind="complete_historical_failed_consumer_diagnostic",source_identity=pin3(failure_fact),
        original_failed_run=binding["carrier_target"]["run_id"],original_failure_not_upgraded=True))
    add("outer/INDEX.json",index_raw,dict(kind="original_outer_member",source_identity=pin3(index_fact)))
    add("outer/RETENTION.json",retention_raw,dict(kind="original_outer_member",source_identity=pin3(retention_fact)))
    by_member = {row["member"]:row for row in tar["rows"]}
    for name in projected["selected"]:
        row = by_member[name]
        raw,fact = read_plain(Path(row["path"]),LIMITS["returned_member_bytes"],row["identity"])
        need(same(fact["physical"],row["current_physical"]), "verified_member_stable_before_return")
        add("original/"+name,raw,dict(kind="complete_original_tar_member",tar_member=name,
                                     source_identity=row["identity"]))
    want_complete = (not projected["missing_required"] and projected["snapshot_complete"]
        and projected["reference_task_source_complete_claim"]
        and original["target"]["run_conclusion"] == "success"
        and original["target"]["job_conclusion"] == "success")
    status = ("COMPLETE_STORAGE_ONLY_RECOVERED_REFERENCE_ORIGINAL_BYTES"
              if want_complete else "INCOMPLETE_REFERENCE_TASK_ALL_PRESENT_RECOVERED_BYTES_PRESERVED")
    manifest = dict(schema=SCHEMA+".manifest",status=status,
        original_reference_target=original["target"],original_reference_artifact=original["artifact"],
        retained_failure_target=binding["carrier_target"],retained_failure_artifact=binding["carrier_artifact"],
        new_consumer_context=binding["environment"],
        program=pin3(binding["program_fact"]),input=pin3(binding["input_fact"]),
        carrier_registration_source=binding["value"]["carrier_registration_source"],
        original_registration_source=original["value"]["registration_source"],
        original_retention_receipt_source=original["value"]["retention_receipt_source"],
        original_bound_input_source=CARRIER_POLICY["original_input"],
        original_failure_source=CARRIER_POLICY["failure_source"],
        original_artifact_projection=original["original_artifact_projection"],
        current_carrier_API_response_count=4,historical_reference_API_response_count=4,
        historical_reference_API_responses_not_fresh=True,
        current_carrier_metadata_binding=current_metadata_binding,
        historical_reference_metadata_binding=historical_binding,
        carrier_registration_projection=binding["registered_projection"],
        logical_bodies=bodies,logical_body_count=len(bodies),complete_returned_original_bytes=total,
        physical_parts=list(parts.parts.values()),
        downloaded_retained_carrier=carrier_fact,retained_carrier_ZIP=recovered,
        expected_retained_member_contract=binding["member_contract"]["expected"],
        recovered_original_archive=archive_fact,original_archive_GETs_in_this_consumer=0,
        recovered_original_outer_ZIP=outer,inner_tar_summary=state["tar_summary"],
        original_INDEX_identity=identity(index_raw),original_RETENTION_identity=identity(retention_raw),
        recovered_FAILURE_identity=identity(failure_raw),
        original_failed_consumer_status="INCOMPLETE_FIXED_REFERENCE_ARTIFACT_RETURN",
        original_failed_consumer_error="complete_original_retainer_member_order",
        original_failed_consumer_conclusion_not_upgraded=True,
        missing_required_originals=projected["missing_required"],
        original_retention_status=projected["original_retention_status"],
        original_readback_status=projected["original_readback_status"],
        descriptor_only=dict(
            exact_member_list_source="outer/INDEX.json, all members except returned original/tar members",
            fixed_source_twenty=POLICY["source20"],fixed_package_input=POLICY["reference_input"],
            wheel_member="installation/pytorch-reference-wheel.whl",
            snapshot_prefix="installation/pytorch-reference-installed/",
            snapshot_present_members=projected["snapshot_present_members"],
            snapshot_present_bytes=projected["snapshot_present_bytes"],snapshot_complete=projected["snapshot_complete"],
            all_present_payloads_read_and_identity_verified_in_this_CI=True,
            root_obtains_large_carrier_or_source_member_raw_from_console=False,
            root_previous_Git_source_reads_do_not_recreate_original_live_entities=True),
        original_exact_integer_and_other_raw_lexemes_preserved=True,
        local_payloads_not_Git_blobs_or_published_refs=True,
        original_Control_FAIL_unchanged=True,old_Control_target_reused=False,
        original_reference_worker_not_executed=True,native_qualification=False,
        numerical_comparison_performed=False,full_PyTorch_qualification=False)
    manifest_raw = encode(manifest)
    need(len(manifest_raw) <= LIMITS["manifest_bytes"], "transport_manifest_bound")
    manifest_fact = store.write(store.root/"MANIFEST.json",manifest_raw)
    receipt = dict(schema=SCHEMA+".receipt",status=status,complete_raw_return_packet_set=True,
        manifest=pin3(manifest_fact),original_reference_target=original["target"],
        original_reference_artifact=original["artifact"],
        retained_failure_target=binding["carrier_target"],retained_failure_artifact=binding["carrier_artifact"],
        current_context=binding["environment"],current_carrier_API_response_count=4,
        historical_reference_API_response_count=4,historical_API_responses_not_fresh=True,
        retained_carrier_archive_GETs=network.archive_requests,retained_carrier_body_GETs=network.download_body_requests,
        original_archive_GETs=0,complete_retained_ZIP_and_nine_members_read=True,
        complete_original_ZIP_and_inner_gzip_tar_read=True,
        root_returned_logical_bodies=len(bodies),root_returned_original_bytes=total,
        all_packet_bytes_limit=LIMITS["console_bytes"],descriptor_only_large_bodies_not_root_raw=True,
        original_failed_consumer_conclusion_not_upgraded=True,original_task_qualifications_not_upgraded=True,
        storage_only=True,native_qualification=False,numerical_comparison_performed=False,
        original_Control_FAIL_unchanged=True,reference_budgets_unchanged=True)
    console,manifest_again,receipt_raw = assemble_console(store,parts,manifest,receipt,clock)
    need(manifest_again == manifest_raw, "complete_manifest_single_byte_identity")
    store.write(store.root/"RECEIPT.json",receipt_raw)
    store.write(store.root/"CONSOLE.txt",console)
    clock.check()
    return console,0 if want_complete else 1


def failure_diagnostic(state,error):
    code = str(error) if type(error) in (RecoveryFailure,DeadlineExpired,UnboundInput) else "unexpected_"+type(error).__name__
    value = dict(schema=SCHEMA+".failure",status="INCOMPLETE_RETAINED_FAILURE_CARRIER_RETURN",
        error=code,complete_raw_return_packet_set=False,
        retained_carrier_fully_read=state.get("retained_carrier_complete",False),
        whole_original_archive_already_verified=state.get("complete_archive_read",False),
        downloaded_retained_carrier=state.get("carrier_archive"),
        recovered_original_archive=state.get("original_archive"),
        original_failure_raw_verified=state.get("original_failure_verified",False),
        original_failure_source=CARRIER_POLICY["failure_source"],
        tar_summary=state.get("tar_summary"),
        partial_original_files_are_preserved_not_promoted=True,
        original_artifact_GETs=0,original_FAILED_consumer_conclusion_not_upgraded=True,
        recovered_historical_metadata_not_claimed_fresh=True,
        original_Control_FAIL_unchanged=True,reference_budgets_unchanged=True,
        old_Control_target_reused=False,native_qualification=False,
        numerical_comparison_performed=False,original_reference_worker_not_executed=True)
    network = state.get("network")
    if network is not None:
        value["new_carrier_network"] = dict(
            artifact_id=CARRIER_POLICY["carrier_artifact"]["id"],
            archive_GETs=network.archive_requests,archive_body_GETs=network.download_body_requests,
            downloaded_bytes=network.downloaded_bytes,safe_request_records=network.records)
    raw = encode(value)
    need(len(raw) <= LIMITS["receipt_bytes"], "bounded_failure_diagnostic")
    return raw,whole_file_packets("reference-return-FAILURE",raw,identity(raw))


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--repository",required=True,type=Path)
    parser.add_argument("--input",required=True,type=Path)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",required=True,type=Path)
    args = parser.parse_args()
    state,clock = {},None
    stdout_started = False
    try:
        # This first pure input gate precedes token access, the timer, output creation and all network.
        raw,fact = read_plain(no_links(args.input),LIMITS["index_bytes"])
        need(fact["sha256"] == args.input_sha256, "whole_unbound_or_bound_input_identity")
        validate_binding(decode(raw))
        need(signal.getitimer(signal.ITIMER_REAL) == (0.0,0.0), "no_inherited_consumer_deadline")
        clock = Clock()
        binding = bind(args)
        binding["output"].mkdir(parents=False,exist_ok=False)
        os.chmod(binding["output"],0o700)
        state["scope"] = binding["output"]
        store = DiskStore(binding["output"]); state["store"] = store
        console,code = preserve(binding,store,clock,state)
        clock.check()
        stdout_started = True
        count = sys.stdout.buffer.write(console)
        need(count == len(console), "whole_preconstructed_console_write")
        sys.stdout.buffer.flush()
        clock.check()
        return code
    except BaseException as error:
        # Preserve all files already acquired. No archive retry, no delete, no
        # success-prefix output before the whole packet set fits. A deadline
        # can prevent a final diagnostic; existing partial bytes remain intact.
        can_record = clock is None or not clock.expired and time.monotonic() < clock.work_end
        if can_record:
            try:
                raw,console = failure_diagnostic(state,error)
                scope = state.get("scope")
                if scope is not None and not (scope/"FAILURE.json").exists():
                    store = state["store"]
                    old_max = store.maximum
                    store.maximum = LIMITS["disk_bytes"]   # reserved <=64KiB only, no larger production quota
                    try: store.write(scope/"FAILURE.json",raw)
                    finally: store.maximum = old_max
                if not stdout_started:
                    stdout_started = True
                    sys.stdout.buffer.write(console); sys.stdout.buffer.flush()
            except BaseException:
                pass
        sys.stderr.write("INCOMPLETE_RETAINED_FAILURE_CARRIER_RETURN\n")
        return 1
    finally:
        network = state.get("network")
        if network is not None: network.token = ""
        if clock is not None: clock.close()


if __name__ == "__main__":
    raise SystemExit(main())
