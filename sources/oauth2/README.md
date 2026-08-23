# oauth2

OAuth 2.0 authorization-code helpers with S256 Proof Key for Code Exchange (PKCE).

Version 0.1.0 validates and derives PKCE values, writes bounded authorization queries and token form bodies, and parses borrowed token endpoint JSON responses. It deliberately omits the implicit and resource-owner-password grants and never owns network transport or client secrets.
