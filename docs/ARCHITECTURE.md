# Architecture

## Overview

```
 Phone (Expo app)                    Server (Docker)                 Browser
 ┌──────────────────┐   HTTPS/JSON   ┌───────────────────┐           ┌─────────────┐
 │ encrypt/decrypt  │ ─────────────▶ │ Django + DRF      │ ◀──────── │ Astro + Vue │
 │ SQLite history   │                │ PostgreSQL 18     │           │ key search  │
 │ SecureStore keys │                │ (mailbox, keys)   │           └─────────────┘
 └──────────────────┘                └───────────────────┘
```

- All encryption happens on the device. The server only stores public keys and encrypted messages.
- Users swap public keys and compare fingerprints, like with GpgFrontend or Kleopatra.
- Messages are standard OpenPGP, so copy-paste through any other channel also works.

## Repository layout

```
apps/mobile/       Expo app (TypeScript, Expo Router)
apps/web/          Astro + Vue
packages/pgp/      shared OpenPGP code (app and website)
server/            Django + Django REST Framework
docs/              this documentation
docker-compose.yml PostgreSQL, Adminer, Django
justfile           local commands
```

## Stack

| Part | Technology |
|---|---|
| Mobile | Expo / React Native, TypeScript, Expo Router |
| Crypto | OpenPGP.js v6 + react-native-quick-crypto (native WebCrypto) |
| Phone storage | expo-sqlite (history, contacts), expo-secure-store (private key, token) |
| Server | Django, Django REST Framework |
| Database | PostgreSQL 18 (also in development) |
| Website | Astro (pages) with Vue islands (interactive parts) |
| Local services | Docker Compose |

## Local development

| Part | Runs in | Why |
|---|---|---|
| PostgreSQL | Docker (official image) | named volume keeps data across restarts |
| Adminer | Docker (official image) | database web UI on http://localhost:8080 |
| Django | Docker (own Dockerfile) | same setup on every machine |
| Astro | host, `npm run dev` | file watching through Docker is slow on Windows |
| Expo | host, `npx expo start` | needs a direct connection to the phone |

## Messaging

- **Mailbox model:** the sender uploads the encrypted message; it waits in PostgreSQL until the recipient fetches and confirms it, then it is deleted. History lives on the phones.
- **Delivery:** polling while the app is open first; push notifications (content-free) later.
- **No lost messages without a message broker:** the phone keeps unsent messages as `sending` and retries (the UUID prevents duplicates); PostgreSQL holds undelivered messages durably.
- **Login:** the server sends a random challenge, the phone signs it with the private key, the server returns an API token.
- **Metadata:** the server cannot read messages but sees who messages whom and when.

## Security rules

- Private keys and passphrases never leave the device.
- The server validates every uploaded key and message itself.
- E-mail addresses are searchable only after verification.
- A changed key of a contact triggers a warning to verify again.
