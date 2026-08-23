# Package integration tests

`interoperability/` exercises the public APIs of the official binary and blockchain codec packages together as a normal external consumer. It is intentionally outside `sources/` so its path dependencies do not overlap the published package roots.

`observability-rpc/` exercises concurrent metric updates, trace propagation,
checksummed RPC framing, pending-request expiry, and retry policy as a linked
external consumer.

`oauth-graphql/` exercises S256 PKCE, OAuth authorization-code request/response
helpers, bounded GraphQL operation validation, JSON request generation, and
borrowed response envelopes as a linked external consumer.

`systems-io/` exercises DNS query/compression processing, anonymous virtual
memory, protection transitions, and caller-owned submission/completion queues.

`protocol-formats/` exercises QUIC variable integers, invariant packet headers,
transport parameters, secp256k1 wire validation, Zstandard raw/RLE frames, and
WebAssembly Component Model section/name parsing.

`application-protocols/` exercises HTTP/3 frames/settings/message order, nested
RESP3 maps and binary-safe Redis commands, plus extraction and execution of a
WebAssembly numeric function body.
