"""
Module for handling json constructs in pyargs.
"""

import json as json_orig

# Default values set at pyargs module.
# this must correspond to original json module default whe applies.
DEFAULTS = {"indent": None}


def set_defaults(args):
    """Set module default values based in input args from pyargs."""

    for key in DEFAULTS:
        arg_key = f"json_{key}"
        if hasattr(args, arg_key):
            DEFAULTS[key] = getattr(args, arg_key)


# default methods to original json module
dump = json_orig.dump
load = json_orig.load
loads = json_orig.loads
JSONDecoder = json_orig.JSONDecoder
JSONDecodeError = json_orig.JSONDecodeError
JSONEncoder = json_orig.JSONEncoder


def dumps(obj, **kwargs):
    """json.dumps overriding DEFAULT values in this module."""

    # for this module, indent=0 means compact formatting (indent=None)
    indent = kwargs.pop("indent", DEFAULTS["indent"]) or None

    return json_orig.dumps(obj, indent=indent, **kwargs)
