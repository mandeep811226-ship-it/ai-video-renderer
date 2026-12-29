const MAX_UPLOAD_BYTES = 250 * 1024 * 1024;
const URL_TTL_SECONDS = 300;
const ALLOWED_OWNER = "mandeep811226-ship-it";
const ALLOWED_REPO = "ai-video-renderer";
const ALLOWED_TYPES = new Map([
  ["video/mp4", "mp4"],
  ["video/quicktime", "mov"],
  ["video/x-m4v", "m4v"],
  ["video/webm", "webm"],
  ["video/x-matroska", "mkv"],
]);

function json(data, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "access-control-allow-origin": "*",
      "access-control-allow-methods": "GET, POST, OPTIONS",
      "access-control-allow-headers": "authorization, content-type",
      ...extraHeaders,
    },
  });
}

function fail(message, status = 400) {
  return json({ error: message }, status);
}

function isSafeId(value) {
  return typeof value === "string" &&
    value.length >= 1 &&
    value.length <= 80 &&
    /^[A-Za-z0-9_-]+$/.test(value);
}

function hex(bytes) {
  return [...new Uint8Array(bytes)]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function encodeRfc3986(value) {
  return encodeURIComponent(value).replace(/[!'()*]/g, (c) =>
    "%" + c.charCodeAt(0).toString(16).toUpperCase()
  );
}

async function sha256Hex(value) {
  return hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value)));
}

async function hmac(key, value) {
  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    key,
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  return new Uint8Array(await crypto.subtle.sign("HMAC", cryptoKey, new TextEncoder().encode(value)));
}

async function signingKey(secret, date, region) {
  const kDate = await hmac(new TextEncoder().encode("AWS4" + secret), date);
  const kRegion = await hmac(kDate, region);
  const kService = await hmac(kRegion, "s3");
  return hmac(kService, "aws4_request");
}

function amzDate(now = new Date()) {
  return now.toISOString().replace(/[:-]|\.\d{3}/g, "");
}

async function presignPut(env, objectKey, contentType, contentLength) {
  const endpoint = new URL(env.B2_ENDPOINT);
  if (endpoint.protocol !== "https:" || endpoint.pathname !== "/" || endpoint.search || endpoint.hash) {
    throw new Error("B2_ENDPOINT must be an HTTPS S3 endpoint without a path or query");
  }

  const now = new Date();
  const timestamp = amzDate(now);
  const date = timestamp.slice(0, 8);
  const scope = date + "/" + env.B2_REGION + "/s3/aws4_request";
  const credential = env.B2_KEY_ID + "/" + scope;
  const canonicalUri = "/" + encodeRfc3986(env.B2_BUCKET) + "/" +
    objectKey.split("/").map(encodeRfc3986).join("/");

  const query = [
    ["X-Amz-Algorithm", "AWS4-HMAC-SHA256"],
    ["X-Amz-Credential", credential],
    ["X-Amz-Date", timestamp],
    ["X-Amz-Expires", String(URL_TTL_SECONDS)],
    ["X-Amz-SignedHeaders", "content-length;content-type;host"],
  ].map(([k, v]) => [encodeRfc3986(k), encodeRfc3986(v)])
    .sort((a, b) => a[0].localeCompare(b[0]))
    .map(([k, v]) => k + "=" + v)
    .join("&");

  const canonicalHeaders =
    "content-length:" + contentLength + "\n" +
    "content-type:" + contentType + "\n" +
    "host:" + endpoint.host + "\n";
  const canonicalRequest = [
    "PUT",
    canonicalUri,
    query,
    canonicalHeaders,
    "content-length;content-type;host",
    "UNSIGNED-PAYLOAD",
  ].join("\n");

  const stringToSign = [
    "AWS4-HMAC-SHA256",
    timestamp,
    scope,
    await sha256Hex(canonicalRequest),
  ].join("\n");

  const key = await signingKey(env.B2_APPLICATION_KEY, date, env.B2_REGION);
  const signature = hex(await crypto.subtle.sign(
    "HMAC",
    await crypto.subtle.importKey("raw", key, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]),
    new TextEncoder().encode(stringToSign)
  ));

  const url = endpoint.origin + canonicalUri + "?" + query + "&X-Amz-Signature=" + signature;
  return {
    upload_url: url,
    expires_in: URL_TTL_SECONDS,
    required_headers: {
      "Content-Type": contentType,
      "Content-Length": String(contentLength),
    },
  };
}

async function authenticateGitHub(request) {
  const authorization = request.headers.get("authorization") || "";
  const match = authorization.match(/^Bearer\s+(.+)$/i);
  if (!match) return null;

  const headers = {
    authorization: "Bearer " + match[1],
    accept: "application/vnd.github+json",
    "x-github-api-version": "2022-11-28",
    "user-agent": "MOTION-storage-gateway",
  };

  const userResponse = await fetch("https://api.github.com/user", { headers });
  if (!userResponse.ok) return null;
  const user = await userResponse.json();
  if (user.login !== ALLOWED_OWNER) return null;

  const repoResponse = await fetch(
    "https://api.github.com/repos/" + ALLOWED_OWNER + "/" + ALLOWED_REPO,
    { headers }
  );
  if (!repoResponse.ok) return null;
  const repo = await repoResponse.json();
  if (!repo.permissions || repo.permissions.push !== true) return null;
  return user.login;
}

function validateEnv(env) {
  for (const name of ["B2_KEY_ID", "B2_APPLICATION_KEY", "B2_BUCKET", "B2_ENDPOINT", "B2_REGION"]) {
    if (!env[name]) throw new Error("Missing Worker configuration: " + name);
  }
}

async function handleUploadPresign(request, env) {
  let body;
  try {
    body = await request.json();
  } catch {
    return fail("Request body must be valid JSON.");
  }

  const { project_id, media_id, content_type, content_length } = body || {};
  if (!isSafeId(project_id) || !isSafeId(media_id)) {
    return fail("project_id and media_id must contain only letters, numbers, underscores or hyphens.");
  }
  if (!ALLOWED_TYPES.has(content_type)) {
    return fail("Unsupported video content_type.");
  }
  if (!Number.isSafeInteger(content_length) || content_length < 1 || content_length > MAX_UPLOAD_BYTES) {
    return fail("content_length must be between 1 byte and 250 MiB.", 413);
  }

  const extension = ALLOWED_TYPES.get(content_type);
  const objectKey = "projects/" + project_id + "/media/" + media_id + "." + extension;
  const signed = await presignPut(env, objectKey, content_type, content_length);

  return json({
    object_key: objectKey,
    method: "PUT",
    ...signed,
    max_upload_bytes: MAX_UPLOAD_BYTES,
    note: "The upload URL is temporary. Keep the bucket private.",
  });
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: {
          "access-control-allow-origin": "*",
          "access-control-allow-methods": "GET, POST, OPTIONS",
          "access-control-allow-headers": "authorization, content-type",
          "access-control-max-age": "600",
        },
      });
    }

    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return json({ service: "motion-storage-gateway", status: "ok" });
    }

    if (request.method !== "POST" || url.pathname !== "/v1/uploads/presign") {
      return fail("Not found.", 404);
    }

    try {
      validateEnv(env);
      const login = await authenticateGitHub(request);
      if (!login) return fail("GitHub authentication failed or repository write access is missing.", 401);
      return await handleUploadPresign(request, env);
    } catch (error) {
      return fail("Storage gateway could not create an upload URL: " + String(error?.message || error), 500);
    }
  },
};
