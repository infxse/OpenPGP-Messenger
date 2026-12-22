# Entity Relationship Model

Two databases: PostgreSQL on the server (Django) and SQLite on each phone.
The server never sees plaintext or private keys.

## Server (PostgreSQL 18)

```mermaid
erDiagram
    USER ||--o{ PUBLIC_KEY : "owns (key rotation)"
    USER ||--o{ API_TOKEN : "has"
    USER ||--o{ MESSAGE : "receives"
    USER ||--o{ MESSAGE : "sends"
    USER ||--o{ PUSH_TOKEN : "later"
    PUBLIC_KEY ||--o{ USER_ID : "has"
    PUBLIC_KEY ||--o{ AUTH_CHALLENGE : "logs in with"
```

### USER
The account. No username or password: users log in by signing a challenge with their active key.

| Column | Type | Notes |
|---|---|---|
| id | BIGINT PK | auto-increment |
| created_at | TIMESTAMPTZ | |

### PUBLIC_KEY
A user can have several keys over time (rotation); only one is active.

| Column | Type | Notes |
|---|---|---|
| id | BIGINT PK | |
| user_id | FK → USER | ON DELETE CASCADE |
| fingerprint | VARCHAR(64) | UNIQUE, uppercase hex |
| armored | TEXT | public key only |
| algorithm | VARCHAR(32) | e.g. `ed25519` |
| key_created_at | TIMESTAMPTZ | from the key itself |
| expires_at | TIMESTAMPTZ NULL | |
| revoked | BOOLEAN | default false |
| is_active | BOOLEAN | |
| uploaded_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

- Partial UNIQUE `(user_id) WHERE is_active`: one active key per user.

### USER_ID
E-mail addresses on a key, for the public key directory.

| Column | Type | Notes |
|---|---|---|
| id | BIGINT PK | |
| public_key_id | FK → PUBLIC_KEY | ON DELETE CASCADE |
| name | VARCHAR(255) | |
| email | VARCHAR(254) | lowercased, indexed |
| status | VARCHAR(10) | CHECK `pending` / `verified` / `revoked` |
| verified_at | TIMESTAMPTZ NULL | |

- UNIQUE `(public_key_id, email)`
- Partial UNIQUE `(email) WHERE status = 'verified'`: one verified key per e-mail.
- Only verified addresses are searchable.

### AUTH_CHALLENGE
Login step 1. Deleted once used.

| Column | Type | Notes |
|---|---|---|
| nonce | CHAR(64) PK | random |
| public_key_id | FK → PUBLIC_KEY | ON DELETE CASCADE |
| expires_at | TIMESTAMPTZ | about 2 minutes |

### API_TOKEN
Login step 2, issued after a valid signed challenge. Own table because DRF's tokens are tied to Django's `auth_user`.

| Column | Type | Notes |
|---|---|---|
| token_hash | CHAR(64) PK | only the hash is stored |
| user_id | FK → USER | ON DELETE CASCADE |
| created_at | TIMESTAMPTZ | |
| last_used_at | TIMESTAMPTZ | |
| expires_at | TIMESTAMPTZ | |

### MESSAGE
The mailbox. A row is deleted once the recipient confirms delivery.

| Column | Type | Notes |
|---|---|---|
| id | UUID PK | UUIDv7, created on the phone, so retries never duplicate |
| recipient_user_id | FK → USER | ON DELETE CASCADE |
| sender_user_id | FK → USER | ON DELETE CASCADE, taken from the API token, never from the request |
| armored | TEXT | encrypted only, size limit (e.g. 64 KB) |
| created_at | TIMESTAMPTZ | |
| expires_at | TIMESTAMPTZ | e.g. +30 days, then deleted by a scheduled command |

- INDEX `(recipient_user_id, created_at)`: the query behind every poll.

### PUSH_TOKEN (later)
`id`, `user_id` FK → USER, `expo_token` UNIQUE, `created_at`.

### Not stored in the database
- Rate limits: Django cache.
- E-mail verification links: signed, time-limited tokens (`TimestampSigner`).
- Admin users: Django's own `auth_user`.
- Contact lists: phones only (see below).

## Phone (SQLite)

```mermaid
erDiagram
    CONTACT ||--o{ MESSAGE : "has"
```

### CONTACT
Kept only on the phone: the server should not hold a map of who knows whom, and "verified" is a personal trust decision.

| Column | Type | Notes |
|---|---|---|
| id | INTEGER PK | |
| server_user_id | INTEGER NULL | the contact's USER.id on the server; detects key changes |
| name | TEXT | |
| fingerprint | TEXT | UNIQUE |
| public_key | TEXT | |
| verified | INTEGER | 0/1, fingerprint compared in person |
| source | TEXT | `manual` / `directory` |
| created_at | INTEGER | Unix ms |

### MESSAGE

| Column | Type | Notes |
|---|---|---|
| id | TEXT PK | same UUID as on the server |
| contact_id | FK → CONTACT | ON DELETE CASCADE |
| direction | TEXT | `in` / `out` |
| armored | TEXT | encrypted only, decrypted when shown |
| status | TEXT | `sending` / `sent` / `delivered` |
| created_at | INTEGER | Unix ms |

- INDEX `(contact_id, created_at)`

### Stored in SecureStore (Keychain/Keystore), not SQLite
Private key, own fingerprint, API token.

### SQLite notes
- No UUID, BOOLEAN or DATETIME types: use TEXT, 0/1 and Unix ms.
- Foreign keys are off by default: run `PRAGMA foreign_keys = ON;` on every connection.

## Open questions
- How a user adds a new key (probably: logged in with the current active key, new key signed by the old one).
- How the sender learns "delivered" after the server row is deleted (probably a small delivery receipt message).
