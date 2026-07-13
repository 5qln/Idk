# Multi-user gateway isolation for `/idk`

## Why this matters

Hermes DM pairing authorizes a messaging identity to enter an agent profile. It does **not** create a separate participant data plane. A paired WhatsApp, Telegram, or other gateway user may receive a separate conversation session while still sharing the profile's memory, skills, filesystem, tools, credentials, and `/idk` runtime state.

Treat pairing as an **onboarding/door-control mechanism**, never as participant isolation.

## Verified failure mode

When a second WhatsApp user was paired into an existing personal Hermes profile and requested a 5QLN session:

- Hermes created a separate WhatsApp transcript for that chat.
- The session loaded the same profile-level user memory and skills.
- The agent exposed profile context by introducing the profile owner's name into an unsupported image attribution.
- `xyzab_state.py reset` advanced the shared cycle counter and replaced the active gate state.
- `idk_state.py` used the same Void state.
- The default `~/.5qln/cycles.jsonl` archive remained common to both humans.

Therefore, transcript separation does not imply constitutional-trail separation.

## Required distinction

### Door control

Controls who can reach the agent:

- explicit allowlists;
- pairing approval and revocation;
- silent handling of unknown senders;
- dedicated participant-facing messaging number.

### Participant isolation

Controls what an admitted human can access or alter:

- separate persistent memory and user profile;
- separate gate and Void state;
- separate cycle archive and signature chain;
- separate files and attachments;
- restricted tools and credentials;
- participant-specific deletion and export lifecycle.

Both layers are required for pilots.

## Operational rule

Before starting `/idk` for a second human on a gateway, determine whether the environment is participant-isolated.

If it is not isolated:

1. Do not describe the session as private or participant-specific.
2. Do not run `xyzab_state.py reset`; it can overwrite another human's active cycle.
3. Explain that pairing grants access to the shared agent profile.
4. Use a dedicated isolated deployment for any real or psychologically intimate cycle.

## Plugin and server architecture consequence

Moving `/idk` into a Hermes plugin does not automatically make state multi-user safe. The plugin must either bind every mutable path, lock, archive, attachment, memory lookup, export, and deletion operation to a stable participant identity before mutation, or run each sensitive participant in an isolated data plane.

The server roles are distinct:

- **Telegram onboarding/entry server:** dedicated front-door bot, pairing/invitation, orientation, access lease, and provisioning/handoff metadata. It must not become the default intimate trail store.
- **Sellable customer VPS/data plane:** pinned Hermes runtime, enabled canonical `/idk` and domain plugins, dedicated state/data volume, credentials, gateway identity or routed endpoint, backup, export, and deletion lifecycle.

For early paid Investor agents, prefer onboarding-bot handoff to a dedicated customer bot/VPS. A one-public-bot/many-VPS router is custom infrastructure, not a property of profiles or plugin packaging. Concurrent Hermes profile gateways require unique bot tokens.

## Deployment preference

For early paid or sensitive pilots, prefer one managed VPS/container per participant. Separate Hermes profiles improve logical organization but are not by themselves a strong commercial isolation boundary. A shared-process design is acceptable only after every `/idk` storage path and memory/tool boundary is explicitly keyed by a stable participant identity and tested for cross-participant leakage.

A useful product framing is:

> Messaging pairing is the front door; participant-scoped deployment is the house behind it.
