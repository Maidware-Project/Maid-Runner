# homebrew packaging

`maid-runner.rb` is the source formula, mirrored to the
[`Maidware-Project/homebrew-tap`](https://github.com/Maidware-Project/homebrew-tap)
tap at `Formula/maid-runner.rb`.

The formula pins the GitHub tag tarball for the current release. After a tag
is pushed, refresh the url/sha256 and mirror the formula to the tap:

```sh
curl -fsSL https://github.com/Maidware-Project/Maid-Runner/archive/refs/tags/vX.Y.Z.tar.gz | sha256sum
```

Validate on Linuxbrew (with the formula in a tap):

```sh
brew style Maidware-Project/tap/maid-runner
brew audit --formula Maidware-Project/tap/maid-runner
```
