# testing

Reusable assertions, deterministic property generators, shrinking, and benchmark statistics for Raz.

Version 0.2.0 provides caller-buffered structured failures, case-index tracking for parameterized tests, scalar/byte assertions, unbiased deterministic ranges, byte generation and in-place shuffling, reproducible property-runner state, scalar shrinking, deterministic fuzz mutation, and Welford benchmark statistics.

The package deliberately does not own output or process termination. Test executables decide how to render recorded failures and which exit code to return.

## Dependencies

None.

## Design rules

- Seeds and failing case indices are always available for reproduction.
- Assertion failure storage is caller-owned and bounded.
- Random generation is deterministic and is not presented as cryptographic randomness.

## Fuzzing

`testing::fuzz` adds deterministic in-place byte mutation and corpus seed copying. Mutation seeds and counts are explicit so every failing input can be reproduced exactly; the package still owns neither file discovery nor process termination.
