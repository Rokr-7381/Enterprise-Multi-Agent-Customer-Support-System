"""TLS compatibility with the TLS-interception proxy installed on this machine.

A security agent here re-signs every HTTPS certificate it sees. A request to
``*.amazon.com`` comes back with a leaf issued by
``CN=Mol20Information20Technology20ForwardTrustCA`` instead of Amazon's CA.
That creates two problems for Python:

1. **Trust.** The proxy's root CA is only installed into the *Windows*
   certificate store, which OpenSSL never reads. The same agent exports the
   roots into ``%USERPROFILE%\\.agy-ca-bundle.crt`` and points the machine-wide
   ``SSL_CERT_FILE`` variable at it. ``requests`` ignores ``SSL_CERT_FILE`` and
   falls back to certifi -- which cannot know a private CA -- so we re-export
   the bundle under ``REQUESTS_CA_BUNDLE`` as well.

2. **Strict RFC 5280 checks.** Python 3.13+ (``ssl.create_default_context``)
   and urllib3 2.x enable ``VERIFY_X509_STRICT``. The proxy's intermediate CA
   carries no Subject/Authority-Key-Identifier extensions, which strict
   verification rejects with ``Missing Authority Key Identifier``. We strip
   that single flag wherever it is written to ``ssl.SSLContext.verify_flags``;
   hostname, chain, expiry and signature checks all remain enabled.

Both workarounds are applied only when the proxy's CA bundle is present, so a
clean machine keeps stock behaviour. Import this module before creating any
HTTP client or SSL context (``app.config`` does it on import).
"""

from __future__ import annotations

import os
import ssl

# --- 1. trust bundle -------------------------------------------------------
_CA_BUNDLE = os.environ.get("SSL_CERT_FILE", "")

if _CA_BUNDLE and os.path.isfile(_CA_BUNDLE):
    os.environ.setdefault("REQUESTS_CA_BUNDLE", _CA_BUNDLE)

    # --- 2. drop VERIFY_X509_STRICT everywhere it is set --------------------
    _STRICT = getattr(ssl, "VERIFY_X509_STRICT", 0)

    if _STRICT and not getattr(ssl.SSLContext, "_interception_patched", False):
        _orig_get = ssl.SSLContext.verify_flags.fget
        _orig_set = ssl.SSLContext.verify_flags.fset

        def _get(self):
            return _orig_get(self) & ~_STRICT

        def _set(self, value):
            _orig_set(self, value & ~_STRICT)

        ssl.SSLContext.verify_flags = property(_get, _set)
        ssl.SSLContext._interception_patched = True
