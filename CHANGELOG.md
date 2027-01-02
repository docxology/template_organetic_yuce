# Changelog

All notable changes to this template are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Changed

- Require Python 3.14 for the refund example. Verify the same pinned YuCe kernel on 3.14 and 3.15 and check the API tables against source signatures.

## [2026.12.29] (planned)

### Changed

- Use calendar versions in the form `YYYY.MM.DD`, with an optional same-day revision. Earlier release identifiers remain unchanged.

## [0.1.0] - 2026-12-25

- Initial public template release for evidence-grounded projects on YuCe.
- Includes the refund-review example with byte-exact quote bindings,
  hash-chained journal traces, pinned receipts, and real-kernel integration
  tests.

### Added

- Repository-standard documentation tree: `docs/README.md` map,
  `docs/documentation-index.md`, `docs/repository-standard.md`,
  `docs/verification.md`, four task guides under `docs/guides/`, real
  `docs/api/index.md`, `docs/releases/v0.1.0.md`, and `CONTRIBUTING.md`.
- Canonical manuscript sources under `docs/manuscript/`:
  `refunds.md` (byte-identical copy of the code-referenced
  `manuscript/refunds.md`), `config.yaml` (`paper.version` `0.1.0`, ordered
  `files`), `references.bib`, and `figures/README.md`.
- `scripts/render_manuscript.py` and `scripts/check_versioning.py`, plus
  ignored `output/manuscript/`.

### Fixed

- `CITATION.cff` license corrected from Apache-2.0 to MIT to match the
  repository `LICENSE` (YuCe itself remains Apache-2.0).
