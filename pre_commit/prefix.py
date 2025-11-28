from __future__ import annotations

import os.path
from typing import NamedTuple


class Prefix(NamedTuple):
    prefix_dir: str

    def path(self, *parts: str) -> str:
        """Join the prefix directory with additional path parts."""
        return os.path.join(self.prefix_dir, *parts)

    def exists(self, *parts: str) -> bool:
        """Check if the path formed by prefix_dir and parts exists."""
        return os.path.exists(self.path(*parts))

    def star(self, end: str) -> tuple[str, ...]:
        """Return all files in prefix_dir that end with the given string."""
        try:
            return tuple(
                os.path.join(self.prefix_dir, f)
                for f in os.listdir(self.prefix_dir)
                if f.endswith(end)
            )
        except OSError:
            return tuple()
