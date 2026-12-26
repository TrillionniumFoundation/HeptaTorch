"use strict";
/* Root-only publisher for an already returned and sealed Power stage.
 * It never calls read_next, read_stages, a codec for original bodies, or Actions.
 * The pure transition is separately testable; the async publisher is not run by
 * author checks. Result parts remain byte-for-byte original immutable objects.
 */
function powerPublicationTransition(progress, stage, nextReservationPin) {
  "use strict";
  const keys = ["schema","entry","input","program","stages","last_checkpoint",
    "successful_stage_count","successful_case_count","next_reservation","old_C55",
    "additional_archive_or_log_GETs","actual_evidence_complete",
    "native_numeric_qualification","full_PyTorch_qualification",
    "qualification_transferred_to_4397","publication_required_before_advancing",
    "qualification_transferred_to_4400"];
  function need(ok, message) { if (!ok) throw new Error("Power transition: " + message); }
  need(progress && Object.keys(progress).sort().join("\0") === keys.slice().sort().join("\0"),
       "exact published progress keys");
  need(progress.schema === "heptatorch.root.Power-durable-stage-progress.v1",
       "fixed progress schema");
  need(progress.actual_evidence_complete === false
       && progress.publication_required_before_advancing === true
       && progress.additional_archive_or_log_GETs === 0, "uncompleted original evidence domain");
  for (const key of ["native_numeric_qualification","full_PyTorch_qualification",
                     "qualification_transferred_to_4397","qualification_transferred_to_4400"])
    need(progress[key] === false, "unchanged false qualification " + key);
  need(Number.isSafeInteger(stage.sequence) && stage.sequence >= 0 && stage.sequence < 128
       && stage.sequence === progress.successful_stage_count
       && Array.isArray(progress.stages) && progress.stages.length === stage.sequence,
       "exact next successful stage sequence");
  need(Number.isSafeInteger(progress.successful_case_count)
       && progress.successful_case_count >= 0 && progress.successful_case_count <= 37,
       "exact previous case count");
  const phases = ["profile","case","owner-audit","owners","transport","functional",
                  "external","members","api","final"];
  need(phases.includes(stage.phase), "known returned stage, never guessed next phase");
  if (stage.phase === "case")
    need(Number.isSafeInteger(stage.ordinal) && stage.ordinal >= 0 && stage.ordinal < 37
         && stage.ordinal === progress.successful_case_count
         && stage.sequence === stage.ordinal + 1, "actual case0..36 in original order");
  else {
    need(stage.ordinal === null, "noncase ordinal is null");
    need(stage.phase === "profile"
         ? stage.sequence === 0 && progress.successful_case_count === 0
         : progress.successful_case_count === 37, "profile or postcase stage domain");
  }
  const final = stage.phase === "final";
  need(final ? nextReservationPin === null : !!nextReservationPin,
       "only final has no next reservation");
  return {...progress,
    stages:[...progress.stages,{sequence:stage.sequence,intent:stage.intent,receipt:stage.receipt}],
    last_checkpoint:stage.checkpoint,
    successful_stage_count:stage.sequence + 1,
    successful_case_count:progress.successful_case_count + (stage.phase === "case" ? 1 : 0),
    next_reservation:nextReservationPin,
    actual_evidence_complete:final};
}

async function publishCompletedPowerStage({
  sequence, version, expected_execution_workflow, onSeal,
  extra_payload = [], status_replacements = [], extra_recovery = {}
}, tools, load, store) {
  const FIXED = {"root":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/","output_prefix":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/actual-checkpoints","entry":{"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/read_next.js","blob_sha":"5745ee5ca1b7c6537e496ed7c69bf70a421e2a26","bytes":2906,"sha256":"ff799c53fc01bb43e3a05a4d01e213099c4213f08d6e4777ee079588c9444a4b"},"input":{"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/input.json","blob_sha":"e5b47711e82c013f601f16274a5678538dbe519c","bytes":6279,"sha256":"9522c2d8d6cec2d7640124f0f8d82a866b11a497e4b82502f56f1157327c8612"},"program":{"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/read_stages.js","blob_sha":"79a06f6706d1b80d89deef8942eeb3a4a720e2b2","bytes":74339,"sha256":"7a12ea04a1a107e0342596b86018dd66f553b34730c550775db30d373c4e23eb"},"exact":{"path":"continuation/power_complete_evidence_reader_v1/exact_json.js","blob_sha":"19fac67eb051e4b50eea991c0c2c22311304e4fd","bytes":3101,"sha256":"f9d15316859f8269784e44566acd62f715cc5d748ae3ff3f2d004075444be641"},"implementation_review":{"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/root-final-source-review.json","blob_sha":"4b007310b6257b492c7270557d2ab89a5def42a3","bytes":5955,"sha256":"3456052896f9a0dc0af42a783a2ff142067ddbd4044fdf4f6ebb840ce37c12e4"},"independent_peer":{"path":"continuation/power_complete_evidence_reader_v1/durable-stages-v1/peer-native-activation-durable-stage-review.json","blob_sha":"03225533d834f17cec42e8ab3c007dab4bd537e3","bytes":33318,"sha256":"d8fa1b98330d4d83130f7e9884ee6b9d9d1080b328f7857d635e6bce8b99af2e"},"progress_keys":["schema","entry","input","program","stages","last_checkpoint","successful_stage_count","successful_case_count","next_reservation","old_C55","additional_archive_or_log_GETs","actual_evidence_complete","native_numeric_qualification","full_PyTorch_qualification","qualification_transferred_to_4397","publication_required_before_advancing","qualification_transferred_to_4400"],"legacy_reservation_keys":["schema","sequence","phase","ordinal","entry","input","program","previous_checkpoint","implementation_review","independent_peer","original_archive_log_transport_closed","old_C55_replay_forbidden","actual_invocations_at_reservation","maximum_invocations","on_interruption"],"bindings":{"reader":{"blob_sha":"79a06f6706d1b80d89deef8942eeb3a4a720e2b2","bytes":74339,"sha256":"7a12ea04a1a107e0342596b86018dd66f553b34730c550775db30d373c4e23eb"},"input":{"blob_sha":"e5b47711e82c013f601f16274a5678538dbe519c","bytes":6279,"sha256":"9522c2d8d6cec2d7640124f0f8d82a866b11a497e4b82502f56f1157327c8612"},"original_reader":{"blob_sha":"c9f45728496c06fa3c2e799a510b7d0820fb3870","bytes":55348,"sha256":"f04ec210ff746a9170e3fc9b5499abf29456e6a692acc087a56057e066371114"},"original_input":{"blob_sha":"6593b4c9d6a80bbee8f3a3552352e11d49d68393","bytes":8669,"sha256":"ea9918e48e8b729929f437ff3e318aae8c59f079ccfcb3211da8d7e886592884"},"packet":{"blob_sha":"0d5e53f1d732a2378a56c36dd97275f8d4b5b33c","bytes":8301,"sha256":"c26ba6cfab24fb0d6f442e4b7ed4a085b21931e6cb7f394c92afd5d00b50ba16"},"manifest":{"blob_sha":"25c63e2d74cd2ca5084bd61563908c1786581676","bytes":4094335,"sha256":"73cdb027791d3d0338cfedadaf0be6e2ce4d728a3bf0396534622760e16d62ce"},"helpers":{"decoder":{"blob_sha":"2000a5c006fad85dc1f6efc5fb8ba1f097f807b4","bytes":4586,"sha256":"67d08c5c7c16b0a7e372964d4e27bfa359e5340ab95b3c7a32509e42ae05b385"},"exact_json":{"blob_sha":"19fac67eb051e4b50eea991c0c2c22311304e4fd","bytes":3101,"sha256":"f9d15316859f8269784e44566acd62f715cc5d748ae3ff3f2d004075444be641"},"owner_gzip":{"blob_sha":"0c091fcbd61017a5f310080a9977691b0e484b32","bytes":10704,"sha256":"7e47c54a45c4a8e2ab6871ac68b571451e6e2c76552a70fef93cdc88219ead38"},"core":{"blob_sha":"8b265f55b50f6d0c957a59d9c496bcdb540f6cce","bytes":15220,"sha256":"f531c1708460efc485537e7edc8ca7f8a563c28991f3f4b8a1d8fe6ce69f6eb8"}}},"original_scope":{"target":{"run_id":51796478080,"run_attempt":1,"job_id":160129559641,"head_sha":"925abe07557abfe4e9829b0860a51eafcccce428","branch":"hia/continuation-20261215","workflow_path":".github/workflows/hia-i64-power-portable-root-seed-native.yml","workflow_name":"Exact-source portable PyTorch I64 power on the root-seed profile","job_name":"portable-pytorch-source-oracle"},"artifact":{"id":17857324446,"name":"portable-power-root-seed-51796478080-1","bytes":5913947156,"sha256":"471e0528d7715829eb7856915127b456964abaf08c4944b8ec328d777dc97a62"},"profile":{"name":"operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1","source_runtime":{"blob_sha":"86c827b0aca6be4d5d16339d5561e58e693a7b3c","bytes":14699158,"sha256":"a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12"},"units":53,"external_calls":22463,"functions":4230,"blocks":43460,"instructions":199786,"clients":14},"cases":37,"calls":111,"before_actual_original_files":222,"restored_original_members":641,"unique_original_Owner_raw_files":222}};
  const {H,IO,G} = Function(load("R163:Publication:CreateHelpers")
    + ";return createResilientRootHelpers")()(tools,load,store);
  function need(ok,message) { if (!ok) throw new Error("Power stage publication: " + message); }
  function own(value,key) { return Object.prototype.hasOwnProperty.call(value,key); }
  function keys(value,names,label) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join("\0") === names.slice().sort().join("\0"),label);
  }
  function integer(value,limit,label) {
    if (typeof value === "bigint") {
      need(value >= 0n && value <= BigInt(limit),label); return Number(value);
    }
    need(Number.isSafeInteger(value) && value >= 0 && value <= limit,label); return value;
  }
  function same(a,b) {
    if (typeof a === "bigint" && typeof b === "number")
      return Number.isSafeInteger(b) && a === BigInt(b);
    if (typeof b === "bigint" && typeof a === "number")
      return Number.isSafeInteger(a) && b === BigInt(a);
    if (typeof a !== typeof b) return false;
    if (a === null || b === null || typeof a !== "object") return Object.is(a,b);
    if (Array.isArray(a) || Array.isArray(b))
      return Array.isArray(a) && Array.isArray(b) && a.length === b.length
        && a.every((x,i) => same(x,b[i]));
    const ak = Object.keys(a).sort(), bk = Object.keys(b).sort();
    return same(ak,bk) && ak.every(k => same(a[k],b[k]));
  }
  function path(value) {
    need(typeof value === "string" && !value.startsWith("/")
      && !value.includes("\\") && !value.includes("\0")
      && value.split("/").every(x => x && x !== "." && x !== ".."),"canonical repository path");
    return value;
  }
  function pin(value,limit=32*1024*1024) {
    keys(value,["path","blob_sha","bytes","sha256"],"exact whole physical pin fields");
    path(value.path);
    need(/^[0-9a-f]{40}$/.test(value.blob_sha) && /^[0-9a-f]{64}$/.test(value.sha256),
         "whole physical hashes");
    integer(value.bytes,limit,"whole physical bytes");
    return value;
  }
  function identity(value,limit=32*1024*1024) {
    keys(value,["blob_sha","bytes","sha256"],"exact logical identity fields");
    need(/^[0-9a-f]{40}$/.test(value.blob_sha) && /^[0-9a-f]{64}$/.test(value.sha256),
         "logical hashes");
    integer(value.bytes,limit,"logical bytes"); return value;
  }
  function plain(value) {
    if (value === null || typeof value === "boolean" || typeof value === "string") return;
    if (typeof value === "number") {
      need(Number.isFinite(value) && (!Number.isInteger(value) || Number.isSafeInteger(value)),
           "plain root metadata has finite numbers and no rounded unsafe integer"); return;
    }
    need(value && typeof value === "object" && typeof value !== "bigint",
         "plain root metadata, no function/undefined/BigInt");
    if (Array.isArray(value)) { for (const x of value) plain(x); return; }
    need(Object.getPrototypeOf(value) === Object.prototype
      || Object.getPrototypeOf(value) === null,"plain root metadata object");
    for (const x of Object.values(value)) plain(x);
  }
  async function whole(p,limit=32*1024*1024) {
    pin(p,limit);
    const raw = await IO.read(p);
    need(typeof raw === "string"
      && same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),
      "complete exact physical metadata: " + p.path);
    return raw;
  }
  need(Number.isSafeInteger(sequence) && sequence >= 0 && sequence < 128,"finite sequence");
  need(Number.isSafeInteger(version) && version > 0,"explicit recovery version");
  need(typeof onSeal === "function","immediate prepared-pin notification callback");
  pin(expected_execution_workflow,1024*1024);
  need(expected_execution_workflow.path === ".github/workflows/hia-main4396-observing-source-two-cold.yml"
       && expected_execution_workflow.bytes > 0,"caller explicitly fixes the current execution workflow");
  need(Array.isArray(extra_payload) && Array.isArray(status_replacements)
       && extra_recovery && typeof extra_recovery === "object" && !Array.isArray(extra_recovery),
       "explicit supplementary publication inputs");
  const seq = String(sequence).padStart(3,"0"), label = "PowerStagePublication:" + seq;
  need(!load(label + ":Published"),"already published stage; inspect persisted result");
  const receipt = load("R1757:PowerStaged:Receipt:" + seq);
  const invocation = load("R1757:PowerStaged:Invocation:" + seq);
  const events = load("R1757:PowerStaged:Events:" + seq);
  const reservation = load("R1757:PowerStaged:Reservation:" + seq);
  const oldProgress = load("Root:PowerStaged:Progress");
  const active = load("Root:ActiveStatus"), base = load("Root:LatestRecoveryIndex");
  const target = load("Root:Actual4400:Target"), job = load("Root:Actual4400:LatestJob");
  const baseline = load("RecoveryV153:Index"), self = load("Root:PowerFinitePublicationHelper");
  const head = load("Root:CurrentHead"), tree = load("Root:CurrentTree");
  need(receipt && reservation && reservation.value && oldProgress && oldProgress.value
    && active && base && target && baseline && self
    && /^[0-9a-f]{40}$/.test(head) && /^[0-9a-f]{40}$/.test(tree),"complete existing root context");
  pin(self.pin);
  need(self.pin.path === FIXED.root
      + "publication-helper-unified-v1/publish_completed_stage.js","explicit new helper binding");
  keys(invocation,["status","invocations","reservation","checkpoint"],"unpublished invocation fields");
  need(invocation.status === "CLOSED_PERSISTED_SINGLE_STAGE" && invocation.invocations === 1,
       "one actual completed invocation, not a replay or an already-published invocation");
  need(Array.isArray(events),"original seal event list");
  plain(receipt); plain(oldProgress.value); plain(reservation.value);
  const exactRaw = await whole(FIXED.exact,200000);
  const Exact = Function("return (" + exactRaw + "\n)")()(H);
  need(Exact && typeof Exact.parse === "function","fixed lossless metadata parser");
  const oldProgressRaw = await whole(oldProgress.pin,8*1024*1024);
  const reservationRaw = await whole(reservation.pin,400000);
  need(same(Exact.parse(oldProgressRaw).value,oldProgress.value)
       && same(Exact.parse(reservationRaw).value,reservation.value),"whole published root metadata values");
  const progress = oldProgress.value, rv = reservation.value;
  keys(progress,FIXED.progress_keys,"exact root progress schema keys");
  need(oldProgress.pin.path === FIXED.root + "root-progress.json"
       && progress.schema === "heptatorch.root.Power-durable-stage-progress.v1",
       "actual published progress locator/schema");
  need(same(progress.entry,FIXED.entry) && same(progress.input,FIXED.input)
       && same(progress.program,FIXED.program),"unchanged entry/input/program");
  need(progress.actual_evidence_complete === false
       && progress.additional_archive_or_log_GETs === 0
       && progress.publication_required_before_advancing === true,"uncompleted original evidence domain");
  for (const k of ["native_numeric_qualification","full_PyTorch_qualification",
                   "qualification_transferred_to_4397","qualification_transferred_to_4400"])
    need(progress[k] === false,"no prior qualification promotion " + k);
  need(progress.old_C55 && progress.old_C55.invocations === 1
       && progress.old_C55.replay_permitted === false,"C55 remains closed");
  need(progress.successful_stage_count === sequence && Array.isArray(progress.stages)
       && progress.stages.length === sequence,
       "exact next stage in whole progress");
  let countedCases = 0;
  for (let i=0;i<progress.stages.length;i++) {
    const row = progress.stages[i];
    keys(row,["sequence","intent","receipt"],"entire previous progress stage shape");
    need(row.sequence === i && row.receipt.phase !== "final","prior stage sequence and nonterminal prefix");
    if (row.receipt.phase === "case") {
      need(row.receipt.ordinal === countedCases && i === countedCases + 1,"prior cases in exact order");
      countedCases++;
    }
    pin(row.intent,400000); pin(row.receipt.checkpoint,400000);
  }
  need(countedCases === progress.successful_case_count && countedCases <= 37,
       "case count is derived only from case rows");
  need(sequence === 0 ? progress.last_checkpoint === null
       : same(progress.last_checkpoint,progress.stages[sequence-1].receipt.checkpoint),
       "whole previous checkpoint matches last published row");
  need(same(progress.next_reservation,reservation.pin)
       && same(invocation.reservation,reservation.pin),"published next reservation and actual invocation agree");
  const newKeys = ["schema","sequence","entry","input","program","previous_checkpoint",
    "implementation_review","independent_peer","original_archive_log_transport_closed",
    "old_C55_replay_forbidden","actual_invocations_at_reservation","maximum_invocations",
    "on_interruption","stage_selection"];
  if (rv.schema === "heptatorch.root.Power-finite-stage-reservation.v1")
    keys(rv,FIXED.legacy_reservation_keys,"entire legacy case reservation keys");
  else {
    need(rv.schema === "heptatorch.root.Power-fixed-entry-stage-reservation.v2","fixed-entry reservation schema");
    keys(rv,newKeys,"entire deferred reservation keys");
    need(rv.stage_selection === "FIXED_ENTRY_INPUT_PREVIOUS_CHECKPOINT","reader alone selects next phase");
  }
  need(rv.sequence === sequence && same(rv.previous_checkpoint,progress.last_checkpoint)
       && same(rv.entry,FIXED.entry) && same(rv.input,FIXED.input)
       && same(rv.program,FIXED.program)
       && same(rv.implementation_review,FIXED.implementation_review)
       && same(rv.independent_peer,FIXED.independent_peer)
       && rv.original_archive_log_transport_closed === true
       && rv.old_C55_replay_forbidden === true
       && rv.actual_invocations_at_reservation === 0 && rv.maximum_invocations === 1
       && rv.on_interruption === "Preserve sealed intent/checkpoint/failure pins; no automatic retry.",
       "complete fixed reservation authorities and no-replay policy");
  keys(receipt,["schema","status","checkpoint","result","phase","ordinal","no_automatic_next_stage",
    "original_programs_executed","qualifications_not_promoted","io"],"entire returned receipt shape");
  const phase = receipt.phase, ordinal = receipt.ordinal, final = phase === "final";
  need(receipt.schema === "heptatorch.power-durable-stage.receipt.v1"
       && receipt.status === (final ? "COMPLETE_ORIGINAL_EVIDENCE_CONVERGED"
                                     : "PERSISTED_STAGE_AWAITING_NEXT_EXEC")
       && receipt.no_automatic_next_stage === true && receipt.original_programs_executed === false
       && receipt.qualifications_not_promoted === true,"actual successful receipt and no promotion");
  need(["profile","case","owner-audit","owners","transport","functional","external","members","api","final"].includes(phase),
       "known actual returned phase");
  if (phase === "case")
    need(Number.isSafeInteger(ordinal) && ordinal >= 0 && ordinal < 37
      && ordinal === progress.successful_case_count && sequence === ordinal + 1,
      "returned case is the exact next original case0..36");
  else need(ordinal === null && (phase === "profile"
      ? sequence === 0 && progress.successful_case_count === 0
      : progress.successful_case_count === 37), "actual noncase domain and null ordinal");
  keys(receipt.io,["cache_entries","cache_raw_bytes","cache_limit_bytes","physical_reads",
    "physical_read_bytes","immutable_creates","immutable_created_bytes","refs_or_trees_written"],
    "entire fixed IO statistics");
  need(receipt.io.cache_entries === 0 && receipt.io.cache_raw_bytes === 0
       && receipt.io.cache_limit_bytes === 0 && receipt.io.refs_or_trees_written === false,
       "original zero-cache/ref boundary");
  if (own(rv,"phase"))
    need(rv.phase === phase && rv.ordinal === ordinal,"legacy reservation matches actual returned phase");
  const stageLabel = seq + "-" + phase + (ordinal === null ? "" : "-" + String(ordinal).padStart(2,"0"));
  const stageRoot = FIXED.output_prefix + "/" + stageLabel;
  pin(receipt.checkpoint,400000);
  need(same(invocation.checkpoint,receipt.checkpoint),"actual invocation checkpoint identity");
  const checkpointRaw = await whole(receipt.checkpoint,400000);
  const cp = Exact.parse(checkpointRaw).value;
  keys(cp,["schema","status","complete","sequence","phase","ordinal","audited_members","bindings",
    "previous","intent","read_facts","owner_readback","result","actual_original_programs_executed",
    "all_previous_stages_whole_checkpoint_read","raw_original_bodies_in_global_store"],
    "whole checkpoint exact fields");
  need(cp.schema === "heptatorch.power-durable-stage.checkpoint.v1"
       && cp.status === "PASS_PERSISTED_ORIGINAL_EVIDENCE_STAGE" && cp.complete === true
       && integer(cp.sequence,127,"checkpoint sequence") === sequence
       && cp.phase === phase && same(cp.ordinal,ordinal)
       && same(cp.previous,progress.last_checkpoint) && same(cp.bindings,FIXED.bindings)
       && cp.actual_original_programs_executed === false
       && cp.all_previous_stages_whole_checkpoint_read === true
       && cp.raw_original_bodies_in_global_store === false,
       "complete original checkpoint and fixed binding");
  need(receipt.checkpoint.path === stageRoot + "/checkpoint.json"
       && cp.intent.path === stageRoot + "/intent.json"
       && cp.result.logical_path === stageRoot + "/result.json","exact returned stage locators");
  const intentEvents = events.filter(x => x && x.event === "POWER_STAGE_INTENT_SEALED");
  const successEvents = events.filter(x => x && x.event === "POWER_STAGE_CHECKPOINT_SEALED");
  need(intentEvents.length === 1 && successEvents.length === 1
       && !events.some(x => x && x.event === "POWER_STAGE_FAILURE_SEALED")
       && events.indexOf(intentEvents[0]) < events.indexOf(successEvents[0]),"one ordered original intent/success seal");
  const intentEvent = intentEvents[0], sealEvent = successEvents[0];
  need(same(intentEvent.intent,cp.intent) && same(sealEvent.checkpoint,receipt.checkpoint)
       && intentEvent.stage.phase === phase && same(intentEvent.stage.ordinal,ordinal)
       && sealEvent.phase === phase && same(sealEvent.ordinal,ordinal)
       && sealEvent.complete === final,"all original seal event links and terminal event flag");
  const intentRaw = await whole(intentEvent.intent,400000), intent = Exact.parse(intentRaw).value;
  keys(intent,["schema","bindings","previous","sequence","stage","actual_stage_result_not_yet_available"],
       "complete original intent fields");
  keys(intent.stage,["phase","ordinal","members"],"complete actual intent stage fields");
  need(intent.schema === "heptatorch.power-durable-stage.intent.v1"
       && same(intent.bindings,cp.bindings) && same(intent.previous,cp.previous)
       && same(intent.sequence,cp.sequence) && intent.stage.phase === phase
       && same(intent.stage.ordinal,ordinal) && same(intent.stage.members,cp.audited_members)
       && intent.actual_stage_result_not_yet_available === true,
       "whole intent/checkpoint/receipt sequence, phase, ordinal, previous and members");
  need(same(cp.result,receipt.result),"complete result descriptor shared by checkpoint and receipt");
  const descriptor = receipt.result;
  keys(descriptor,["schema","logical_path","identity","encoding","parts",
    "derived_metadata_not_original_evidence","all_parts_whole_read_back"],"whole result descriptor fields");
  need(descriptor.schema === "heptatorch.derived-power-stage-metadata.v1"
       && descriptor.encoding === "utf-8" && descriptor.derived_metadata_not_original_evidence === true
       && descriptor.all_parts_whole_read_back === true,"derived metadata only, not reconstructed evidence");
  identity(descriptor.identity,16*1024*1024);
  need(Array.isArray(descriptor.parts) && descriptor.parts.length > 0
       && descriptor.parts.length <= Math.ceil(16*1024*1024/400000)+1,"bounded complete real result parts");
  let offset = 0;
  const partTexts = [], resultPins = [];
  for (let i=0;i<descriptor.parts.length;i++) {
    const part = descriptor.parts[i];
    keys(part,["ordinal","byte_offset","pin"],"complete physical part row");
    need(part.ordinal === i && part.byte_offset === offset
         && part.pin.path === descriptor.logical_path + ".parts/" + String(i).padStart(4,"0") + ".jsonpart",
         "real contiguous result part ordinal/offset/path");
    const n = integer(part.pin.bytes,400000,"part bound");
    need(n > 0 || descriptor.parts.length === 1 && descriptor.identity.bytes === 0,"empty whole only");
    partTexts.push(await whole(part.pin,400000)); resultPins.push(part.pin);
    offset += n; need(offset <= descriptor.identity.bytes,"no appended result bytes");
  }
  let resultRaw = partTexts.join("");
  need(offset === descriptor.identity.bytes && same(H.identity(resultRaw),descriptor.identity),
       "complete result bytes and both whole hashes; no logical SHA GET");
  let result = Exact.parse(resultRaw).value;
  keys(result,["schema","phase","ordinal","value"],"whole stage result wrapper");
  need(result.schema === "heptatorch.power-durable-stage.result.v1"
       && result.phase === phase && same(result.ordinal,ordinal),"actual full result wrapper matches stage");
  if (phase === "case") {
    need(integer(result.value.case_ordinal,36,"case result ordinal") === ordinal
      && integer(result.value.record_first,110,"first record") === ordinal*3
      && integer(result.value.record_end,111,"end record") === ordinal*3+3
      && result.value.comparisons.length === 3 && result.value.native_cases.length === 1,
      "one actual original case interval only");
  }
  if (final) {
    const v = result.value;
    need(v.schema === "heptatorch.power-complete-evidence-reader.result.v1"
         && v.status === "PASS_COMPLETE_ORIGINAL_POWER37_CASE_OWNER_TRANSPORT_BYTES_ONLY"
         && v.complete === true && v.actual_evidence_complete === true
         && v.complete_case_comparisons.length === 111 && v.complete_case_release_results.length === 37,
         "complete independent final convergence result");
    for (const k of ["complete_original_native_parent_readback","original_programs_executed",
      "actual_Torch_reexecuted","actual_HIA_reexecuted","protocol_frames_reexecuted",
      "new_protocol_or_memory_population","independent_live_process_table_rechecked",
      "native_numeric_qualification","full_PyTorch_qualification",
      "CPU_source_installation_qualification","qualification_transferred_to_4397"])
      need(v[k] === false,"preserved final false qualification " + k);
    need(integer(v.new_numerical_cases,0,"no new numerical cases") === 0
      && own(v,"external_original_admission_pending"),"no new population or invented external admission");
    need(same(v.packet,FIXED.bindings.packet) && same(v.manifest,FIXED.bindings.manifest)
      && same(v.original_target,FIXED.original_scope.target)
      && same(v.original_artifact,FIXED.original_scope.artifact),"unchanged original evidence target");
    const chain = progress.stages.map(row => ({phase:row.receipt.phase,ordinal:row.receipt.ordinal,
      pin:row.receipt.checkpoint,result_identity:row.receipt.result.identity}));
    need(v.staged_recovery.schema === "heptatorch.power-durable-stage.convergence.v1"
      && v.staged_recovery.all_original_c9f_predicates_partitioned === true
      && v.staged_recovery.original_closed_entry_invoked === false
      && v.staged_recovery.every_stage_persisted_before_next_exec === true
      && integer(v.staged_recovery.raw_global_cache_bytes,0,"zero original raw cache") === 0
      && same(v.staged_recovery.stage_code_and_input,FIXED.bindings)
      && same(v.staged_recovery.whole_checkpoint_chain,chain),
      "final includes entire preceding chain, not its own checkpoint");
  }
  const validation = {phase,ordinal,sequence,result_identity:descriptor.identity,
    complete_metadata_parts:resultPins.length,original_body_reads:0,
    final_original_evidence_converged:final,native_numeric_qualification:false,
    full_PyTorch_qualification:false,qualification_transferred:false};
  result = null; resultRaw = null; partTexts.length = 0;
  const nextSeq = String(sequence+1).padStart(3,"0"), nextKey = "R1757:PowerStaged:Reservation:" + nextSeq;
  need(!load(nextKey),"no preinstalled future reservation before this publication");
  // All local publication preparation remains under this label. No formal Root
  // progress/reservation/invocation changes occur before publish() has returned.
  const prepared = {validation,receipt,invocation,events,reservation,expected_progress:oldProgress.pin,
    expected_execution_workflow,pins:[],status:"VALIDATED_PENDING_IMMUTABLE_PREPARATION"};
  store(label + ":Prepared",prepared);
  async function putJSON(role,locator,value) {
    plain(value);
    const p = await IO.json(locator,value);
    const back = await whole(p,16*1024*1024);
    need(same(Exact.parse(back).value,value),"entire new derived root metadata readback: " + role);
    prepared.pins.push(p); store(label + ":Prepared",prepared);
    onSeal({event:"POWER_STAGE_PUBLICATION_PREPARED_PIN",sequence,phase,role,pin:p});
    return p;
  }
  const receiptPin = await putJSON("receipt",FIXED.root + "root-receipts/" + seq + "-receipt.json",receipt);
  let nextValue = null, nextPin = null;
  if (!final) {
    nextValue = {schema:"heptatorch.root.Power-fixed-entry-stage-reservation.v2",
      sequence:sequence+1,entry:FIXED.entry,input:FIXED.input,program:FIXED.program,
      previous_checkpoint:receipt.checkpoint,implementation_review:FIXED.implementation_review,
      independent_peer:FIXED.independent_peer,original_archive_log_transport_closed:true,
      old_C55_replay_forbidden:true,actual_invocations_at_reservation:0,maximum_invocations:1,
      on_interruption:"Preserve sealed intent/checkpoint/failure pins; no automatic retry.",
      stage_selection:"FIXED_ENTRY_INPUT_PREVIOUS_CHECKPOINT"};
    nextPin = await putJSON("next-reservation",
      FIXED.root + "root-reservations/" + nextSeq + "-next-fixed-entry.json",nextValue);
    store(label + ":NextReservation",{pin:nextPin,value:nextValue});
  }
  const progressValue = powerPublicationTransition(progress,
    {sequence,phase,ordinal,intent:intentEvent.intent,receipt,checkpoint:receipt.checkpoint},nextPin);
  keys(progressValue,FIXED.progress_keys,"progress retains all and only original fields");
  for (const k of FIXED.progress_keys)
    if (!["stages","last_checkpoint","successful_stage_count","successful_case_count",
          "next_reservation","actual_evidence_complete"].includes(k))
      need(same(progressValue[k],progress[k]),"complete retained progress field " + k);
  const progressPin = await putJSON("progress",oldProgress.pin.path,progressValue);
  store(label + ":Progress",{pin:progressPin,value:progressValue});
  const marker = "## Earlier detailed implementation snapshot\n", at = active.raw.indexOf(marker);
  need(at >= 0,"complete historical active-document marker");
  const tail = active.raw.slice(at);
  need(H.identity(tail).sha256 === "601bf0b3871a2ae29c4bba52d4ce01619111e4aa5b903d4157704df9fcd00a2f",
       "unchanged complete historical active-document tail");
  let header = active.raw.slice(0,at);
  const phaseText = phase === "case" ? "case " + ordinal : phase;
  const continuationText = final
    ? "The independent final stage has converged the fixed original evidence; no next invocation is reserved."
    : "The fixed entry, input and previous checkpoint alone will select the next stage; one invocation is reserved only after publication.";
  const powerText = "Power's fixed old 86c827 evidence has completed " + progressValue.successful_case_count
    + " of 37 original cases through " + progressValue.successful_stage_count
    + " separately sealed finite stages. The latest stage is " + phaseText + " (sequence " + seq
    + "), with " + receipt.io.physical_reads + " whole physical reads / "
    + receipt.io.physical_read_bytes + " bytes and zero cached raw bytes. "
    + continuationText + " No old log/archive was fetched. Native numerical, full-PyTorch and CPU installation qualification remain pending; no Power qualification transfers to 4397, 4400 or 4403. The formal acceptance baseline remains HOLD 0/17.";
  const live = /Power's fixed old 86c827 evidence[^\n]*\n/g;
  need((header.match(live)||[]).length === 1,"one actual live Power paragraph");
  header = header.replace(live,powerText+"\n");
  for (const edit of status_replacements) {
    keys(edit,["before","after"],"explicit status replacement fields");
    need(typeof edit.before === "string" && edit.before.length > 0 && typeof edit.after === "string"
         && header.split(edit.before).length === 2,"unique supplementary status replacement");
    header = header.replace(edit.before,edit.after);
  }
  const activeRaw = header + tail, activePin = await IO.put(active.pin.path,activeRaw);
  need(await whole(activePin,16*1024*1024) === activeRaw,"whole new active-document readback");
  prepared.pins.push(activePin); store(label + ":Prepared",prepared);
  onSeal({event:"POWER_STAGE_PUBLICATION_PREPARED_PIN",sequence,phase,role:"active-document",pin:activePin});
  store(label + ":Active",{pin:activePin,raw:activeRaw,expected_before:active.pin});
  const recovery = {schema:"heptatorch.root-hosted-recovery-index.v"+version,
    checkpoint:"Power-stage-"+seq+"-"+phase+"-complete-original-evidence-persisted",
    base:base.pin,head_before_checkpoint:head,actual_target:target.pin,actual_spec:target.spec,
    actual_job_last_metadata:job ? {id:job.id,status:job.status,conclusion:job.conclusion,
      run_attempt:job.run_attempt,head_sha:job.head_sha} : null,
    current_execution_workflow:expected_execution_workflow,
    original_CLOSED_transports_and_entries:"inherit base unchanged; no replay",
    Power_progress:progressPin,Power_successful_stages:progressValue.successful_stage_count,
    Power_successful_cases:progressValue.successful_case_count,
    Power_new_closed_stage:{sequence,phase,ordinal,invocations:1,intent:intentEvent.intent,
      receipt_pin:receiptPin,receipt},
    Power_next_reservation:nextPin,Power_original_evidence_complete:final,
    finite_publication_helper:self.pin,additional_evidence:extra_recovery,active_document:activePin,
    formal_acceptance:baseline.value.formal_acceptance,formal_acceptance_status:"HOLD0/17",
    restore_order:[
      "Restore base and all inherited CLOSED entries/transports.",
      "Sequence "+seq+" / "+phaseText+" completed once; never replay the fixed reader.",
      final ? "Final original evidence convergence is terminal; do not create or invoke a next reservation."
            : "Read published progress and reservation; fixed entry/input/previous checkpoint selects sequence "+nextSeq+".",
      "Only a new exact registered completed job may be captured once; all old logs and archives remain closed.",
      "No native numerical, full-PyTorch, CPU installation or SOURCE qualification is promoted."
    ]};
  const recoveryPin = await putJSON("recovery-index",
    "continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v"+version+"/INDEX.json",recovery);
  store(label + ":Recovery",{pin:recoveryPin,value:recovery});
  const payload = [intentEvent.intent,receipt.checkpoint,...resultPins,receiptPin,
    ...(nextPin?[nextPin]:[]),progressPin,activePin,recoveryPin,...extra_payload];
  const byPath = new Map();
  for (const p of payload) {
    pin(p);
    need(!byPath.has(p.path) || same(byPath.get(p.path),p),"complete payload identity collision");
    if (p.path === expected_execution_workflow.path)
      need(same(p,expected_execution_workflow),"this publisher cannot replace the active execution workflow");
    byPath.set(p.path,p);
  }
  const unique = [...byPath.values()];
  const current = unique.map(p => p.path === oldProgress.pin.path ? oldProgress.pin
    : p.path === active.pin.path ? active.pin : p);
  current.push(base.pin,recovery.formal_acceptance,expected_execution_workflow,self.pin,
    FIXED.entry,FIXED.input,FIXED.program,FIXED.exact,FIXED.implementation_review,FIXED.independent_peer);
  const currentByPath = new Map();
  for (const p of current) {
    need(!currentByPath.has(p.path) || same(currentByPath.get(p.path),p),
         "complete current-lease identity collision");
    currentByPath.set(p.path,p);
  }
  const uniqueCurrent = [...currentByPath.values()];
  prepared.status = "COMPLETE_PREPARED_PAYLOAD_REQUIRING_ROOT_LEASE_AND_PUBLICATION";
  prepared.payload = unique; prepared.current = uniqueCurrent;
  store(label + ":Prepared",prepared);
  const lease = await Function(load("R660:LeaseHelper")+";return reviewPublicationLease")()
    (H,IO,G,load,store,label,uniqueCurrent,unique,[],tree);
  store(label + ":Lease",lease);
  const publication = await Function(load("R348:Publication:Helper")+";return publish")()
    (label,"Retain complete original Power "+phaseText+" evidence and exact continuation",
     unique,H,IO,G,tools,load,store);
  // Only the successful return from the existing root publisher permits these
  // formal state changes. Every preceding explicit store used the prepared label.
  store(label + ":Published",publication);
  store("Root:ActiveStatus",load(label + ":Active"));
  store("RecoveryV"+version+":Index",load(label + ":Recovery"));
  store("Root:LatestRecoveryIndex",load(label + ":Recovery"));
  store("Root:PowerStaged:Progress",{...load(label + ":Progress"),publication});
  store(nextKey,final ? null : load(label + ":NextReservation"));
  store("R1757:PowerStaged:Invocation:"+seq,{...invocation,publication});
  return {publication,sequence,phase,ordinal,receipt_pin:receiptPin,progress:progressPin,
    successful_cases:progressValue.successful_case_count,recovery:recoveryPin,next:nextPin,
    actual_evidence_complete:final,native_numeric_qualification:false,
    full_PyTorch_qualification:false,qualification_transferred:false};
}
