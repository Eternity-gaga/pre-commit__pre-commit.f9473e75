from __future__ import annotations

import argparse
from typing import Sequence

import pre_commit.constants as C
from pre_commit import git
from pre_commit.clientlib import load_config
from pre_commit.commands.run import Classifier
from pre_commit.repository import all_hooks
from pre_commit.store import Store


def check_all_hooks_match_files(config_file: str) -> int:
    config = load_config(config_file)
    classifier = Classifier.from_config(
        git.get_all_files(), config['files'], config['exclude'],
    )
    retv = 0

    for hook in all_hooks(config, Store()):
        if hook.always_run or hook.language == 'fail':
            continue
        elif not classifier.filenames_for_hook(hook):
            print(f'{hook.id} does not apply to this repository')
            retv = 1

    return retv


def main(argv: (Sequence[str] | None)=None) ->int:
    """TODO: Implement this function"""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--config', default=C.CONFIG_FILE,
        help='Path to the config file',
    )
    args = parser.parse_args(argv)
    return check_all_hooks_match_files(args.config)


if __name__ == '__main__':
    raise SystemExit(main())
