# DropBeam Cloud: Complete Google AI Studio Build Prompt

## What this document is for

Use this to ask Google AI Studio to build a **new cloud edition of DropBeam**.
It preserves the file/text-sharing experience and adds sharing between devices
on unrelated Wi-Fi networks, mobile data, and different mobile hotspots.

The existing Python desktop application remains the separate, local-only edition.
This prompt does not require uploading its source code, existing uploads, or secrets.

### How to use it in the screen you shared

1. Open Google AI Studio and select **Build > New app**.
2. Select a web app, not an Android app.
3. Paste everything between **BEGIN BUILD PROMPT** and **END BUILD PROMPT**
   into the large "Describe an app" input. Alternatively, attach this Markdown
   document if the file picker supports it and ask Gemini to follow its build prompt.
4. Let Gemini implement the application, not just generate a design.
5. Complete any Google Cloud/Firebase setup it identifies. A preview is not proof
   that authentication, storage, scheduled cleanup, or cross-network sharing works.
6. Use the follow-up prompts after the main prompt to verify and finish the build.

### Important expectations

- Both devices will use a hosted HTTPS website. No VPN or installed phone app is needed.
- The PC stays behind its existing router/firewall; it does not accept inbound internet connections.
- This is **not local-only**: files and text pass through Google-hosted services.
- The site is internet-reachable; its data must be protected by sign-in and room authorization.
- Google AI Studio's documented full-stack backend is Node.js, so this is a
  TypeScript/Node implementation rather than an unchanged Flask deployment.
- Google Cloud storage, downloads, database operations, scheduled jobs, and hosting
  may require billing. Do not assume a free tier covers the complete application.
- File sharing needs no Gemini API or AI processing of uploaded content.

---

## BEGIN BUILD PROMPT

### 1. Your task and definition of success

Act as a senior full-stack engineer. Build a complete, working application named
**DropBeam Cloud**, not a mockup, static landing page, or simulated transfer demo.

It is a private browser-based file and text sharing tool for desktop and mobile.
Its primary requirement is that devices remain on their existing internet
connections while sharing through the same authenticated private room.

These scenarios must work:

1. A PC is connected to office Wi-Fi; a phone uses its own mobile data.
2. A PC uses one phone's hotspot; another phone uses its own mobile data.
3. A PC and phone use different Wi-Fi networks.
4. Both devices use the same Wi-Fi.
5. The same signed-in user opens the application on two devices.
6. Two different signed-in users share after the room owner explicitly approves access.

There must be no need to change Wi-Fi networks, install a phone app, configure a
VPN, forward router ports, or expose a desktop server.

Use ordinary HTTPS upload/download through private cloud storage, not a WebRTC
prototype that fails when a direct peer connection is blocked. Do not add a
second peer-to-peer transport unless requested later. Sharing still requires
internet access and can be blocked by an organization's network policies.

Implement the complete solution. If cloud provisioning, billing, permissions,
or credentials are unavailable, clearly identify the blocker and supply exact
setup steps. Never substitute fake uploads, hard-coded success responses,
insecure database rules, or public storage.

### 2. Scope and technology choices

Use:

- React and TypeScript for the responsive web frontend.
- Node.js and TypeScript with Express, or the equivalent supported AI Studio
  server integration, for the backend.
- Firebase Authentication with Google sign-in.
- Cloud Firestore for durable rooms, memberships, file metadata, settings,
  shared text, upload reservations, and distributed rate-limit counters.
- Firestore realtime listeners for authorized room updates. This intentionally
  replaces the local application's SSE implementation while preserving live updates.
- A private Google Cloud Storage bucket for file bytes.
- Direct-to-storage resumable uploads authorized by the backend.
- Short-lived signed download URLs issued only after backend authorization.
- Cloud Run for the web application and backend, preferably under one origin.
- Cloud Scheduler invoking an authenticated cleanup endpoint for expiry and reconciliation.
- npm packages for QR generation and client-side ZIP creation, bundled into the app.

Use a single Google Cloud/Firebase project where practical. Do not introduce
unnecessary services, paid third-party platforms, or Gemini API calls.

All authoritative state must survive process restarts and work across multiple
Node processes and Cloud Run instances. Do not use global arrays, in-memory
maps, local JSON files, or a container's filesystem as shared persistent storage.

Keep the existing local desktop edition concept separate. Do not claim that a
hosted browser app can create a Wi-Fi hotspot, configure the user's firewall,
detect all local adapters, access arbitrary PC folders, or work offline across networks.

### 3. User experience and visual design

Build a polished, compact utility rather than a marketing site.

- Dark background, dark navy cards, teal/green accents, subtle borders,
  rounded corners, and clear readable typography.
- Header: DropBeam Cloud logo, room name, cloud-mode badge, connection status,
  and account menu.
- Desktop layout: upload/file list and text sharing on the left; QR/invites,
  room details, usage statistics, and members on the right.
- Mobile layout: a single usable column without horizontal overflow.
- Support desktop Chrome/Edge, Android Chrome, and iOS Safari.
- Use accessible labels, keyboard navigation, visible focus, sufficient contrast,
  and live announcements for important status changes.
- Keep actions usable on narrow screens and touch devices.
- Do not load scripts, fonts, or application dependencies from unrelated CDNs at runtime.
- Show actionable errors for blocked sign-in popups, denied access, offline state,
  quota failures, expired rooms, failed uploads, and unsupported browser features.

The signed-out screen offers Google sign-in and a short explanation of private
sharing. After sign-in, offer "Create room", "My rooms", and "Join with invite".

Display this privacy explanation before the first transfer:

> Cloud mode sends files and text through Google-hosted infrastructure.
> Transfers use HTTPS, but this application does not implement end-to-end
> encryption. Do not upload workplace or sensitive data without permission.

Do not advertise "100% local", "zero cloud", "end-to-end encrypted", "virus
scanned", "completely free", or "guaranteed on every office network".

### 4. Private rooms, sign-in, and device pairing

Every room has an owner, a random unguessable ID, an expiration time, and an
explicit list of authorized account UIDs. It is not a public directory.

Implement:

1. The owner creates a room and receives access.
2. A second device using the same Google account can open that room.
3. The owner can create a one-use invite, valid for 10 minutes by default.
4. Show a QR code, copyable invite link, expiry countdown, and revoke/regenerate action.
5. A different signed-in account using a valid invite submits an access request.
6. The owner sees the requesting account and approves or rejects it.
7. Only approval creates membership and consumes the invite atomically.
8. Pending, rejected, expired, or unauthenticated visitors cannot read room content.

Use a cryptographically random invite token of at least 128 bits. The room ID
alone never grants access. Store only an invite-token hash in a server-only
collection. Approval must recheck token validity, room state, and membership
limits transactionally; never accept an expired pending request.

Put the invite secret in the URL fragment rather than the query string when
possible, capture it in memory, and remove it from the visible address after
processing. Never include it in analytics, logs, or referrer traffic.
Use a restrictive Referrer-Policy.

The owner can revoke invites, remove other members, and end a room. Membership
is account-based: explain that removing a user removes that account's access,
not just one browser tab. Do not pretend to implement per-device revocation.

All current members can upload, download, share/clear text, and delete room files.
Only the owner can approve access, manage members, change room settings, or end
the room. Communicate these permissions clearly.

### 5. File upload, download, and deletion

Preserve these behaviors:

- Drag and drop files on desktop.
- A native file input with an accessible Browse Files label/button that works
  on mobile without relying only on programmatic input clicks.
- Multiple-file selection and a visible per-file queue.
- Real byte-based upload progress, bytes transferred, and clear completion/failure state.
- File names, file-type icons, sizes, uploader, upload time, and expiry countdown.
- Download and delete actions on every ready file.
- Immediate updates on other authorized devices without manual refresh.
- Duplicate original file names must not overwrite one another.

Support individual files up to **2 GiB (2,147,483,648 bytes)** in production.
Label the units consistently. Enforce the limit in both admission logic and
verification of the actual completed object; client-side checks are insufficient.

Do not send large file bodies through Express/Cloud Run. An HTTP/1 Cloud Run
request is limited to 32 MiB, regardless of the frontend's configured maximum.

Use this flow:

1. The signed-in browser requests an upload reservation with name, size,
   content type, and an idempotency key.
2. The backend verifies the ID token, active membership, room lifetime, expiry
   policy, size, remaining room quota, and upload limits.
3. Reserve quota transactionally and allocate a random file ID and object path.
4. The backend initiates a Google Cloud Storage resumable upload for that exact
   object, using documented content-length constraints where supported.
5. Return the resumable session URI only to the requesting authorized browser.
6. Upload slices of the File/Blob directly to storage. Use a valid chunk size
   such as 8 MiB, respecting the provider's 256 KiB alignment requirement except
   for the final chunk. Avoid loading the entire file into JavaScript memory.
7. Handle retries, byte-offset status checks, and provider-specific status
   responses correctly. Resume after transient network failures while the page
   and file handle remain available; never invent successful offsets.
8. After completion, the browser requests finalization.
9. The backend independently reads object metadata, checks generation, object
   path, actual size, reservation, current membership, and room state.
10. Only a verified object becomes a ready, downloadable room file.

Provide pause/resume and cancel where the storage protocol supports them.
Page reload/background suspension may lose the browser's File handle; explain
when the user must select the same file again. Do not promise uninterrupted
transfers while a mobile browser is suspended.

Treat resumable session URIs as bearer secrets. Do not log them, expose them
through room metadata, or put them in browser persistent storage. Google
resumable sessions can outlive an app's nominal upload timeout, so implement
actual session cancellation on cancel, removal of membership, and room closure
where supported. Reconcile and delete late or orphaned completed objects.

For downloads:

- Recheck authentication, membership, room expiry, file state, and file expiry
  on every URL request.
- Issue an HTTPS signed GET URL with a short validity, at most 60 seconds and
  never beyond the file/room expiration time.
- Use safe attachment Content-Disposition for the original display name.
- Store and address the verified object generation to prevent replacement races.
- Do not generate permanent Firebase download-token URLs or make objects public.
- Explain that already issued URLs can remain usable until their short expiry,
  in-flight downloads can finish, and previously downloaded bytes cannot be revoked.

For deletion, first deny new access by moving the file to a deleting state, then
delete the object with generation preconditions, and finish metadata/quota cleanup.
Make retries idempotent and recoverable rather than leaving silent inconsistencies.
Never trust a client-supplied bucket name or object path.

### 6. Folder sharing

Support folder drag-and-drop and a folder picker where the browser supports it.

- Recursively collect every directory batch, not just the first batch returned
  by a directory-reader API.
- Preserve relative paths inside a ZIP file.
- Show reading/compression progress and allow cancellation before upload.
- Bundle a maintained ZIP library such as JSZip instead of relying on a CDN.
- ZIP on the client and upload the ZIP using the same resumable upload flow.
- Do not unzip or execute uploaded archives on the server.
- Normalize relative archive paths; reject absolute paths and traversal segments.

ZIP creation can consume substantial browser memory. For the first version,
limit folder compression to **200 MiB of source files and 2,000 entries**.
Enforce these limits while traversing before compression; stop with a clear
message and suggest creating a ZIP locally for larger folders.
Do not imply that individual 2 GiB file support means in-browser 2 GiB folder
compression is safe. Unsupported mobile browsers should offer normal file upload.

### 7. Text sharing

Provide:

- An editable "Paste or type text" area.
- A "Send text" button.
- An auto-share pasted text checkbox, enabled by default.
- A visible five-second countdown after a paste, with a Cancel action.
- Sending immediately cancels the countdown.
- Editing, clearing, disabling auto-share, changing rooms, signing out, or
  losing authorized room access cancels the countdown.
- Do not start a new automatic send merely because text was typed.
- A separate read-only "Shared text" area with Copy and Clear on all devices.
- A maximum of 100,000 UTF-16 code units, enforced consistently by the
  TypeScript frontend and backend.

Store only the current shared text, revision, sender UID, and server timestamp,
not a chat history. Increment the revision transactionally so clients do not
apply older updates over newer ones. Clear only the draft that was actually
sent, not newer edits made while a send request was pending.

Render all shared text as plain text, never HTML. Copy via the Clipboard API
on a user gesture and provide a selection/manual-copy fallback on failure.
Do not read the user's clipboard automatically.

File-expiry settings do not automatically expire text. Text remains until
replaced, cleared, or the room expires/ends. State this clearly.

### 8. Expiry, retention, limits, and cost control

Use these initial application policies, validated and returned by the backend:

- Room lifetime: 24 hours by default; owner may choose 1, 6, or 24 hours.
- Maximum room lifetime for the first version: 24 hours.
- File expiry for new uploads: disabled or 1-120 minutes, with quick choices
  such as 15, 30, 60, and 120 minutes.
- Disabled file expiry means "Until this room ends", not permanent retention.
- Capture the expiry setting when reserving an upload; start its file-expiry
  clock when finalization succeeds. Clamp it to the room's expiration.
- Changing room settings affects future upload reservations, not existing files.
- Maximum 5 member accounts per room and 3 active rooms owned per account.
- Maximum 5 GiB combined ready-file bytes and upload reservations per room.
- Maximum 100 ready or pending files per room.
- Maximum 2 active uploads per account per room.
- Stale unfinished uploads expire after 60 minutes and release reservations.

These are application limits, not claims about the cloud provider's free tier.
Enforce counters and reservations transactionally, including concurrent requests.

Expiry access denial must happen on the server at the cutoff even if physical
deletion is delayed. UI countdowns are informational, not the enforcement layer.

Run an authenticated scheduled cleanup job approximately every five minutes.
It must:

- Close expired rooms and deny new access.
- Clear their shared text and delete their storage objects.
- Delete expired files and reconcile deleting/failed/pending states.
- Cancel stale upload sessions and clean up late/orphaned objects.
- Release quota exactly once and keep counters consistent.
- Retry transient failures with bounded work, pagination, and observable logs.
- Tolerate duplicate invocations and partially completed previous runs.

Do not implement expiry with a Node setInterval, browser timer, or Firestore TTL
alone. Container CPU may be suspended and TTL deletion is not an exact scheduler.
Any bucket lifecycle rule is only a documented safety net, not the primary
per-file expiry mechanism. Review soft-delete/versioning retention and costs;
do not promise that deleting a live object instantly erases all provider-retained copies.

### 9. Persistence, authorization, and API boundaries

Use an explicit schema along these lines; adjust only where necessary:

- `rooms/{roomId}`: owner UID, title, created/expiration timestamps, state,
  settings, and transactionally maintained quotas/counters.
- `rooms/{roomId}/members/{uid}`: account role and joined timestamp.
- `rooms/{roomId}/files/{fileId}`: original display name, size, uploader,
  ready/deleting/etc. state, upload time, expiration, verified object generation.
- `rooms/{roomId}/text/current`: current text, revision, sender, updated timestamp.
- Server-only collections for invite hashes, pending requests, upload session
  URIs, upload reservations, rate limits, and internal object bookkeeping.

Do not put bearer tokens or server-only secrets in documents members can read:
Firestore rules protect whole documents, not selected fields.

Provide authenticated API operations for:

- Creating/listing/ending owned or joined rooms.
- Creating/revoking invites and requesting/approving/rejecting membership.
- Listing/removing members and changing owner-controlled settings.
- Reserving/finalizing/cancelling uploads.
- Issuing download URLs and deleting files.
- Sending/clearing text.
- Invoking scheduled cleanup using service-to-service authentication.

Use Firebase ID tokens in Authorization headers for normal API requests.
Verify them with the Firebase Admin SDK; derive identity from the verified UID,
not a body field, email string, room ID, or frontend flag.

Browser Firestore access is read-only and restricted to active members of known,
active rooms. Deny direct client writes and room enumeration. All writes go
through validated backend operations. Supply actual Firestore rules and required
indexes, not "test mode" access. Ensure member reads permit necessary membership
checks but do not expose pending outsiders' details to ordinary members.

Remember that Admin SDK operations bypass Firestore rules: the backend must
independently authorize every operation, not rely on the client rules.

On sign-out or access loss, unsubscribe listeners, cancel queued text sends,
clear room/file/text state, and stop active operations. Do not enable persistent
offline caching of sensitive room data by default. Offline UI must not imply
that a remote upload or mutation succeeded.

### 10. Security requirements

- Enable public access prevention and uniform bucket-level access.
- Grant only the deployment/runtime/service roles actually needed.
- Use runtime service identity and Application Default Credentials in production.
- Do not embed service-account keys, credentials, or signed URLs in frontend builds.
- Do not request private credentials in the chat. Use the platform's secure
  configuration flow; explain which Firebase client configuration values are public.
- Use approved exact frontend origins for storage CORS, including explicit
  development/preview origins when needed. Do not use wildcard origins.
- Include all required upload methods, request headers, and exposed response
  headers for resumable session initiation/status/progress. Test real preflights.
- CORS is not authorization. Bucket privacy and backend membership checks remain required.
- Set safe security headers and a CSP compatible with the selected Firebase
  auth flow, realtime connections, and storage operations.
- Rate-limit room creation, invite requests, upload reservation, download-URL
  issuance, and text mutations using shared state, not per-instance memory.
- Limit request-body sizes and validate all API inputs using schemas.
- Sanitize display/download filenames; use random storage object names.
- Never render uploaded HTML/SVG inline or automatically execute/open files.
- Tell users uploaded files are untrusted; do not claim malware scanning exists.
- Protect cleanup with verified Cloud Scheduler OIDC identity/audience or a
  separately authenticated job service; never a public unauthenticated cron URL.
- Exclude tokens, session URIs, signed URLs, invite secrets, and shared text
  contents from application logs and error telemetry.
- Do not trust arbitrary forwarded host headers when constructing invites.
  Use the configured canonical public application URL.

This version uses TLS and provider-managed storage encryption, not client-side
end-to-end encryption. Do not misrepresent that distinction.

### 11. Production configuration and deployment

Generate a deployable full-stack application and include:

- Dependency manifests, lockfile, build/start/type-check/test scripts.
- A production server bound to `0.0.0.0` and the platform's `PORT` environment variable.
- Environment-variable documentation and an example file with placeholders only.
- Canonical app URL, Firebase project/client config, private bucket name,
  scheduler audience/identity, and server policy configuration as appropriate.
- Actual Firestore rules and index definitions.
- Storage CORS configuration and bucket privacy/retention instructions.
- An authenticated, idempotent cleanup implementation and scheduler setup.
- A health endpoint that does not reveal sensitive information.
- A README covering development, production deployment, billing, troubleshooting,
  privacy, retention, and teardown of chargeable resources.

Use AI Studio's Firebase integration for supported authentication/database setup.
Do not assume it also provisions the storage bucket, IAM permissions, CORS,
scheduler, or all required billing automatically. Verify each prerequisite.

If AI Studio's publish workflow cannot configure a required resource, supply
the exact Google Cloud console steps or CLI commands with clear placeholders.
List any billing/permission limitations before claiming deployment is complete.
Do not weaken security to make a preview appear to work.

Explain:

- How to enable Google sign-in and register development, preview, and production
  authorized domains.
- How runtime identity accesses Firestore and storage without a downloaded key.
- What additional narrowly scoped IAM permission/service setup is needed to
  sign download URLs, and how to verify signing actually works.
- How the scheduler authenticates without interfering with browser sign-in.
- How to configure allowed browser origins for real direct storage uploads.
- How to publish, find the live URL, and set it as the canonical public URL.
- How to set budgets/alerts and application quotas. Budget alerts alone are
  not a hard spending cap.
- How to remove the deployment, jobs, objects/buckets, and unused resources.

Do not auto-create paid resources or change an existing project's IAM/billing
without presenting the required approval in the appropriate platform flow.

### 12. Required tests and acceptance criteria

Add focused automated tests using the repository's chosen test framework,
Firebase emulators where appropriate, and Playwright for browser flows.
Mock provider interfaces for fast tests, but do not treat those mocks as proof
of real cloud integration or IAM/CORS configuration.

Security and authorization:

1. Signed-out requests cannot read or modify room content.
2. A non-member cannot read another room even when its ID/file ID is known.
3. Pending join requests grant no access; only owner approval does.
4. Expired/revoked/consumed invites and unauthorized approval attempts fail.
5. Membership revocation and ended/expired rooms deny new operations.
6. Direct Firestore writes and cross-room reads fail in rules tests.
7. Objects are not anonymously public and never expose permanent download tokens.

Files and consistency:

8. Two signed-in browser contexts share uploads/deletes live.
9. A file larger than 32 MiB transfers directly to storage, not through the app server.
10. Validate the exact 2 GiB limit and one byte over it without allocating those
    amounts in a unit test; separately document a real near-limit upload test.
11. Duplicate names remain separate; mismatched object sizes fail finalization.
12. Interrupted transfers resume with correct offsets, cancel works, and failed
    attempts never show as complete.
13. Concurrent reservations cannot bypass quotas; finalization/deletion retries
    cannot double-count or release quota twice.
14. Object finalization after cancellation/room expiry cannot publish a file.
15. Folder traversal reads all batches and rejects size/count/path violations.

Text and cleanup:

16. The five-second paste countdown sends once, with cancel/edit/sign-out/room
    change cases covered.
17. A slow send does not erase a newer draft; stale revisions are ignored.
18. Shared text renders as text, not executable markup.
19. Expired files deny newly requested downloads before the deletion worker runs.
20. Cleanup handles duplicate calls, partial failures, orphaned objects, and a
    restarted backend.

Deployment and manual verification:

21. Room data, files, text, and authorization survive application instance replacement.
22. Two application instances see consistent state.
23. A real direct upload/download succeeds with the deployed origins and service identity.
24. Google sign-in works on desktop and a mobile browser without popup-only assumptions.
25. The mobile UI works around 390 px wide without horizontal overflow.
26. With the PC on Wi-Fi and the phone on mobile data, join the same private
    room, upload in each direction, send/clear text, and confirm expiry.

Report the exact build/type-check/test commands and results. Distinguish:
implemented, automatically tested, verified against live cloud services,
manually verified on physical devices, and blocked/not tested.

Never claim that two tabs on the same laptop prove the cross-network scenario.
If you cannot access two physical networks, provide a precise user-run test checklist.

### 13. Implementation sequence and final handoff

Work in coherent, runnable stages, but continue until the requested implementation
is complete or genuinely blocked:

1. Scaffold the app and validated configuration; create the responsive shell.
2. Implement real sign-in, durable private rooms, membership, and invites.
3. Implement resumable storage uploads, verified finalization, downloads, and deletion.
4. Add realtime file/text updates, paste countdown, folders, and progress handling.
5. Add expiry, durable cleanup, quotas, authorization tests, and failure recovery.
6. Build/type-check/test; configure deployment prerequisites and verify integration.

If infrastructure is unavailable, show an explicit setup-required state rather
than a misleading operational demo. Do not drop core features silently or stop
after a visually convincing frontend.

In the final handoff, provide:

- What is implemented and any remaining blockers.
- The file structure and a concise architecture explanation.
- Required cloud resources, permissions, environment values, and billing implications.
- How to deploy and how to open/join the same room from PC and phone.
- Test results, real-device verification steps, and known browser/network limitations.
- How to end a room, revoke access, clean up retained data, and stop ongoing costs.

Start building now using these requirements. Do not merely summarize this prompt.

## END BUILD PROMPT

---

## Follow-up prompts to use after Gemini's first build

Use these one at a time when relevant. They do not replace the main requirements.

### A. If it only creates a nice-looking UI

> Continue the implementation rather than redesigning the UI. Connect real Firebase
> Authentication, Firestore, and a private Cloud Storage bucket. Implement private
> room authorization, direct resumable uploads, verified finalization, downloads,
> text sync, and scheduled cleanup. Remove mock success paths. If setup is blocked,
> list the exact missing resource/permission and show an explicit setup-required state.

### B. Before publishing

> Check the implementation against every numbered acceptance criterion in the
> DropBeam Cloud build prompt. Run build, type-check, tests, and Firestore rules
> tests. Verify direct-to-storage upload CORS, signed-URL IAM, bucket privacy,
> scheduler authentication, and canonical invite URLs against the actual deployment.
> Report passed, failed, and not tested separately. Do not treat mocks as live tests.

### C. If small files work but large files fail

> Trace the actual upload request path. File bytes must go from the browser directly
> to Cloud Storage using resumable chunks, not through the application server.
> Check session initiation, CORS preflights/exposed headers, byte ranges, offset
> queries, retries, actual-size verification, and quota reservations. Reproduce the
> failure and test a real file larger than 32 MiB after the fix. Do not increase
> Express body limits and claim that fixes Cloud Run's HTTP/1 request-size limit.

### D. To prepare the physical-device test

> Give me a step-by-step test using a PC on Wi-Fi and a phone on mobile data.
> Include creating a room, Google sign-in, scanning/opening the invite, owner
> approval for a different account, two-way file transfer, text sharing, expiry,
> and access revocation. Tell me what to check if sign-in, storage upload, or an
> office network blocks access. Do not ask me to disable a firewall or bypass policy.

### E. To review running costs

> List every resource this deployment creates and what can generate charges.
> Check application quotas, Cloud Run scaling, Firestore usage, storage/egress,
> scheduler, and retention/soft-delete costs. Give me budget-alert setup and exact
> teardown steps. Do not claim alerts or free-tier eligibility guarantee zero cost.

## Suggested first real-device trial

1. Use non-sensitive test files and your own test accounts.
2. Deploy and finish the real cloud setup; do not test only in AI Studio preview.
3. Open the hosted HTTPS URL on the PC while it stays on Wi-Fi.
4. Turn off Wi-Fi on the phone so it definitely uses mobile data.
5. Sign in, join the same room, and complete owner approval if using another account.
6. Upload a small file from PC, download it on phone, then reverse direction.
7. Repeat with a file larger than 32 MiB and observe actual progress.
8. Share text, cancel a paste countdown, clear text, and check both devices.
9. Select a one-minute file expiry and verify new download requests are denied
   after expiry, even before scheduled physical deletion.
10. End the room, verify new access fails, and check cleanup/quota behavior.
11. Only claim near-2-GiB file support after a separate real upload/download test
    using suitable devices and network conditions.

## Official documentation used to shape this prompt

- [AI Studio Build mode and supported runtime](https://aistudio.google.com/docs/aistudio-build-mode)
- [AI Studio full-stack development and Firebase integration](https://aistudio.google.com/docs/aistudio-fullstack)
- [Publishing AI Studio apps](https://aistudio.google.com/docs/aistudio-deploying)
- [Cloud Run container requirements and lifecycle](https://docs.cloud.google.com/run/docs/container-contract)
- [Cloud Run limits, including HTTP/1 request sizes](https://docs.cloud.google.com/run/quotas)
- [Cloud Storage resumable uploads and session behavior](https://docs.cloud.google.com/storage/docs/resumable-uploads)
- [Cloud Storage CORS configuration](https://docs.cloud.google.com/storage/docs/using-cors)
- [Firestore authorization rules and server SDK considerations](https://firebase.google.com/docs/firestore/security/rules-conditions)

Platform capabilities, quotas, pricing, and account eligibility can change.
Ask the builder to verify current official documentation during implementation.
