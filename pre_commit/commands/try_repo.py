from __future__ import annotations

import argparse
import logging
import os.path

import pre_commit.constants as C
from pre_commit import git
from pre_commit import output
from pre_commit.clientlib import load_manifest
from pre_commit.commands.run import run
from pre_commit.store import Store
from pre_commit.util import cmd_output_b
from pre_commit.util import tmpdir
from pre_commit.util import yaml_dump
from pre_commit.xargs import xargs

logger = logging.getLogger(__name__)


def _repo_ref(tmpdir: str, repo: str, ref: (str | None)) ->tuple[str, str]:
    """Determine the repository path and reference to use.
    
    Args:
        tmpdir: Temporary directory path
        repo: Repository URL or path
        ref: Optional reference (branch/tag/commit)
    
    Returns:
        Tuple of (repository_path, reference)
    """
    if repo.startswith('file://') or os.path.exists(repo.replace('file://', '')):
        # Handle local repository
        repo_path = os.path.abspath(repo.replace('file://', ''))
        if ref is None:
            # Get current HEAD of the local repo
            ref = git.head_rev(repo_path)
        return repo_path, ref
    else:
        # Remote repository
        if ref is None:
            ref = git.head_rev(tmpdir, repo_url=repo)
        return repo, ref


def try_repo(args: argparse.Namespace) -> int:
    with tmpdir() as tempdir:
        repo, ref = _repo_ref(tempdir, args.repo, args.ref)

        store = Store(tempdir)
        if args.hook:
            hooks = [{'id': args.hook}]
        else:
            repo_path = store.clone(repo, ref)
            manifest = load_manifest(os.path.join(repo_path, C.MANIFEST_FILE))
            manifest = sorted(manifest, key=lambda hook: hook['id'])
            hooks = [{'id': hook['id']} for hook in manifest]

        config = {'repos': [{'repo': repo, 'rev': ref, 'hooks': hooks}]}
        config_s = yaml_dump(config)

        config_filename = os.path.join(tempdir, C.CONFIG_FILE)
        with open(config_filename, 'w') as cfg:
            cfg.write(config_s)

        output.write_line('=' * 79)
        output.write_line('Using config:')
        output.write_line('=' * 79)
        output.write(config_s)
        output.write_line('=' * 79)

        return run(config_filename, store, args)
