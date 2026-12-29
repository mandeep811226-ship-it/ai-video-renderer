# MOTION Storage Gateway

Cloudflare Worker that issues short-lived Backblaze B2 S3-compatible upload URLs for authenticated MOTION users.

## Current scope

Implemented:
- `GET /health` public health check.
- `POST /v1/uploads/presign` requires a GitHub bearer token.
- GitHub token is checked against `GET /user`; the account must be `mandeep811226-ship-it`.
- The token must have repository write access to `mandeep811226-ship-it/ai-video-renderer`.
- Upload URLs expire after five minutes.
- Uploads are scoped to `projects/{project_id}/media/{media_id}.{ext}`.
- Only MP4, MOV, M4V, WebM and MKV content types are accepted.
- Declared upload size is limited to 250 MiB and signed into the PUT request.

Not yet implemented:
- Download URL issuance for GitHub Actions.
- Actual object HEAD/checksum verification after upload.
- Android integration and project identity/ownership model.
- Automated Worker deployment and end-to-end tests.

Do not treat this gateway as production-ready until those items are completed and tested.

## Cloudflare configuration

The Worker name and non-secret B2 settings are in `wrangler.jsonc`.

Set these as encrypted Worker secrets in Cloudflare:
- `B2_KEY_ID`
- `B2_APPLICATION_KEY`

Non-secret variables:
- `B2_BUCKET=motion-media-811226`
- `B2_ENDPOINT=https://s3.us-west-004.backblazeb2.com`
- `B2_REGION=us-west-004`

Never commit the B2 credentials or put them in the Android APK.

## API

### Health

`GET /health`

Returns a small JSON status response. This endpoint does not validate storage credentials.

### Request an upload URL

`POST /v1/uploads/presign`

Headers:

```http
Authorization: Bearer <GitHub personal access token>
Content-Type: application/json
```

Body:

```json
{
  "project_id": "project_123",
  "media_id": "media_456",
  "content_type": "video/mp4",
  "content_length": 12345678
}
```

The GitHub token is used only to verify the caller's GitHub identity and repository write access. It is not stored by the Worker. Do not log or persist the Authorization header.

Successful response contains:
- `object_key`
- `method` (PUT)
- `upload_url` (expires after five minutes)
- `required_headers`

The client must PUT the file to the returned URL using the exact content type and content length. The B2 bucket remains private.

## Deploy

From this directory, using Wrangler:

```bash
npx wrangler deploy
```

Before deploying, configure the two B2 secrets in the Worker environment. The current Cloudflare dashboard deployment can also be connected to this repository and configured to use `services/storage-gateway/wrangler.jsonc` and `services/storage-gateway/src/index.js`.

## Security and next steps

The current GitHub-account allowlist is an initial single-owner gate, not a complete multi-user MOTION authentication system. A production design must add explicit project ownership, request replay controls, upload completion verification and a separate short-lived download authorization flow for GitHub Actions. The app must never receive B2 credentials.
