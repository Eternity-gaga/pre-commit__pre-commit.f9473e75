from __future__ import annotations

import contextlib
import os.path
import shutil
import tempfile
from typing import Generator
from typing import Sequence

import pre_commit.constants as C
from pre_commit.envcontext import envcontext
from pre_commit.envcontext import PatchesT
from pre_commit.envcontext import Var
from pre_commit.hook import Hook
from pre_commit.languages import helpers
from pre_commit.prefix import Prefix
from pre_commit.util import clean_path_on_failure
from pre_commit.util import win_exe
from pre_commit.util import yaml_load

ENVIRONMENT_DIR = 'dartenv'

get_default_version = helpers.basic_get_default_version
healthy = helpers.basic_healthy


def get_env_patch(venv: str) -> PatchesT:
    return (
        ('PATH', (os.path.join(venv, 'bin'), os.pathsep, Var('PATH'))),
    )


@contextlib.contextmanager
def in_env(prefix: Prefix) -> Generator[None, None, None]:
    directory = helpers.environment_dir(ENVIRONMENT_DIR, C.DEFAULT)
    envdir = prefix.path(directory)
    with envcontext(get_env_patch(envdir)):
        yield


def install_environment(prefix: Prefix, version: str,
    additional_dependencies: Sequence[str]) ->None:
    """Installs a Dart environment with the specified version and dependencies."""
    envdir = prefix.path(helpers.environment_dir(ENVIRONMENT_DIR, version))
    with clean_path_on_failure(envdir):
        os.makedirs(envdir, exist_ok=True)
        
        # Dart doesn't have built-in version management like Python,
        # so we just verify dart is available
        helpers.run_setup_cmd(prefix, ('dart', '--version'))
        
        # Create pubspec.yaml with dependencies
        pubspec = {
            'name': 'pre_commit_dart_package',
            'environment': {'sdk': f'^{version}'},
            'dependencies': {dep.split('==')[0]: dep.split('==')[1] if '==' in dep else 'any'
                            for dep in additional_dependencies},
        }
        
        with tempfile.NamedTemporaryFile('w', dir=prefix.prefix_dir) as f:
            f.write('name: pre_commit_dart_package\n')
            f.write(f'environment:\n  sdk: "^{version}"\n')
            if additional_dependencies:
                f.write('dependencies:\n')
                for dep in additional_dependencies:
                    if '==' in dep:
                        pkg, ver = dep.split('==')
                        f.write(f'  {pkg}: {ver}\n')
                    else:
                        f.write(f'  {dep}: any\n')
            f.flush()
            
            # Install dependencies
            helpers.run_setup_cmd(prefix, ('dart', 'pub', 'get'), cwd=envdir)


def run_hook(
        hook: Hook,
        file_args: Sequence[str],
        color: bool,
) -> tuple[int, bytes]:
    with in_env(hook.prefix):
        return helpers.run_xargs(hook, hook.cmd, file_args, color=color)
