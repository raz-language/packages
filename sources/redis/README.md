# redis

Zero-copy RESP2/RESP3 protocol primitives for Raz.

Version 0.1.0 parses all fixed-length RESP3 scalar and aggregate types with bounded nesting, borrowed payload views, strict CRLF/number validation, and aggregate iteration. It also writes binary-safe Redis commands into caller-owned buffers. TCP connection management, authentication policy, pipelining correlation, cluster redirection, and subscriptions remain client-adapter concerns.
