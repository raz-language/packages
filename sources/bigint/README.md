# bigint

Caller-buffered arbitrary-precision unsigned integer arithmetic for Raz.

Version 0.1.0 represents numbers as little-endian 64-bit limbs in caller-owned memory and provides initialization, copy, comparison, addition, subtraction, and scalar multiplication without hidden allocation. Capacity failures and subtraction underflow are explicit.

The API is designed for cryptographic tooling, protocol codecs, exact counters, large identifiers, and higher-level numeric packages that need deterministic storage ownership.
