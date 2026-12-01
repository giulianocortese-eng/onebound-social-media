# Metricool handoff
Brand 8474456; Instagram only; Europe/Zurich.

Before scheduling any NEW pipeline output:
1. Read brand/master-layouts.json from main. If status is not production, STOP; no Metricool write, including drafts.
2. Require a manifest for the exact caption, format, template, reviewed media files and hashes. Execute quality-control/release_gate.py on the manifest in a trusted checkout. Any nonzero exit, missing tool or missing evidence means STOP.
3. Independently verify the original sources against brand/approved-sources.json and brand/video-library.json; never trust self-declared source hashes or visual review. Require documented visual review of the exact output, including demo disclosure and privacy. Reject generated product UI.
4. Verify exact caption and media bytes match the reviewed manifest, including after upload. Check #onebound exactly once and demo caption disclosure where applicable.
5. Read Metricool scheduled posts and check duplicate content and publication slot. Only then call createScheduledPost for Instagram, autoPublish=true, draft=false. Verify returned post ID, media, caption, time and provider status; reconcile calendar only after confirmed scheduling.
6. If any check cannot be performed, report blocked, never claim scheduled.

Current status: staging. release_gate.py intentionally rejects every release until reviewed production integration is implemented. Existing legacy pipeline remains separate; this document does not activate it or change already scheduled posts.
