from __future__ import annotations

import contextlib
import os.path
from typing import Generator
from typing import Sequence

import toml

import pre_commit.constants as C
from pre_commit.envcontext import envcontext
from pre_commit.envcontext import PatchesT
from pre_commit.envcontext import Var
from pre_commit.hook import Hook
from pre_commit.languages import helpers
from pre_commit.prefix import Prefix
from pre_commit.util import clean_path_on_failure
from pre_commit.util import cmd_output_b

ENVIRONMENT_DIR = 'rustenv'
get_default_version = helpers.basic_get_default_version
healthy = helpers.basic_healthy


def get_env_patch(target_dir: str) -> PatchesT:
    return (
        ('PATH', (os.path.join(target_dir, 'bin'), os.pathsep, Var('PATH'))),
    )


@contextlib.contextmanager
def in_env(prefix: Prefix) -> Generator[None, None, None]:
    target_dir = prefix.path(
        helpers.environment_dir(ENVIRONMENT_DIR, C.DEFAULT),
    )
    with envcontext(get_env_patch(target_dir)):
        yield


def _add_dependencies(
        cargo_toml_path: str,
        additional_dependencies: set[str],
) -> None:
    with open(cargo_toml_path, 'r+') as f:
        cargo_toml = toml.load(f)
        cargo_toml.setdefault('dependencies', {})
        for dep in additional_dependencies:
            name, _, spec = dep.partition(':')
            cargo_toml['dependencies'][name] = spec or '*'
        f.seek(0)
        toml.dump(cargo_toml, f)
        f.truncate()


def install_environment(prefix: Prefix, version: str,
    additional_dependencies: Sequence[str]) -> None:
    """Install a Rust environment with the given version and dependencies."""
    directory = helpers.environment_dir(ENVIRONMENT_DIR, version)
    envdir = prefix.path(directory)
    os.makedirs(envdir, exist_ok=True)
    
    with clean_path_on_failure(envdir):
        # Initialize a new Cargo project if it doesn't exist
        cargo_toml_path = os.path.join(envdir, 'Cargo.toml')
        if not os.path.exists(cargo_toml_path):
            cmd_output_b('cargo', 'init', '--bin', cwd=envdir)
        
        # Add additional dependencies if any
        if additional_dependencies:
            _add_dependencies(cargo_toml_path, set(additional_dependencies))
        
        # Build the project to install dependencies
        cmd_output_b('cargo', 'build', cwd=envdir)


def run_hook(
        hook: Hook,
        file_args: Sequence[str],
        color: bool,
) -> tuple[int, bytes]:
    with in_env(hook.prefix):
        return helpers.run_xargs(hook, hook.cmd, file_args, color=color)
