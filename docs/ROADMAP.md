# Roadmap

Each step is a branch with small commits. App and server are built feature by feature,
so every feature works end to end before the next one starts.

## 1. Foundation
- [x] Repository skeleton: Expo app, Django, Astro + Vue, shared `packages/pgp`
- [x] Docker Compose: PostgreSQL, Adminer, Django
- [x] justfile with local commands
- [ ] API contract (`docs/API.md`)

## 2. Crypto core
- [ ] `packages/pgp`: generate key, encrypt, decrypt, sign, verify
- [ ] Tests
- [ ] Native crypto in the app (react-native-quick-crypto) and a development build

## 3. Keys and login
- [ ] Server: USER, PUBLIC_KEY models, key upload with validation
- [ ] Server: challenge/response login, API tokens
- [ ] App: create or import a key, store it in SecureStore, log in

## 4. Contacts
- [ ] App: SQLite setup, contacts table
- [ ] App: add a contact by public key, show fingerprint, mark as verified

## 5. Messaging
- [ ] Server: MESSAGE model, send / fetch / confirm endpoints
- [ ] App: chat screen, encrypt and send, poll and decrypt
- [ ] App: history stored encrypted in SQLite, retry for unsent messages
- [ ] Server: scheduled cleanup of expired messages

## 6. Key directory
- [ ] Server: USER_ID model, e-mail verification
- [ ] Server: search by e-mail or fingerprint
- [ ] App: find a contact by e-mail

## 7. Website
- [ ] Astro landing page
- [ ] Vue key search (uses the server API)
- [ ] Vue encrypt/decrypt in the browser (uses `packages/pgp`)

## Later
- Push notifications
- Key rotation and "contact's key changed" warning
- QR-code key exchange
- Fingerprint/face unlock
- Key backup and export
