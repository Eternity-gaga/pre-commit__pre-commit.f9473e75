from __future__ import annotations

import logging
import shlex
from typing import Any
from typing import NamedTuple
from typing import Sequence

from pre_commit.prefix import Prefix

logger = logging.getLogger('pre_commit')


class Hook(NamedTuple):
    src: str
    prefix: Prefix
    id: str
    name: str
    entry: str
    language: str
    alias: str
    files: str
    exclude: str
    types: Sequence[str]
    types_or: Sequence[str]
    exclude_types: Sequence[str]
    additional_dependencies: Sequence[str]
    args: Sequence[str]
    always_run: bool
    fail_fast: bool
    pass_filenames: bool
    description: str
    language_version: str
    log_file: str
    minimum_pre_commit_version: str
    require_serial: bool
    stages: Sequence[str]
    verbose: bool

    @property
    def cmd(self) -> tuple[str, ...]:
        """The command to run the hook, including the entry point and any arguments."""
        cmd = shlex.split(self.entry)
        if self.args:
            cmd.extend(self.args)
        return tuple(cmd)

    @property
    def install_key(self) -> tuple[Prefix, str, str, tuple[str, ...]]:
        """A unique key used for installation. Includes the prefix, language, and additional dependencies."""
        return (
            self.prefix,
            self.language,
            self.language_version,
            tuple(self.additional_dependencies),
        )

    @classmethod
    def create(cls, src: str, prefix: Prefix, dct: dict[str, Any]) -> Hook:
        """Create a new Hook instance from a dictionary."""
        kwargs = dict(dct)
        extra_keys = set(kwargs) - _KEYS
        if extra_keys:
            logger.warning(f'Unexpected key(s) present: {extra_keys}')

        # Set default values for optional fields
        defaults = {
            'alias': '',
            'files': '',
            'exclude': '',
            'types': [],
            'types_or': [],
            'exclude_types': [],
            'additional_dependencies': [],
            'args': [],
            'always_run': False,
            'fail_fast': False,
            'pass_filenames': True,
            'description': '',
            'language_version': 'default',
            'log_file': '',
            'minimum_pre_commit_version': '',
            'require_serial': False,
            'stages': [],
            'verbose': False,
        }

        for key, default in defaults.items():
            if key not in kwargs:
                kwargs[key] = default

        return cls(src=src, prefix=prefix, **kwargs)


_KEYS = frozenset(set(Hook._fields) - {'src', 'prefix'})
