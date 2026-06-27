# semver-cli

A fast, dependency-free CLI tool for parsing, comparing, validating, and bumping [Semantic Versioning](https://semver.org/) strings.

## Features

- **Parse** semver strings into their components (major, minor, patch, prerelease, build)
- **Compare** two versions with clear output
- **Bump** major, minor, patch, or prerelease versions
- **Validate** semver strings against the spec
- **Sort** a list of versions
- **Filter** versions by range constraints
- Zero dependencies — pure Python, works anywhere

## Installation

```bash
# Clone and use directly
git clone https://github.com/technicalanalysis00005-cell/semver-cli.git
cd semver-cli
chmod +x semver.py

# Or copy to PATH
sudo cp semver.py /usr/local/bin/semver-cli
```

## Usage

### Parse a version

```bash
$ python3 semver.py parse 1.2.3-beta.1+build.42

Version: 1.2.3-beta.1+build.42
  Major:     1
  Minor:     2
  Patch:     3
  Prerelease: beta.1
  Build:     build.42
```

### Compare two versions

```bash
$ python3 semver.py compare 1.2.3 1.3.0

1.2.3 < 1.3.0

$ python3 semver.py compare 2.0.0 2.0.0

2.0.0 == 2.0.0
```

### Validate a version

```bash
$ python3 semver.py validate 1.2.3

✓ Valid semver

$ python3 semver.py validate 1.2

✗ Invalid semver: must have 3 numeric parts (got '1.2')
```

### Bump a version

```bash
$ python3 semver.py bump major 1.2.3

1.2.3 → 2.0.0

$ python3 semver.py bump minor 1.2.3

1.2.3 → 1.3.0

$ python3 semver.py bump patch 1.2.3

1.2.3 → 1.2.4

$ python3 semver.py bump prerelease 1.2.3-beta.1

1.2.3-beta.1 → 1.2.3-beta.2

$ python3 semver.py bump premajor 1.2.3

1.2.3 → 2.0.0-0
```

### Sort versions

```bash
$ python3 semver.py sort 2.0.0 1.0.0 1.5.0 1.2.3 3.0.0-alpha.1

  1) 1.0.0
  2) 1.2.3
  3) 1.5.0
  4) 2.0.0
  5) 3.0.0-alpha.1
```

### Filter by range

```bash
$ python3 semver.py range ">=1.2.0 <2.0.0" 1.0.0 1.2.0 1.5.3 2.0.0 2.1.0

  Matches: 1.2.0, 1.5.3
```

### Pipe-friendly mode

```bash
$ cat versions.txt | python3 semver.py sort --stdin

1.0.0
1.2.3
1.5.0
2.0.0
```

## Semver Spec

This tool follows [Semantic Versioning 2.0.0](https://semver.org/):

```
MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
```

- **MAJOR** — incompatible API changes
- **MINOR** — backwards-compatible functionality additions
- **PATCH** — backwards-compatible bug fixes
- **PRERELEASE** — dot-separated identifiers (e.g., `alpha.1`, `rc.3`)
- **BUILD** — dot-separated metadata (ignored in precedence)

## License

MIT
