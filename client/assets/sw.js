// Versioned Service Worker cache strictly scoped to immutable Pyodide & Three.js runtime assets.
const CACHE_PREFIX = "pyfront-runtime-";
const RUNTIME_CACHE_NAME = "pyfront-runtime-pyodide-314.0.8-three-0.187.0-v1";
const ALLOWED_RUNTIME_PREFIXES = [
  "/_pyfront/pyodide/314.0.8/",
  "/_pyfront/three/0.187.0/",
];
const inFlightFetches = new Map();

function getCanonicalCacheKey(request) {
  const url = new URL(request.url, self.location.origin);
  return url.search ? url.href : `${url.origin}${url.pathname}`;
}

function isCacheableRuntimeRequest(request) {
  if (!request || request.method !== "GET") return false;
  let url;
  try {
    url = new URL(request.url, self.location.origin);
  } catch {
    return false;
  }
  if (url.origin !== self.location.origin) return false;
  return ALLOWED_RUNTIME_PREFIXES.some((prefix) => url.pathname.startsWith(prefix));
}

function expectedMimeMatches(pathname, contentType) {
  const lower = String(pathname || "").toLowerCase();
  const ct = String(contentType || "").toLowerCase();
  if (lower.endsWith(".wasm")) return ct.includes("application/wasm");
  if (lower.endsWith(".mjs") || lower.endsWith(".js")) return ct.includes("javascript");
  if (lower.endsWith(".json")) return ct.includes("application/json");
  if (lower.endsWith(".zip")) return ct.includes("application/zip") || ct.includes("octet-stream");
  return ct.length > 0;
}

function isValidRuntimeResponse(pathname, response, { requireByteHeader = false } = {}) {
  if (!response || !response.ok || response.status !== 200) return false;
  if (response.type && response.type === "opaque") return false;
  const ct = response.headers.get("content-type") || "";
  if (!expectedMimeMatches(pathname, ct)) return false;
  if (requireByteHeader) {
    const rawLen = response.headers.get("x-pyfront-cached-bytes");
    if (rawLen !== null) {
      const parsed = Number(rawLen);
      if (!Number.isFinite(parsed) || parsed <= 0) return false;
    }
  }
  return true;
}

async function openRuntimeCache() {
  if (typeof caches === "undefined") return null;
  try {
    return await caches.open(RUNTIME_CACHE_NAME);
  } catch {
    return null;
  }
}

async function putValidatedRuntimeEntry(cache, cacheKey, respClone, pathname) {
  if (!isValidRuntimeResponse(pathname, respClone)) return null;
  try {
    const buf = await respClone.arrayBuffer();
    if (!buf || buf.byteLength <= 0) return null;
    const headers = new Headers(respClone.headers);
    headers.set("X-PyFront-Runtime-Cache", "HIT");
    headers.set("X-PyFront-Cached-Bytes", String(buf.byteLength));
    if (cache) {
      try {
        await cache.put(
          cacheKey,
          new Response(buf.slice(0), {
            status: respClone.status,
            statusText: respClone.statusText,
            headers,
          })
        );
      } catch {
        // Handle QuotaExceededError or restricted storage silently; live response still succeeds.
      }
    }
    return {
      status: respClone.status,
      statusText: respClone.statusText,
      headers,
      buf,
    };
  } catch {
    return null;
  }
}

async function handleRuntimeFetch(request, event) {
  const cacheKey = getCanonicalCacheKey(request);
  const pathname = new URL(request.url, self.location.origin).pathname;
  const cache = await openRuntimeCache();

  if (cache) {
    try {
      const cached = await cache.match(cacheKey);
      if (cached) {
        if (isValidRuntimeResponse(pathname, cached, { requireByteHeader: true })) {
          const checkBuf = await cached.arrayBuffer();
          if (checkBuf && checkBuf.byteLength > 0) {
            return new Response(checkBuf, {
              status: cached.status,
              statusText: cached.statusText,
              headers: cached.headers,
            });
          }
        }
        // Corrupted or incomplete cached entry: evict and refetch from network.
        await cache.delete(cacheKey).catch(() => {});
      }
    } catch {
      // Cache read failure or eviction: fall through cleanly to network.
    }
  }

  if (inFlightFetches.has(cacheKey)) {
    const pending = await inFlightFetches.get(cacheKey);
    if (pending && pending.buf && pending.buf.byteLength > 0) {
      return new Response(pending.buf.slice(0), {
        status: pending.status,
        statusText: pending.statusText,
        headers: pending.headers,
      });
    }
  }

  let resolveInFlight;
  const inFlightPromise = new Promise((resolve) => {
    resolveInFlight = resolve;
  });
  inFlightFetches.set(cacheKey, inFlightPromise);

  let networkResp;
  try {
    networkResp = await fetch(request);
  } catch (err) {
    inFlightFetches.delete(cacheKey);
    resolveInFlight(null);
    throw err;
  }

  if (isValidRuntimeResponse(pathname, networkResp)) {
    const cachePromise = putValidatedRuntimeEntry(cache, cacheKey, networkResp.clone(), pathname)
      .then((entry) => {
        resolveInFlight(entry);
        return entry;
      })
      .catch(() => {
        resolveInFlight(null);
        return null;
      })
      .finally(() => {
        inFlightFetches.delete(cacheKey);
      });
    if (event && typeof event.waitUntil === "function") {
      event.waitUntil(cachePromise);
    } else {
      await cachePromise;
    }
  } else {
    inFlightFetches.delete(cacheKey);
    resolveInFlight(null);
  }
  return networkResp;
}

self.addEventListener("install", (event) => {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    (async () => {
      if (typeof caches !== "undefined") {
        try {
          const keys = await caches.keys();
          await Promise.all(
            keys
              .filter((k) => k.startsWith(CACHE_PREFIX) && k !== RUNTIME_CACHE_NAME)
              .map((k) => caches.delete(k))
          );
        } catch {
          // Ignore storage cleanup errors when Cache Storage is unavailable.
        }
      }
      if (self.clients && typeof self.clients.claim === "function") {
        await self.clients.claim();
      }
    })()
  );
});

self.addEventListener("fetch", (event) => {
  if (!isCacheableRuntimeRequest(event.request)) return;
  event.respondWith(handleRuntimeFetch(event.request, event));
});
