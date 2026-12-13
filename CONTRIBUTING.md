# Contributing to the GE550 port

[繁體中文](CONTRIBUTING.zh-TW.md)

A useful first contribution is a public source or a reproducible offline comparison that resolves one uncertainty. Start with an issue and identify the board revision, region, source revision and firmware build. Indicate whether the result comes from a retail observation, a public sample, source inspection, compiled evidence or a hypothesis. Give the exact file, line range, symbol or document page.

## Changes and review

1. Branch from `dev/ge550-ipq9574`. Keep each commit focused on one change. Preserve history and avoid force pushes.
2. Update the evidence or compatibility table alongside the change. Explain contradictory evidence and what would resolve it. Use **UNTESTED** in every firmware and DTB research reference or artifact name.
3. Run `python3 tools/check_evidence.py`. For a tree change, follow [the offline validation notes](outputs/ge550-minimal/validation.md). Record tool versions, both positive and negative results and any new diagnostics. Separate source compilation, schema checks, driver binding and observed traffic.
4. Review the staged diff and file list. Run `git diff --cached --check` and `gitleaks dir . --redact` on a clean public checkout. Open a PR against the development branch with the related issue, evidence, test scope and remaining risks. Maintainers can promote reviewed work to `main`.

## Privacy and scope

Share the minimum redacted observation. Keep raw logs, account names, addresses, SSIDs, serials, tokens, QR codes, calibration and firmware outside Git. Link third-party material with a page or commit pin. Preserve SPDX notices and contribute only material you can license under the [project terms](NOTICE.md).

The current work is offline. A contribution requires no device login, disassembly, console interaction, reboot or flash writes. Keep recovery research to documented support and verifiable source observations. Do not post secrets or bypass instructions in public issues.
