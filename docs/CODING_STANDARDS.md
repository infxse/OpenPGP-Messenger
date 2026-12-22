# Coding standards

Tools enforce formatting and most rules, so this page only covers what they cannot decide for you.

```sh
just check   # everything: lint, types, tests
just fix     # fix formatting and simple lint errors
```

| Part | Lint and format | Types | Tests |
|---|---|---|---|
| Django | Ruff (`server/ruff.toml`) | – | Django test runner |
| Astro, Vue, Expo, `packages/` | Biome (`biome.json`) | `astro check`, `vue-tsc`, `tsc` | `node --test` |

Do not switch a rule off to get a check green. If a rule really does not fit, disable it for that one line and say why.

## Everywhere

- Code, comments and docs are in English.
- Comments explain why, not what.
- New logic comes with a test. A bug fix comes with a test that failed before.
- No new dependency for something a few lines or the platform can do.

## Security

- Private keys, passphrases and decrypted text never leave the device and never appear in logs, errors or test data.
- Do not write your own cryptography. Everything goes through OpenPGP.js in `packages/pgp`.
- The server validates all input itself, even if the app already did.
- The sender of a message comes from the API token, never from the request body.
- Secrets come from environment variables, never from the repository.

## Django

- Rules about data belong in the database (`UniqueConstraint`, `CheckConstraint`), not only in Python.
- Input and output go through DRF serializers. List the fields explicitly, never `fields = '__all__'`.
- Views stay thin: check permission, validate, call the logic, respond.
- Filter by the logged-in account in the query itself, so nobody can reach another account's data by guessing an ID.
- Use `select_related` / `prefetch_related` when a loop reads related objects.
- Every model change has its migration in the same commit. Never edit a migration that is already on `main`.
- Dates are timezone-aware: `timezone.now()`, not `datetime.now()`.

## TypeScript

- `strict` stays on. Use `unknown` and check it instead of `any`.
- Treat API responses as untrusted: check them before use.
- Do not swallow errors. Handle them or let them reach the caller.

## Astro and Vue

- Default to `.astro` components, which ship no JavaScript. Use a Vue island only for interactive parts.
- Pick the laziest loading that works: `client:visible`, then `client:idle`, then `client:load`.
- Vue components use `<script setup lang="ts">` with typed props and emits.
- No `v-html` or `set:html` with data from users or the API.
- Use real HTML elements (`button`, `label`, `nav`) and give every input a label.

## Expo

- Files in `src/app/` are routes only. Shared components and logic live next to it in `src/`.
- Private key and token go in SecureStore, never in SQLite or AsyncStorage.
- Install native packages with `npx expo install`, so the version fits the SDK.

## Git

- `main` only changes through pull requests, merged by **rebase**. The history stays linear, without merge commits.
- One logical change per commit, and every commit passes `just check`.
- Commit messages are one line: `<type>: <description>` with `feat`, `fix`, `chore`, `docs`, `refactor` or `ci`.
- Branches are named the same way: `feat/login`, `fix/token-expiry`.
- Update a branch with `git rebase origin/main`, not with a merge.
- Pull request descriptions are short bullet points.
