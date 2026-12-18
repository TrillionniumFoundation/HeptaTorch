# Retained failed independent local source-only Make

This records the available actual evidence of the independent local four-source Make attempt. The fixed 887-file intake was copied and verified before execution, and the original four Make source targets ran with -j8 under the original 9586-byte process supervisor (6300-second controller budget). No native compilation or Torch execution was performed. The original H controller's 8 GiB resource gate was neither changed nor credited.

The deepest typed_training3042_v1 composer exited -9 after its 2971 parent source passed. Its recorded stderr was empty and the receipt reported no forced cleanup or cleanup error. The original upper gates rejected the failure and Make exited 2; the local controller session exited 1. These are observed exit statuses. The precise cause is UNKNOWN. No cgroup memory.events/memory.max evidence was retrieved, so the record must not be described as a proved OOM.

The exact controller and previously captured tool results are preserved here. A later full postfailure input reread never dispatched because local transport failed. The environment then reset, losing the original local directories. Consequently the original separate runner.stdout, runner.stderr, runner.json and final local report are no longer available to this agent and are not reconstructed. Captured console chunks and read summaries are not substituted for those missing original artifacts.

Former output directory: /heptatorch-local-source-make-07fe418-v1. Former restored input directory: /tmp/heptatorch-source-offline-07fe418. These paths are historical and are not represented as currently present. No local retry is claimed. No resource gate, native or numerical qualification transfers from this failed attempt.
