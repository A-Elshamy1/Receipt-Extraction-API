# 001: Use CORD for evaluation

**Status:** accepted

## Context
We need real receipts with known correct answers. We considered CORD and SROIE.

## Decision
Use CORD. Its licence is stated clearly (CC BY 4.0), and the public release has
1,000 receipts split into 800 train, 100 dev and 100 test.

## Consequences
- Receipts are Indonesian, so results do not prove accuracy on Arabic receipts.
- Store and payment labels are not in the public release.
- Tune on dev only. Use test for the final result.
- SROIE can be reconsidered if its licence is confirmed.
