from __future__ import annotations

import os.path

from pre_commit import output
from pre_commit.store import Store
from pre_commit.util import rmtree


def clean(store: Store) -> int:
    """TODO: Implement this function"""
    rmtree(store.directory)
    output.write_line(f'Cleaned {store.directory}.')
    return 0
