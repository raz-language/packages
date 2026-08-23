# Linux package backend qualification

Every official package is compiled as a real Linux executable, verified as ELF, and executed with both native backends.

| Package | Forge ELF + run | LLVM ELF + run |
| --- | --- | --- |
| `archive` | PASS | PASS |
| `base58` | PASS | PASS |
| `bech32` | PASS | PASS |
| `bigint` | PASS | PASS |
| `cbor` | PASS | PASS |
| `compression` | PASS | PASS |
| `crypto` | PASS | PASS |
| `csv` | PASS | PASS |
| `datetime` | PASS | PASS |
| `decimal` | PASS | PASS |
| `dns` | PASS | PASS |
| `encoding` | PASS | PASS |
| `graphql` | PASS | PASS |
| `http-router` | PASS | PASS |
| `http3` | PASS | PASS |
| `json` | PASS | PASS |
| `jwt` | PASS | PASS |
| `merkle` | PASS | PASS |
| `metrics` | PASS | PASS |
| `mmap` | PASS | PASS |
| `msgpack` | PASS | PASS |
| `multipart` | PASS | PASS |
| `oauth2` | PASS | PASS |
| `postgres` | PASS | PASS |
| `protobuf` | PASS | PASS |
| `quic` | PASS | PASS |
| `redis` | PASS | PASS |
| `regex` | PASS | PASS |
| `rlp` | PASS | PASS |
| `rpc` | PASS | PASS |
| `secp256k1` | PASS | PASS |
| `semver` | PASS | PASS |
| `serde` | PASS | PASS |
| `sqlite` | PASS | PASS |
| `ssz` | PASS | PASS |
| `testing` | PASS | PASS |
| `toml` | PASS | PASS |
| `tracing` | PASS | PASS |
| `uring` | PASS | PASS |
| `uuid` | PASS | PASS |
| `wasm-component` | PASS | PASS |
| `wasm-runtime` | PASS | PASS |
| `websocket` | PASS | PASS |
| `xml` | PASS | PASS |
| `yaml` | PASS | PASS |
| `zstd` | PASS | PASS |

**Result: 92/92 backend executable qualifications passed.**
