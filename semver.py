#!/usr/bin/env python3
"""
semver-cli — Semantic Versioning parser, comparator, and bumper.

Usage:
    semver.py parse <version>
    semver.py validate <version>
    semver.py compare <v1> <v2>
    semver.py bump <major|minor|patch|premajor|preminor|prepatch|prerelease> <version>
    semver.py sort [--stdin] <version>...
    semver.py range <constraint> <version>...
"""

import re
import sys
import argparse
from typing import Optional, List

SEMVER_RE = re.compile(
    r'^(?P<major>0|[1-9]\d*)'
    r'\.(?P<minor>0|[1-9]\d*)'
    r'\.(?P<patch>0|[1-9]\d*)'
    r'(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)'
    r'(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?'
    r'(?:\+(?P<build>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$'
)


class Version:
    """Represents a parsed semantic version."""

    def __init__(self, major: int, minor: int, patch: int,
                 prerelease: Optional[str] = None, build: Optional[str] = None,
                 raw: Optional[str] = None):
        self.major = major
        self.minor = minor
        self.patch = patch
        self.prerelease = prerelease
        self.build = build
        self.raw = raw

    def __str__(self):
        if self.raw:
            return self.raw
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += f"-{self.prerelease}"
        if self.build:
            s += f"+{self.build}"
        return s

    @classmethod
    def parse(cls, version_str: str) -> 'Version':
        """Parse a semver string. Raises ValueError on invalid input."""
        m = SEMVER_RE.match(version_str.strip())
        if not m:
            raise ValueError(f"Invalid semver: '{version_str}'")
        return cls(
            major=int(m.group('major')),
            minor=int(m.group('minor')),
            patch=int(m.group('patch')),
            prerelease=m.group('prerelease'),
            build=m.group('build'),
            raw=version_str.strip()
        )

    @classmethod
    def new(cls, major: int, minor: int, patch: int,
            prerelease: Optional[str] = None) -> 'Version':
        """Create a new version (no build metadata, no raw)."""
        return cls(major, minor, patch, prerelease=prerelease)

    def _prekey(self) -> list:
        """Generate sortable prerelease key per semver spec §11."""
        if not self.prerelease:
            return []  # no prerelease = higher precedence
        parts = []
        for p in self.prerelease.split('.'):
            parts.append((0, int(p)) if p.isdigit() else (1, p))
        return parts

    def __lt__(self, other):
        return self._cmp(other) < 0

    def __gt__(self, other):
        return self._cmp(other) > 0

    def __eq__(self, other):
        return self._cmp(other) == 0

    def __le__(self, other):
        return self._cmp(other) <= 0

    def __ge__(self, other):
        return self._cmp(other) >= 0

    def _cmp(self, other) -> int:
        if self.major != other.major:
            return -1 if self.major < other.major else 1
        if self.minor != other.minor:
            return -1 if self.minor < other.minor else 1
        if self.patch != other.patch:
            return -1 if self.patch < other.patch else 1
        # prerelease: presence means LOWER precedence
        if self.prerelease and not other.prerelease:
            return -1
        if not self.prerelease and other.prerelease:
            return 1
        if self.prerelease and other.prerelease:
            a, b = self._prekey(), other._prekey()
            if a < b:
                return -1
            if a > b:
                return 1
        return 0

    def __repr__(self):
        return f"Version('{self}')"


def cmd_parse(version_str: str):
    """Parse and display version components."""
    v = Version.parse(version_str)
    print(f"Version:     {v}")
    print(f"  Major:     {v.major}")
    print(f"  Minor:     {v.minor}")
    print(f"  Patch:     {v.patch}")
    print(f"  Prerelease: {v.prerelease or '(none)'}")
    print(f"  Build:     {v.build or '(none)'}")


def cmd_validate(version_str: str):
    """Validate a semver string."""
    try:
        v = Version.parse(version_str)
        print(f"✓ Valid semver: {v}")
        return 0
    except ValueError as e:
        print(f"✗ {e}")
        return 1


def cmd_compare(v1_str: str, v2_str: str):
    """Compare two versions."""
    v1 = Version.parse(v1_str)
    v2 = Version.parse(v2_str)
    if v1 < v2:
        print(f"{v1} < {v2}")
    elif v1 > v2:
        print(f"{v1} > {v2}")
    else:
        print(f"{v1} == {v2}")


def cmd_bump(bump_type: str, version_str: str):
    """Bump a version."""
    v = Version.parse(version_str)

    if bump_type == 'major':
        new = Version.new(v.major + 1, 0, 0)
    elif bump_type == 'minor':
        new = Version.new(v.major, v.minor + 1, 0)
    elif bump_type == 'patch':
        if v.prerelease:
            # bumping patch on prerelease drops prerelease
            new = Version.new(v.major, v.minor, v.patch)
        else:
            new = Version.new(v.major, v.minor, v.patch + 1)
    elif bump_type == 'premajor':
        new = Version.new(v.major + 1, 0, 0, prerelease='0')
    elif bump_type == 'preminor':
        new = Version.new(v.major, v.minor + 1, 0, prerelease='0')
    elif bump_type == 'prepatch':
        new = Version.new(v.major, v.minor, v.patch + 1, prerelease='0')
    elif bump_type == 'prerelease':
        if v.prerelease:
            parts = v.prerelease.split('.')
            # try to increment the last numeric part
            for i in range(len(parts) - 1, -1, -1):
                if parts[i].isdigit():
                    parts[i] = str(int(parts[i]) + 1)
                    break
            else:
                parts.append('0')
            new = Version.new(v.major, v.minor, v.patch, prerelease='.'.join(parts))
        else:
            new = Version.new(v.major, v.minor, v.patch + 1, prerelease='0')
    else:
        print(f"Unknown bump type: {bump_type}", file=sys.stderr)
        print("Valid types: major, minor, patch, premajor, preminor, prepatch, prerelease", file=sys.stderr)
        return 1

    print(f"{v} → {new}")
    return 0


def cmd_sort(versions: List[str]):
    """Sort version strings."""
    parsed = []
    for s in versions:
        try:
            parsed.append(Version.parse(s))
        except ValueError as e:
            print(f"Skipping: {e}", file=sys.stderr)
    parsed.sort()
    for i, v in enumerate(parsed, 1):
        print(f"  {i}) {v}")


def cmd_range(constraint_str: str, versions: List[str]):
    """Filter versions by simple range constraints."""
    constraints = _parse_constraints(constraint_str)
    matched = []
    for s in versions:
        try:
            v = Version.parse(s)
            if all(c(v) for c in constraints):
                matched.append(s)
        except ValueError:
            pass
    if matched:
        print(f"  Matches: {', '.join(matched)}")
    else:
        print("  No matches")


def _parse_constraints(constraint_str: str) -> list:
    """Parse a simple constraint string like '>=1.0.0 <2.0.0'."""
    constraints = []
    for token in constraint_str.strip().split():
        if token.startswith('>='):
            ref = Version.parse(token[2:])
            constraints.append(lambda v, r=ref: v >= r)
        elif token.startswith('>'):
            ref = Version.parse(token[1:])
            constraints.append(lambda v, r=ref: v > r)
        elif token.startswith('<='):
            ref = Version.parse(token[2:])
            constraints.append(lambda v, r=ref: v <= r)
        elif token.startswith('<'):
            ref = Version.parse(token[1:])
            constraints.append(lambda v, r=ref: v < r)
        elif token.startswith('='):
            ref = Version.parse(token[1:])
            constraints.append(lambda v, r=ref: v == r)
        else:
            # bare version = exact match
            ref = Version.parse(token)
            constraints.append(lambda v, r=ref: v == r)
    return constraints


def main():
    parser = argparse.ArgumentParser(
        description='semver-cli — Semantic Versioning utility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''Examples:
  %(prog)s parse 1.2.3-beta.1+build.42
  %(prog)s compare 1.2.3 1.3.0
  %(prog)s bump major 1.2.3
  %(prog)s sort 2.0.0 1.0.0 1.5.0
  %(prog)s range ">=1.0.0 <2.0.0" 0.9.0 1.0.0 1.5.0 2.0.0
  %(prog)s validate 1.2.3
'''
    )

    sub = parser.add_subparsers(dest='command')

    p_parse = sub.add_parser('parse', help='Parse and display version components')
    p_parse.add_argument('version')

    p_valid = sub.add_parser('validate', help='Validate a semver string')
    p_valid.add_argument('version')

    p_cmp = sub.add_parser('compare', help='Compare two versions')
    p_cmp.add_argument('v1')
    p_cmp.add_argument('v2')

    p_bump = sub.add_parser('bump', help='Bump a version')
    p_bump.add_argument('type', choices=['major', 'minor', 'patch', 'premajor', 'preminor', 'prepatch', 'prerelease'])
    p_bump.add_argument('version')

    p_sort = sub.add_parser('sort', help='Sort version strings')
    p_sort.add_argument('versions', nargs='*')
    p_sort.add_argument('--stdin', action='store_true', help='Read versions from stdin')

    p_range = sub.add_parser('range', help='Filter versions by range constraint')
    p_range.add_argument('constraint')
    p_range.add_argument('versions', nargs='*')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == 'parse':
            cmd_parse(args.version)
        elif args.command == 'validate':
            return cmd_validate(args.version)
        elif args.command == 'compare':
            cmd_compare(args.v1, args.v2)
        elif args.command == 'bump':
            return cmd_bump(args.type, args.version)
        elif args.command == 'sort':
            versions = args.versions
            if args.stdin:
                versions += [line.strip() for line in sys.stdin if line.strip()]
            if not versions:
                print("No versions provided", file=sys.stderr)
                return 1
            cmd_sort(versions)
        elif args.command == 'range':
            versions = args.versions
            if not versions:
                print("No versions provided", file=sys.stderr)
                return 1
            cmd_range(args.constraint, versions)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
