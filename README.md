# OpenPGP Messenger

A mobile OpenPGP messenger for Android and iOS, in the spirit of GpgFrontend and Kleopatra.
You and your chat partner swap public keys and compare fingerprints. Every message is
encrypted and signed on the phone; the server only relays encrypted text it cannot read.

## How it works

1. **Your key**: create a key pair (Curve25519, passphrase-protected) or import one from
   GpgFrontend/Kleopatra.
2. **Contacts**: add your partner's public key and compare the fingerprint with them in person
   or by phone. This protects you from a man-in-the-middle.
3. **Chat**: messages are encrypted to your partner and to yourself, uploaded to the server's
   mailbox and deleted there once delivered. Your history stays on your phone, stored encrypted.

Messages are standard OpenPGP, so keys and messages work with GnuPG, GpgFrontend, Kleopatra
and OpenKeychain, and you can still copy-paste them through any other channel.

## Project

| Part | Technology |
|---|---|
| Mobile app | Expo / React Native, TypeScript |
| Crypto | OpenPGP.js |
| Server | Django + Django REST Framework, PostgreSQL |
| Website | Astro + Vue |

See [docs/](docs/) for the [architecture](docs/ARCHITECTURE.md), the
[data model](docs/ERM.md) and the [roadmap](docs/ROADMAP.md).

## Getting started

Requirements: [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Node.js](https://nodejs.org) and [just](https://github.com/casey/just).

```sh
just install   # JavaScript dependencies
just up        # PostgreSQL, Adminer and Django in Docker
just migrate   # create the database tables
just superuser # optional: login for the Django admin
just venv      # local Python venv for linting and editor autocomplete (needs Python 3.14)
```

| What | Where |
|---|---|
| Django API / admin | http://localhost:8000/admin/ |
| Adminer (database UI) | http://localhost:8080 (server `db`, user/password/database `messenger`) |
| Website | `just web` → http://localhost:4321 |
| Mobile app | `just app`, then scan the QR code with Expo Go |

Run `just` to see all commands. Before you commit, run `just check` (lint, types and tests); `just fix` repairs formatting.
See the [coding standards](docs/CODING_STANDARDS.md).
