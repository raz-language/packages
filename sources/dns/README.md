# dns

Bounded DNS wire-format and resolution helpers for Raz.

Version 0.1.0 implements RFC 1035 headers, names, compression decoding, questions, resource-record views, standard queries, and EDNS(0) OPT records. Wire operations use caller-owned buffers, enforce protocol length limits, and remain separate from operating-system name resolution.
