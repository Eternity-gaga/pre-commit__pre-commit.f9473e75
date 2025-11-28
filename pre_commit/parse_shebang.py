from __future__ import annotations

import os.path
from typing import Mapping
from typing import TYPE_CHECKING

from identify.identify import parse_shebang_from_file

if TYPE_CHECKING:
    from typing import NoReturn


class ExecutableNotFoundError(OSError):
    def to_output(self) -> tuple[int, bytes, None]:
        return (1, self.args[0].encode(), None)


def parse_filename(filename: str) -> tuple[str, ...]:
    if not os.path.exists(filename):
        return ()
    else:
        return parse_shebang_from_file(filename)


def find_executable(exe: str, _environ: (Mapping[str, str] | None)=None) ->(str
     | None):
    """TODO: Implement this function"""
    environ = _environ if _environ is not None else os.environ
    path = environ.get('PATH', '')
    paths = path.split(os.pathsep)
    
    if os.name == 'nt':
        pathext = environ.get('PATHEXT', '.EXE;.CMD;.BAT;.COM').split(';')
        # Check if the exe already has an extension
        if any(exe.lower().endswith(ext.lower()) for ext in pathext):
            pathext = ['']
        else:
            pathext = [ext.lower() for ext in pathext]
    else:
        pathext = ['']
        
    for dir in paths:
        base = os.path.join(dir, exe)
        for ext in pathext:
            fullpath = base + ext
            if os.path.isfile(fullpath) and os.access(fullpath, os.X_OK):
                return fullpath
    return None


def normexe(orig: str) -> str:
    def _error(msg: str) -> NoReturn:
        raise ExecutableNotFoundError(f'Executable `{orig}` {msg}')

    if os.sep not in orig and (not os.altsep or os.altsep not in orig):
        exe = find_executable(orig)
        if exe is None:
            _error('not found')
        return exe
    elif os.path.isdir(orig):
        _error('is a directory')
    elif not os.path.isfile(orig):
        _error('not found')
    elif not os.access(orig, os.X_OK):  # pragma: win32 no cover
        _error('is not executable')
    else:
        return orig


def normalize_cmd(cmd: tuple[str, ...]) -> tuple[str, ...]:
    """Fixes for the following issues on windows
    - https://bugs.python.org/issue8557
    - windows does not parse shebangs

    This function also makes deep-path shebangs work just fine
    """
    # Use PATH to determine the executable
    exe = normexe(cmd[0])

    # Figure out the shebang from the resulting command
    cmd = parse_filename(exe) + (exe,) + cmd[1:]

    # This could have given us back another bare executable
    exe = normexe(cmd[0])

    return (exe,) + cmd[1:]
