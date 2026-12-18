# Strict complete actual3206 success-report receiver

This module receives the already completed original native run 50265253324 and job 155033555670 through the independent read-only window workflow. It never reruns native code, Torch, the original qualifier or archived Python. All 53 requested original files must arrive in full before its final receipt can pass. The original failed Owner69 run is not reclassified.

## Exact input and byte coverage

Call the factory with the fixed whole SHA256 identity helper, then call admitSources with exactly the 21 full source strings listed in dependencies.json. The module checks their complete bytes, reproduces all three whole-function derivations and both inverses, checks the eight unchanged bootstrap bodies and verifies the complete original official capture. The shared strict JSON, UTF8, streaming SHA256 and zlib/chunk decoder sources are unchanged.

receivePreparation requires the entire official run/jobs/artifacts metadata, the actual published head, and the complete preparation job log. It receives all 11 preparation streams, binds the immutable handoff artifact and verifies all complete container, original source, stage custody, original control and report-structure proofs. This prepares an open receipt; it does not claim that the original reports have arrived.

receiveWindow requires the next consecutive window and its complete official metadata and log. It refuses unknown binary-shaped records, unknown roles or fields, duplicated or missing chunks, interleaved streams, changed index bytes, repeated or reordered file parts, gaps, overlaps, extra handoff members, wrong whole hashes, incomplete EOF and unfinished windows. Each decoded part is at most 1 MiB. Every part's actual encoded size is at most 1,400,000 characters, and every entire log's binary payload is at most 4 MiB. The unchanged decoder retains its original 4 MiB format ceiling; the tighter per-part limit is checked separately. This admits the valid 86th 16 KiB chunk at the 1 MiB raw boundary without changing the original codec.

The host accumulates one whole-file SHA256 in order. No UTF8 decoding occurs at arbitrary part boundaries. A multi-byte scalar may cross a boundary; complete-file UTF8 decoding is used only for the small original pure/reference/process files. Their combined retained size is bounded to 16 MiB. The large qualification report, application report, cold-binding report and original manifest are never concatenated or parsed in host memory. Every original byte is nevertheless received and preserved, and each complete logical file must match its original SHA256.

## Durable callback

receiveWindow is asynchronous and requires persist_part. The callback receives complete_storage_text and complete_storage_identity. The text is an ASCII JSON envelope containing the entire original part as canonical base64, its exact interval, complete original file identity and immutable original/current archive bindings. Store that whole text in a Git blob with UTF8 encoding and read back the entire blob. Return:

    {blob: "<actual 40-character Git object ID>",
     complete_readback_text: "<the entire returned blob text>"}

The receiver requires exact whole-text equality, independently decodes the full stored base64 and compares every original byte before updating the running hash or advancing its part cursor. Blob references without a complete readback are rejected. The final receipt lists every durable envelope and its whole identity. This encoding also safely preserves binary data and a UTF8 scalar split between adjacent windows.

The writer callback is an explicit trusted I/O boundary. The generic controls use an in-memory callback marked as a fixture; they do not claim actual GitHub writes. Actual receipt must use real create_blob and fetch_blob calls, and the enclosing complete official/log capture must itself be frozen.

## API

Use receiveAll for a single uninterrupted asynchronous receiving operation:

    const host = createCurrent3206SuccessReportWindows(identity);
    const admitted = host.admitSources(completeSourceStrings);
    const receipt = await host.receiveAll(admitted, {
      preparation: {
        expected_head: publishedHead,
        complete_official: {run: runRaw, jobs: jobsRaw, artifacts: artifactsRaw},
        complete_job_log: fullPreparationLog
      },
      load_window: async index => ({
        complete_official: await receiveCompleteOfficialMetadata(),
        complete_job_log: await receiveEntireWindowLog(index)
      }),
      persist_part: actualGitBlobWriterAndWholeReadback,
      final_metadata: async () => receiveCompleteOfficialMetadata(),
      on_preparation: async result => freezeCompletePreparation(result),
      on_window: async result => freezeCompleteWindowReceipt(result)
    });

The lower-level receivePreparation, receiveWindow and finish methods allow the same operation within one module instance. Sessions are private and cannot be forged or serialized as a replacement for the bytes. A failed window poisons that session. After an interrupted host runtime, reconstruct admission and preparation, then replay the already frozen complete window logs in order. The durable callback may reuse the existing blob only after a fresh full readback. This reconstructs the streaming hashes without rerunning the original computation or downloading the native artifact again.

finish requires all 53 complete files, every original part and all terminal official jobs/artifacts. It recomputes the unchanged 14-field comparison on the complete pure/reference reports, checks the original public gradient and cancellation payloads, and joins those values to the whole original qualification report's comparison. It also binds the complete original qualifier argv, cwd, 900-second budget, stdout/stderr EOF, terminal receipt and actual successful bounded result.

The full original Owner CAS byte population is not downloaded into this host. Boundary Owner identities and the original qualifier's complete byte-comparison result remain separately described. Large report syntax, duplicate-key/nonfinite rejection and full embedded qualification equality are checked by the read-only Actions preparer on the complete files; the host verifies complete transferred file bytes and hashes. No global PyTorch-equivalence claim follows from this finite success.

## Source and controls boundary

controls runs four generic positive fixtures and 33 refusal controls, including the full 1 MiB / 86-chunk case and a split UTF8 scalar across a complete-file boundary. It retains the initial generic-fixture encoding error as authoring evidence. These controls and source review are not an actual archive receipt.

The production workflow downloads and scans the original 765142897-byte archive once. Subsequent workers only read the smaller immutable handoff. The actual number of windows and encoded bytes is computed from the real complete original files. There is no scheduled task, repeated native run or bulk Case12 workflow.
