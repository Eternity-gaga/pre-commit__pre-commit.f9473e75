from __future__ import annotations

import os.path
from typing import NamedTuple


class Prefix(NamedTuple):
    prefix_dir: str

    def path(self, *parts: str) -> str:
        return os.path.normpath(os.path.join(self.prefix_dir, *parts))

    def exists(self, *parts: str) -> bool:
        return os.path.exists(self.path(*parts))

    def star(self, end: str) ->tuple[str, ...]:
        """TODO: Implement this function"""
        matches = []
        for entry in os.listdir(self.prefix_dir):
            if entry.endswith(end):
                matches.append(os.path.normpath(os.path.join(self.prefix_dir, entry)))
        return tuple(matches)
