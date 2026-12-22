# OpenPGP Messenger

A mobile OpenPGP app for Android and iOS, in the spirit of GpgFrontend and Kleopatra.
There is no server and no account: you and your chat partner swap public keys, and every
message is encrypted on the phone. You send the encrypted text through any channel you like
(WhatsApp, Signal, SMS, e-mail…). Only the person with the matching private key can read it.

## How it works

1. **My key**: create a key pair (Curve25519, passphrase-protected) or import a secret key
   exported from GpgFrontend/Kleopatra. Share your public key with your partner.
2. **Contacts**: copy your partner's public key and add it. Compare the fingerprint with them
   in person or by phone. This is what protects you from a man-in-the-middle.
3. **Chat**: pick a contact, type, tap *Encrypt & share*. Messages are signed by you and
   encrypted to your partner and to yourself. To read a reply, copy the PGP message and tap
   *Decrypt from clipboard*. The app shows whether a known contact signed it.

Keys are interoperable with GnuPG, GpgFrontend, Kleopatra and OpenKeychain.

## Stack

- [Expo](https://expo.dev) / React Native, TypeScript
- [OpenPGP.js](https://openpgpjs.org) v6 (used by Proton Mail, independently audited)
- [react-native-quick-crypto](https://github.com/margelo/react-native-quick-crypto): native WebCrypto, which OpenPGP.js needs
- Private key in Keychain/Keystore via `expo-secure-store`; public keys in AsyncStorage

## Development

Because of the native crypto module this app does **not** run in Expo Go; it needs a development build.

```sh
npm install
npm test                 # crypto round-trip tests (Node)
npx tsc --noEmit         # typecheck
npm run android          # needs Android Studio / Android SDK
npm run ios              # needs macOS + Xcode
```

Without a local SDK, build in the cloud with EAS: `npx eas-cli@latest build --profile development --platform android`.

## Security notes

- The passphrase is never stored; you enter it per session.
- Decrypted messages are not saved anywhere.
- The clipboard is readable by other apps: clear it after copying sensitive text.
