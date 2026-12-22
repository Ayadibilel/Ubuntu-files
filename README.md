# Ubuntu snapshot package copy (public data only)

A verified copy of public Ubuntu files, kept so that a pinned build can install them without depending on `snapshot.ubuntu.com` being up. It contains nothing but files published by Ubuntu.

- **Source:** `https://snapshot.ubuntu.com/ubuntu/20261125T000000Z` (Ubuntu 24.04 "noble", suites noble, noble-updates, noble-security; components main, universe; amd64).
- **Contents** (`nb-snapshot-ubuntu-20261125T000000Z-r1/`): a deterministic tar, split into three parts, of the suites' signed `InRelease` files, their `main` and `universe` amd64 `Packages.xz`, and 89 `.deb` packages; `PARTS.sha256` (the parts), `*.tar.sha256` (the joined tar), `*.SHA256SUMS` (every file in the tar); `fetch.py`, `pins.txt`, `extras.txt`, `fetch.log` (how the copy was made).
- **Verification:** every `Packages.xz` matches its `InRelease` entry; every `.deb` matches the signed index; the `InRelease` signatures verify with Ubuntu's archive key (`ubuntu-archive-keyring.gpg`). apt re-checks the signatures and hashes whenever it installs from this copy, so a modified copy is refused.
- **Rebuild:** `cat nb-snapshot-ubuntu-20261125T000000Z-r1/*.tar.part-* > copy.tar`, check it against `*.tar.sha256`, then `tar -xf copy.tar` and `sha256sum -c *.SHA256SUMS`.
- **Licences:** the packages are Ubuntu main/universe packages, redistributed unmodified under their own licences (see each package's `/usr/share/doc/<package>/copyright`).
- **Sources and licence texts:** `NOTICE.md` maps every binary in r1 and r2 to its exact source package (with the Debian/Ubuntu patches) at the same snapshot, and `LICENSES/` holds the licence texts. It applies to the copies in the earlier commits too.
- Please do not rewrite this repository's history: builds pin a commit.
- **r2** (`nb-snapshot-ubuntu-20261125T000000Z-r2/`, 2026-12-22): r1 plus 9 more `.deb` packages from the same snapshot, checked against the same signed indices; see its README. r1 is unchanged.
