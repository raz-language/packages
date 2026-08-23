# graphql

Bounded GraphQL document and JSON-envelope helpers for Raz clients and gateways.

Version 0.1.0 performs lexical and delimiter validation with explicit depth and token limits, writes GraphQL-over-JSON request objects into caller-owned buffers, and parses borrowed response envelopes including typed `data`, `errors`, and `extensions` members. It is transport-neutral and is not a schema validator or execution engine.
