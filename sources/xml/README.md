# xml

Streaming zero-copy XML tokenization for Raz.

Version 0.1.0 provides a pull reader for text, start/end/empty elements, comments, and processing declarations plus a zero-copy attribute iterator supporting both quote styles. Tokens borrow the original input and no DOM or hidden allocation is created.

The parser is intentionally a secure structural layer: malformed/truncated input fails explicitly, while entity expansion, DTD processing, namespaces, and schema validation are left to policy layers rather than being performed implicitly.
