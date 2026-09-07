# Official package source catalog

The `sources/` workspace contains the editable implementations of the official Raz packages. Published registry archives live under `../packages/` and are immutable once released; changing a package source therefore means publishing a new semantic version.

This page is a source-tree index, not a release log. Each package README documents its API and design in more detail.

## Data formats and serialization

| Package | Version | Purpose |
| --- | ---: | --- |
| [`cbor`](cbor/) | 0.1.0 | Allocation-free CBOR encoding and decoding. |
| [`csv`](csv/) | 0.1.0 | Streaming CSV reading and bounded writing. |
| [`encoding`](encoding/) | 0.1.0 | Hex, Base32, Base64url, and checksums. |
| [`json`](json/) | 0.1.0 | Strict JSON parsing, writing, DOM access, and JSON Pointer. |
| [`msgpack`](msgpack/) | 0.1.0 | Allocation-free MessagePack encoding and decoding. |
| [`protobuf`](protobuf/) | 0.1.0 | Protocol Buffers wire primitives. |
| [`serde`](serde/) | 0.2.1 | Format-neutral serialization contracts. |
| [`toml`](toml/) | 0.2.0 | Source-backed TOML parsing. |
| [`xml`](xml/) | 0.1.0 | Streaming XML tokenization. |
| [`yaml`](yaml/) | 0.1.0 | Bounded YAML 1.2 block-style parsing. |

## Security, identity, and chain formats

| Package | Version | Purpose |
| --- | ---: | --- |
| [`base58`](base58/) | 0.1.0 | Bitcoin-alphabet Base58. |
| [`bech32`](bech32/) | 0.1.0 | Bech32 and Bech32m codecs. |
| [`crypto`](crypto/) | 0.4.0 | Hashing, MACs, KDFs, signatures, and secure utilities. |
| [`jwt`](jwt/) | 0.1.0 | JWT/JWS claims, JWKs, and verification helpers. |
| [`merkle`](merkle/) | 0.2.0 | Deterministic SHA-256 Merkle trees. |
| [`rlp`](rlp/) | 0.1.0 | Canonical Recursive Length Prefix encoding. |
| [`secp256k1`](secp256k1/) | 0.1.0 | Strict secp256k1 key/signature wire validation. |
| [`ssz`](ssz/) | 0.1.0 | SimpleSerialize primitives and tree hashing. |
| [`uuid`](uuid/) | 0.2.0 | UUID parsing, formatting, and v4/v7 generation. |

## Networking and application protocols

| Package | Version | Purpose |
| --- | ---: | --- |
| [`dns`](dns/) | 0.1.0 | Bounded DNS wire-format and resolution helpers. |
| [`graphql`](graphql/) | 0.1.0 | GraphQL document and JSON-envelope helpers. |
| [`http-router`](http-router/) | 0.2.0 | Allocation-conscious HTTP route matching. |
| [`http3`](http3/) | 0.1.0 | HTTP/3 frame and stream-order primitives. |
| [`multipart`](multipart/) | 0.1.0 | Streaming MIME multipart/form-data. |
| [`oauth2`](oauth2/) | 0.1.0 | OAuth 2.0 authorization-code and S256 PKCE helpers. |
| [`quic`](quic/) | 0.1.0 | Bounded QUIC wire primitives. |
| [`rpc`](rpc/) | 0.1.0 | Transport-neutral bounded RPC framing. |
| [`websocket`](websocket/) | 0.2.0 | RFC 6455 WebSocket protocol primitives. |

## Storage and systems

| Package | Version | Purpose |
| --- | ---: | --- |
| [`archive`](archive/) | 0.1.0 | Safe USTAR and stored-ZIP primitives. |
| [`compression`](compression/) | 0.1.0 | Stable compression package APIs. |
| [`mmap`](mmap/) | 0.1.0 | Owned anonymous virtual-memory mappings. |
| [`postgres`](postgres/) | 0.3.0 | PostgreSQL v3 wire-protocol client. |
| [`redis`](redis/) | 0.1.0 | Zero-copy RESP2/RESP3 protocol primitives. |
| [`sqlite`](sqlite/) | 0.3.0 | Raz wrapper over SQLite's stable C ABI. |
| [`uring`](uring/) | 0.1.0 | Allocation-free io_uring-style queue primitives. |
| [`zstd`](zstd/) | 0.1.0 | Bounded Zstandard frame support. |

## Runtime, observability, and developer utilities

| Package | Version | Purpose |
| --- | ---: | --- |
| [`bigint`](bigint/) | 0.1.0 | Caller-buffered arbitrary-precision unsigned integers. |
| [`datetime`](datetime/) | 0.2.0 | Civil time, timestamps, durations, offsets, and RFC 3339. |
| [`decimal`](decimal/) | 0.1.0 | Checked fixed-scale decimal arithmetic. |
| [`metrics`](metrics/) | 0.1.0 | Allocation-free concurrent metrics. |
| [`regex`](regex/) | 0.2.1 | Allocation-conscious regular expressions. |
| [`semver`](semver/) | 0.2.0 | Semantic-version parsing and requirement matching. |
| [`testing`](testing/) | 0.2.0 | Assertions, property testing, shrinking, fuzz mutation, and benchmark statistics. |
| [`tracing`](tracing/) | 0.1.0 | Allocation-free distributed tracing primitives. |
| [`wasm-component`](wasm-component/) | 0.1.0 | WebAssembly Component Model binary inspection. |
| [`wasm-runtime`](wasm-runtime/) | 0.1.0 | Bounded WebAssembly core execution primitives. |

For registry publication rules, see [`../CONTRIBUTING.md`](../CONTRIBUTING.md). For workspace commands, see [`README.md`](README.md).
