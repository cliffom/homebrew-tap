# Homebrew tap for Turbo Go

Install [Turbo Go](https://github.com/cliffom/turbo-go) on an Apple Silicon Mac.

```sh
brew install cliffom/tap/turbo-go
tgo
```

Follow the [first program](https://github.com/cliffom/turbo-go#first-program)
to create, run and debug a Go module. The formula exposes only `tgo`.
The IDE uses its private Go SDK, gopls, Delve and offline graphics template.
Debugging requires Apple's Command Line Tools or Xcode.

Run `brew update` and `brew upgrade turbo-go` to upgrade. Run
`brew uninstall turbo-go` to remove the IDE. Projects stay in their own folders.

## Release updates

[Update Turbo Go](https://github.com/cliffom/homebrew-tap/actions/workflows/update.yml)
checks hourly for the highest published stable `vMAJOR.MINOR.PATCH` release of
`cliffom/turbo-go`. For an immediate check after publishing, run

```sh
gh workflow run update.yml --repo cliffom/homebrew-tap
```

The workflow checks the release asset digest against `SHA256SUMS`.
On Apple Silicon, Homebrew installs the existing formula, upgrades if needed,
verifies the archive checksum and runs `brew test` before uninstalling.
Manual runs also test an unchanged formula. Only a separate job can write
the verified change to this tap. No cross-repository secret is required.

If a run fails, inspect its log, correct the release assets or formula
and run the command again. For an already distributed version, publish a new
patch release instead of replacing the archive. If GitHub disables scheduled
runs after inactivity, re-enable the workflow in Actions before retrying.

Run `python3 -m unittest -v` for local tests. With GitHub CLI authenticated,
`python3 update.py` prepares the formula locally for inspection with `git diff`.
