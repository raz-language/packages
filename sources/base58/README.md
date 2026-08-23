# base58

Allocation-free Bitcoin-alphabet Base58 for Raz.

Version 0.1.0 provides strict encode/decode operations, preserves leading zero bytes as `1`, rejects ambiguous characters, and uses caller-owned output as bounded scratch. Use `encoded_capacity` and `decoded_capacity` when sizing buffers.
