from __future__ import annotations

import collections


def auto_namedtuple(classname='auto_namedtuple', **kwargs):
    """Returns an automatic namedtuple object.

    Args:
        classname - The class name for the returned object.
        **kwargs - Properties to give the returned object.
    """
    namedtuple_class = collections.namedtuple(classname, kwargs.keys())
    return namedtuple_class(**kwargs)
