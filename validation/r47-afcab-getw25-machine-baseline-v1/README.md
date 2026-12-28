# Original afcab machine baseline for the 25 getter forwarders

The original 64-object machine image was fully read with its unchanged stack inspector. The selected 25 existing getter bodies occupy 23,550 text bytes in total: 942 bytes and a 992-byte decoded frame each. All 32 aliases occupy 30,144 bytes. The 16,756,736-byte native image has 20,480 bytes of headroom below the original 16-MiB limit.

This measurement describes the existing afcab image. Replacement wrapper text, the new linked image and the new longest stack path remain unmeasured. Source instruction savings are not counted as machine savings.

## Exact original records

The 508,461-byte base64 file in selection reconstructs a 381,343-byte zlib stream (58750c305d91576dbb27746899d66670556c028d920632e8dcdfca171efe5938). It decodes to the complete 3,457,648-byte original 64-unit stack and call-graph record (079d07bd5b053e19b390860377d79477810e1a2ab8d45c110c8c9cbf3ae65fe9). The selection controller round-tripped this exact stream; root independently read and checked the complete transported and compressed bytes. Complete source and object files remain in the original cold-build directory identified by BUILD.json.

The actual read-only census completed in 0.7601651519944426 seconds under 30 CPU seconds, 1 GiB address space and a 60-second alarm. Namespace-qualified selection and lossless transport completed in 17.109823841019534 seconds under 10 CPU seconds, 512 MiB address space and a 60-second alarm. These are explicit POSIX limits, not cgroup measurements. No compiler, linker, native tensor process or Torch process was run by either stage.

## Preserved selection failure

The first census selected 34 records, contrary to its initial assumption of 33. The private rng03 getw function shares a name with the exported runtime reader. The failed original request, complete output and exit status are retained in census_v1_failed. V2 retained every original full-object, source, stack and native hash check and exposed the complete selection for review. The final selection explicitly distinguishes scan3920v1_00 exported getw from rng03 private getw, then matches all 25 full SPEC preimages to their exact cold-source units.

The old maximum stack path is 459,408 bytes plus the original 4,096-byte reserve, totaling 463,504 bytes. New wrappers add calls, so a new full stack measurement is still required. The seven aliases in units already at their signature limit remain outside the 25-body proposal.
