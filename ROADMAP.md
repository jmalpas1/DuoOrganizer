# DuoOrganizer roadmap

## v0.3 — Windows GUI
- Use the existing read-only planner and IconShuffle USB backend.
- Device scan, searchable app inventory, category editor with drag and drop and bundle-ID overrides.
- User-defined folder count and presets, standalone app choices, folder ordering and an explicit unclassified queue.
- Preview changes before write; preserve the pull reference and check visible-item conservation.
- Fresh upstream validation and explicit confirmation before applying. Show verification results and offer backup selection/restore.
- Package a portable Windows x64 executable with a bundled Python runtime, subject to dependency/license review. Apple device drivers still required.
- Pin and verify the backend revision before distributing binaries. Test on a clean Windows machine and additional iPhones.

## v0.4 — Optional AI categorization
- Offline categorization remains default. AI is explicitly opt-in.
- Send only the minimum app names and generic bundle identifiers needed, stripping account-specific signing prefixes, device identifiers, folder history, and pairing data.
- Support local/manual edits, caching, and reusable user presets.
- Constrain model output to a structured mapping of known app IDs to valid folder labels; reject missing/duplicate/unknown IDs and malformed responses.
- Keep API keys in a trusted server or user-controlled desktop environment, never embed them in a distributed app. API usage is billed separately from a ChatGPT subscription.
- AI proposes only; the local validator and user decide what gets applied.

## Native iOS feasibility track
- SwiftUI client with an adaptive folded/unfolded interface.
- First prototype a read-only inventory and layout capability check, without a firmware update or jailbreak requirement. Ordinary sideloading does not itself grant SpringBoard access.
- Investigate user-authorized same-device developer-service connectivity (see SideStore and LocalDevVPN); availability of the Home Screen service via this path is unverified.
- Do not claim native write support until a real device test verifies read, backup, a small reversible change, and restoration.
- If direct native access is unavailable, support a companion desktop bridge with user-authorized local pairing; the bridge owns device writes.
- Never send pairing credentials to an AI service or remote server.

## Release safeguards
- No automatic destructive changes, silent writes, or force/removal options.
- Do not publish real device inventories, pairing records, or screenshots with personal details.
- Add synthetic regression tests and device compatibility notes before each release.
