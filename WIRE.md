# Space mirror: szl-chief-engineer

[Hugging Face snapshot](https://huggingface.co/spaces/SZLHOLDINGS/szl-chief-engineer/tree/491c3384e14f60a915b1e3656e856c31f3982c19) · [file digests](SPACE_LOCK.json)

This backing repository mirrors the Space at the linked revision, with one declared README rendering change. It does not publish to Hugging Face. The lock covers all files from that snapshot except the provider's LFS attributes. The GitHub license, tools, workflows, lock and wire records are local metadata.

The README renders one private source-repository link as plain text, preserving the privacy correction in PR #9. `readme_projection` records this exact transformation. The checker reverses that rendering in memory and verifies the original locked bytes and digest; every other README byte remains covered. The source revision and file digests remain unchanged. Missing, duplicate, or altered projection text fails the check. This declaration does not claim that the locally rendered README is byte-identical to the Hub card.

The LAP148 serialization error replaced some files with a 15-byte JavaScript object marker. WIRE_MANIFEST.json is the historical import record, not the current inventory. Prior notes and any GitHub-specific card text are retained in git history at 3def0c60f0fe1198f1a98aedd06f46e275351b6a. The Space card is restored from the snapshot.

Run `python3 -I -B tools/check_mirror.py` to compare the committed mirror with its lock. This does not attest the running service or track a moving Hub branch. To update, review a pinned Space revision, compare the full set of Git blob bytes, and update the lock and content together.

The upstream application lives in szl-gpu-bridge (`szl-holdings/szl-gpu-bridge/tree/main/hf-spaces/szl-chief-engineer`, private repository; link removed). This snapshot describes the deployed copy; upstream parity is a separate check.
