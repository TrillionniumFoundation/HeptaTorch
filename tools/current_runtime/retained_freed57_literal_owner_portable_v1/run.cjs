"use strict";
// Portable filesystem adapter. The six frozen source inputs and execution wrapper
// are unchanged. This file does not resume from a captured Owner or run native code.
const fs = require("node:fs/promises");
const path = require("node:path");
const crypto = require("node:crypto");
const BINDINGS = {
  "schema": "retainedfreed57.portable-six-inputs.v1",
  "candidate_publication": "da81643e8d434088d0860efbd09c96bdebb9b9b4",
  "preparation": {
    "file": "preparation.json",
    "blob": "07349f2c859c62d58459dc9a146340dd5fc46af2",
    "bytes": 563339,
    "sha256": "9352afd7e8069544fb3778f11b479a657cfc97f5ec92a4224350ced472700796"
  },
  "wrapper": {
    "file": "execution-wrapper.js",
    "blob": "2c9966286445414a6b780160cf529c03d0c8fc2d",
    "bytes": 5053,
    "sha256": "1a3c7ccc5322de40c86a872d389ac6e737dddedb74b9b7f633c4a923d70a34e6"
  },
  "parts": [
    {
      "file": "aggregate.part-0.hepta",
      "part": 0,
      "blob": "9247c69f66af1cae235281a1ccf8b30f92a98bef",
      "bytes": 3000000,
      "sha256": "a3f875c4878f186a847450032bc06dbd7bbcecdd160b8fc3de4f33f2176528c7"
    },
    {
      "file": "aggregate.part-1.hepta",
      "part": 1,
      "blob": "570f042c3786ceeb636644ae4138a0b6e1a2d0a4",
      "bytes": 3000000,
      "sha256": "7060fa941d4cd2891ada77579bd4ebbce8cb225179509e1e03ad4aa2d521a1c9"
    },
    {
      "file": "aggregate.part-2.hepta",
      "part": 2,
      "blob": "8eaa4a6875ab374d68907969bf80488d456278a4",
      "bytes": 3000000,
      "sha256": "d087437100b32d5cd203eac8a42ce13d171a847188395e2bb787bb8b886666e6"
    },
    {
      "file": "aggregate.part-3.hepta",
      "part": 3,
      "blob": "c78ddeb8e2c47123c647fcbbe61882f4aa96c917",
      "bytes": 2298351,
      "sha256": "2112dbce80b5c05e724b7a50c42a51a2a23b076f689b627656ba91f3a1649671"
    }
  ],
  "source": {
    "bytes": 11298351,
    "sha256": "c8e33d5cdd7e8029aeaf481ece43ff41af1aeed19c17dc16c3af2c95f030e2fc"
  },
  "Owner": {
    "bytes": 23247,
    "sha256": "4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"
  },
  "runner": {
    "bytes": 24281,
    "sha256": "187b99b58bd71801bee44cbc0f5d19f37bb2bbaed9b831a82c6d39eddb9d1abf"
  },
  "numeric_engine": {
    "bytes": 7993,
    "sha256": "9a9237cd7d69b5d92a6d0a1e8016bb6d2be1c2cb66e89b59753a8a906749688e"
  },
  "Owner_interpreter": {
    "bytes": 13638,
    "sha256": "c8dd22ee70a808834733e24294234d5cb80f3ea7f66972d3aa68892e15c6f242"
  },
  "fixture": {
    "bytes": 5506,
    "sha256": "e1f8315e1bc9e79342e921c4ef216fd586c6626854a2641adeed765dd35b972e"
  }
};

function need(ok, message) { if (!ok) throw new Error("portable retained57: " + message); }
function pin(raw) {
  const bytes = typeof raw === "string" ? Buffer.from(raw, "utf8") : raw;
  return {bytes: bytes.length, sha256: crypto.createHash("sha256").update(bytes).digest("hex")};
}
function same(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
function errorView(error) {
  return {name: error.name || "Error", message: String(error.message || error),
    code: error.code === undefined ? null : String(error.code),
    stack: typeof error.stack === "string" ? error.stack : null};
}
function losslessText(bytes, label) {
  const raw = bytes.toString("utf8");
  need(Buffer.from(raw, "utf8").equals(bytes), "complete valid UTF-8: " + label);
  return raw;
}
function parseArguments(argv) {
  const options = {};
  for (let i = 0; i < argv.length; i++) {
    const key = argv[i];
    need(key === "--input-root" || key === "--output", "unknown argument " + key);
    need(options[key] === undefined && i + 1 < argv.length, "duplicate/missing argument " + key);
    options[key] = argv[++i];
    need(options[key].length > 0, "empty argument " + key);
  }
  need(options["--input-root"] && options["--output"], "require --input-root and --output");
  return {inputRoot: path.resolve(options["--input-root"]), outputRoot: path.resolve(options["--output"])};
}
async function readExactInput(inputRoot, entry) {
  need(/^[A-Za-z0-9._-]+$/.test(entry.file), "fixed input basename");
  const filename = path.join(inputRoot, entry.file);
  const stat = await fs.lstat(filename);
  need(stat.isFile() && !stat.isSymbolicLink() && stat.size === entry.bytes,
    "regular exact-size input " + entry.file);
  const bytes = await fs.readFile(filename);
  need(same(pin(bytes), {bytes: entry.bytes, sha256: entry.sha256}),
    "whole immutable input SHA " + entry.file);
  return losslessText(bytes, entry.file);
}
async function createLocalStore(outputRoot) {
  // mkdir is exclusive: never use a prior execution directory and never resume.
  await fs.mkdir(outputRoot, {recursive: false});
  await fs.mkdir(path.join(outputRoot, "objects"));
  await fs.mkdir(path.join(outputRoot, "partial-writes"));
  const journal = await fs.open(path.join(outputRoot, "io-journal.jsonl"), "wx");
  const attempts = [], publications = [];
  let serial = 0, journalClosed = false;
  async function record(row) {
    const complete = {ordinal: attempts.length, ...row};
    attempts.push(complete);
    await journal.writeFile(JSON.stringify(complete) + "\n", "utf8");
    await journal.sync();
  }
  async function one(raw, label) {
    need(typeof raw === "string", "whole raw string for local archive");
    const bytes = Buffer.from(raw, "utf8"), identity = pin(bytes);
    need(losslessText(bytes, label) === raw, "lossless source serialization " + label);
    const filename = identity.sha256 + ".utf8";
    const relative = "objects/" + filename, target = path.join(outputRoot, relative);
    const temporary = path.join(outputRoot, "partial-writes", String(serial++) + ".partial");
    let handle = null;
    try {
      handle = await fs.open(temporary, "wx");
      await handle.writeFile(bytes);
      await handle.sync();
      await handle.close(); handle = null;
      try {
        // Hard-link creation is exclusive. Existing same-hash objects are accepted
        // only after complete readback equality; an incomplete temporary file is
        // retained on failure, never advertised as a complete object.
        await fs.link(temporary, target);
      } catch (error) {
        if (error.code !== "EEXIST") throw error;
      }
      const stat = await fs.lstat(target);
      need(stat.isFile() && !stat.isSymbolicLink() && stat.size === identity.bytes,
        "complete regular local object " + label);
      const readback = await fs.readFile(target);
      need(readback.equals(bytes) && same(pin(readback), identity),
        "complete local object readback " + label);
      await record({label, operation: "write-fsync-exclusive-link-whole-readback",
        status: "FULL_BYTES_EQUAL", relative_path: relative, ...identity});
      await fs.unlink(temporary);
      return {storage: "local_file", relative_path: relative, ...identity,
        whole_readback: true, published_to_git: false};
    } catch (error) {
      if (handle) { try { await handle.close(); } catch (_) {} }
      try { await record({label, operation: "write-or-readback", status: "FAILED",
        identity, temporary_relative_path: path.relative(outputRoot, temporary),
        complete_error: errorView(error)}); } catch (journalError) {
        process.stderr.write(JSON.stringify({status: "JOURNAL_WRITE_FAILED",
          original_error: errorView(error), journal_error: errorView(journalError)}) + "\n");
      }
      throw error;
    }
  }
  async function freezeRaw(raw, label) {
    const whole = pin(raw), step = /^[\x00-\x7f]*$/.test(raw) ? 3000000 : 900000;
    if (raw.length <= step) {
      const locator = await one(raw, label);
      publications.push({label, locator});
      return locator;
    }
    const parts = [];
    let start = 0, covered = 0;
    while (start < raw.length) {
      let end = Math.min(start + step, raw.length);
      if (end < raw.length && raw.charCodeAt(end - 1) >= 0xd800 &&
          raw.charCodeAt(end - 1) <= 0xdbff) end--;
      const part = await one(raw.slice(start, end), label + ":part" + parts.length);
      parts.push({part: parts.length, relative_path: part.relative_path,
        start_byte: covered, end_byte: covered + part.bytes,
        start_utf16: start, end_utf16: end, bytes: part.bytes,
        sha256: part.sha256, whole_readback: true});
      covered += part.bytes; start = end;
    }
    need(covered === whole.bytes, "complete ordered local byte coverage");
    const index = {schema: "heptatorch.complete-ordered-local-raw-parts.v1",
      label, whole, parts,
      raw_join: "Concatenate all complete raw UTF-8 parts in ordinal order with no separator.",
      whole_readback: true, published_to_git: false};
    const indexLocator = await one(JSON.stringify(index, null, 2) + "\n", label + ":index");
    const locator = {storage: "local_files", index: indexLocator, whole, parts,
      whole_readback: true, published_to_git: false};
    publications.push({label, locator});
    return locator;
  }
  async function close() {
    if (!journalClosed) { await journal.sync(); await journal.close(); journalClosed = true; }
  }
  return {one, freezeRaw, close, attempts, publications};
}
async function main() {
  const argv = process.argv.slice(2);
  if (argv.length === 1 && argv[0] === "--help") {
    process.stdout.write("node run.cjs --input-root PATH/inputs --output NEW_DIRECTORY\n");
    return;
  }
  const {inputRoot, outputRoot} = parseArguments(argv);
  const rootStat = await fs.lstat(inputRoot);
  need(rootStat.isDirectory() && !rootStat.isSymbolicLink(), "regular input root");
  need(inputRoot !== outputRoot && !inputRoot.startsWith(outputRoot + path.sep) &&
    !outputRoot.startsWith(inputRoot + path.sep), "separate input and new output directories");
  const entries = [BINDINGS.preparation, BINDINGS.wrapper, ...BINDINGS.parts];
  need(entries.length === 6 && new Set(entries.map(x => x.file)).size === 6 &&
    new Set(entries.map(x => x.blob)).size === 6, "exact six immutable inputs");
  // Read the two small inputs now. The unchanged wrapper requests each complete
  // aggregate part through readBlobRawString and performs its original full parse.
  const preparationRaw = await readExactInput(inputRoot, BINDINGS.preparation);
  const wrapperRaw = await readExactInput(inputRoot, BINDINGS.wrapper);
  const packet = JSON.parse(preparationRaw);
  const originalIdentity = new Function(packet.complete_identity_utility)().identity;
  need(same(originalIdentity(preparationRaw), pin(preparationRaw)) &&
    same(originalIdentity(wrapperRaw), pin(wrapperRaw)), "original identity bootstrap");
  need(same(originalIdentity(packet.complete_candidate_Owner), BINDINGS.Owner) &&
    same(originalIdentity(packet.complete_runner), BINDINGS.runner) &&
    same(originalIdentity(packet.complete_original_core_engine), BINDINGS.numeric_engine) &&
    same(originalIdentity(packet.complete_owner_interpreter), BINDINGS.Owner_interpreter) &&
    same(originalIdentity(JSON.stringify(packet.complete_fixture)), BINDINGS.fixture),
    "unchanged candidate Owner/runner/engine/interpreter/fixture");
  need(same(packet.complete_candidate_source_index.source, BINDINGS.source) &&
    packet.complete_candidate_source_index.parts.length === 4, "fixed complete source index");
  for (let i = 0; i < 4; i++) {
    const expected = BINDINGS.parts[i], actual = packet.complete_candidate_source_index.parts[i];
    need(actual.part === i && expected.part === i && actual.blob === expected.blob &&
      actual.bytes === expected.bytes && actual.sha256 === expected.sha256, "source part " + i);
  }
  const partsByBlob = new Map(BINDINGS.parts.map(x => [x.blob, x]));
  const requested = [];
  const archive = await createLocalStore(outputRoot);
  let executed = false, exitFailure = false;
  try {
    const context = await archive.one(JSON.stringify({
      schema: "retainedfreed57.portable-local-source-context.v1",
      status: "START_NOT_RESULT", created_UTC: new Date().toISOString(),
      process: {version: process.version, versions: process.versions,
        platform: process.platform, arch: process.arch, argv: process.argv},
      exact_six_inputs: BINDINGS, input_root: inputRoot,
      output_root: outputRoot, resume: false, injected_Owner: false,
      boundary: "Hosted source interpretation using unchanged HIA/Owner/runner/engine. No native, Python, or Torch execution."
    }, null, 2) + "\n", "portable-context");
    const result = await new Function("return (" + wrapperRaw + ");")()({
      packet,
      preparation_locator: {blob: BINDINGS.preparation.blob, bytes: BINDINGS.preparation.bytes,
        sha256: BINDINGS.preparation.sha256},
      wrapper_locator: {blob: BINDINGS.wrapper.blob, bytes: BINDINGS.wrapper.bytes,
        sha256: BINDINGS.wrapper.sha256},
      readBlobRawString: async blob => {
        const entry = partsByBlob.get(blob);
        need(entry && requested.length < 4 && entry.part === requested.length,
          "unchanged wrapper exact ordered four-part read");
        const raw = await readExactInput(inputRoot, entry);
        need(same(originalIdentity(raw), {bytes: entry.bytes, sha256: entry.sha256}),
          "original complete-part identity");
        requested.push(blob);
        return raw;
      },
      freezeRaw: async (raw, label) => {
        if (label === "final") {
          const envelope = JSON.parse(raw);
          const status = envelope.complete_report && envelope.complete_report.status;
          exitFailure = status !== "PASS_FINITE_LITERAL_OWNER_SOURCE_REGRESSION";
        }
        return archive.freezeRaw(raw, label);
      },
      notifyProgress: value => process.stdout.write(JSON.stringify({source_progress: value}) + "\n")
    });
    executed = true;
    need(requested.length === 4, "all four complete source parts consumed exactly once");
    const complete = await archive.one(JSON.stringify({
      schema: "retainedfreed57.portable-local-complete-result-locators.v1",
      status: exitFailure ? "SOURCE_EXECUTION_FAILED_COMPLETE_RESULT_PRESERVED" :
        "COMPLETE_SOURCE_EXECUTION_PASS_NATIVE_PENDING",
      portable_context: context, exact_six_inputs: BINDINGS, result,
      complete_publications: archive.publications,
      no_Owner_snapshot_resume: true, native: false, Python: false, Torch: false
    }, null, 2) + "\n", "portable-result-locators");
    process.stdout.write(JSON.stringify({complete_result: complete, exit_failure: exitFailure}) + "\n");
    if (exitFailure) process.exitCode = 1;
  } catch (error) {
    const failure = {schema: "retainedfreed57.portable-local-adapter-failure.v1",
      status: "ADAPTER_FAILED_NO_PASS", complete_error: errorView(error),
      unchanged_wrapper_returned: executed, requested_source_parts: requested,
      complete_successful_publications: archive.publications,
      exact_six_inputs: BINDINGS, native: false, Torch: false};
    try {
      const locator = await archive.one(JSON.stringify(failure, null, 2) + "\n", "portable-adapter-failure");
      process.stderr.write(JSON.stringify({adapter_failure: locator}) + "\n");
    } catch (preservationError) {
      process.stderr.write(JSON.stringify({unpreserved_adapter_failure: failure,
        preservation_error: errorView(preservationError)}) + "\n");
    }
    process.exitCode = 1;
  } finally {
    await archive.close();
  }
}
if (require.main === module) {
  main().catch(error => {
    process.stderr.write(JSON.stringify({status: "PORTABLE_START_OR_CLOSE_FAILED_NO_PASS",
      complete_error: errorView(error)}) + "\n");
    process.exitCode = 1;
  });
}
