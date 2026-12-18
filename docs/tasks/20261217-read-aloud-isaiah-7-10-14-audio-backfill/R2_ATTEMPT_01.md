# R2_ATTEMPT_01 — 2026-12-17

Status：OBJECT_CREATED / ORIGIN_READBACK_PASS / PUBLIC_CANONICAL_URL_NEGATIVE_CACHE_PENDING

## Upload and failure chronology

1. Before upload, the exact public object URL returned HTTP 404.
2. Existing Website media-delivery primitive `upload_r2()` performed its existence check, then Wrangler upload completed without command error.
3. Its post-upload public verification raised `R2_UPLOADED_NOT_VERIFIED`. No retry or second upload was performed.
4. Immediate diagnostics established that the R2 object was created:
   - Public HEAD: HTTP 200, audio/mpeg, Content-Length 9,218,304, ETag `3e9176e31da9840378a3a5bdca218bac`, Accept-Ranges: bytes.
   - Authenticated direct R2 GET via Wrangler: 9,218,304 bytes; SHA-256 `df20d4b80b7ffdb61ef62dba882e5aca1adeced17e0b9a9ec509b6cdd1f678d2`.
   - Cache-busted public GET: HTTP 200; 9,218,304 bytes; same SHA-256.
   - Cache-busted public Range GET: HTTP 206; 1,024 bytes.
5. The canonical URL without query continued returning an older cached 404 HTML response: `CF-Cache-Status: HIT`, `Age: 102`, `Cache-Control: max-age=14400`. A cache-busting query changed the cache key and returned the correct MP3.
6. `Cache-Control: no-cache` and `Pragma: no-cache` request headers did not bypass the cached 404.
7. Current Wrangler OAuth scope has zone read but no Cache Purge permission. No cache purge or other Cloudflare configuration mutation was attempted.

## Disposition

- R2 object creation: PASS.
- Direct R2 full readback SHA/bytes: PASS.
- Cache-busted public GET and Range 206: PASS.
- Canonical public URL GET: BLOCKED by stale negative cache until max-age expiry.
- Do not re-upload, overwrite, change audioUrl, or add a query parameter without Owner approval.
- Keep the exact contracted audioUrl. Recheck the canonical URL after the negative cache TTL expires (approximately 2026-12-17 21:19 JST, based on the first observed cached response); only proceed with Website audioUrl binding after canonical GET/Range return the exact object.
- No Website article mutation, build, Git stage/commit/push, deployment or email occurred in this attempt.
