# For agents: this repository is a kit, not a vault

If a user asked you to set up a context vault, **read `SETUP.md` and follow it.**

- Never build the vault inside this repository, and never modify it. The vault goes in a separate, empty folder that the user chooses, with its own `git init` and its own remote.
- Copy files *from* `scaffold/` (and, on request, `catalog/`) *into* that folder.
- If you cloned this repo to read it, clone it to a temporary location outside the user's vault, and delete the clone when setup is done.

If you're here to contribute to the kit itself, the layout is in `README.md`, and `tests/smoke_test.sh` must pass before any change.
