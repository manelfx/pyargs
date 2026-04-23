"""
Module for argument parsing.
"""

import argparse
import logging
import os
import re
from collections.abc import Iterable, Sequence
from typing import Any

import configargparse
import yaml

from .json import set_defaults


class YAMLParser:
    """Class for extending functionality of yaml.safe_load()."""

    INCLUDE_TAG = "!include"

    def load(self, stream, Loader=None):  # noqa: N802 - matches PyYAML signature
        _ = Loader
        return self.safe_load(stream)

    def safe_load(self, stream):
        """Replacement for yaml.safe_load()."""

        def yaml_expand(lines, file_dir):
            """This functions adds the following capabilities when reding yaml files:
            1 - Other yaml files can be included with "!include <file>".
            2 - Environment variables are replaced by variable values with "$<var>".

            For 1, ideally we would like to add an "!include" constructor to
            yaml.SafeLoader (or to a subclass), but we get an error anyway since
            before the yaml file is parsed, it is scanned (a pre-step), which
            currently can not be tweaked to allow yaml file inclusion.
            Instead, we pre-load all yaml file resolving all inclusions even
            before invoking "yaml.safe_load()".
            """

            # we first inserts an included files into parent stream
            res = ""
            for line in lines:
                if not line:
                    continue

                if not line.strip():
                    continue

                if res:
                    res += "\n"

                if line.strip().startswith(self.INCLUDE_TAG):
                    filepath = line.strip().split(" ")[1]
                    filepath = os.path.expanduser(filepath)

                    if not os.path.isabs(filepath) and file_dir:
                        filepath = os.path.join(file_dir, filepath)

                    with open(filepath) as inputfile:
                        raw = inputfile.read()

                    file_dir = os.path.dirname(filepath)
                    res += yaml_expand(raw.split("\n"), file_dir)
                    continue

                res += line

            # we now replace existing env variables by its values
            res = os.path.expandvars(res)
            res = re.sub(r"\$\{[A-Za-z0-9_]+\}", "", res)
            return res

        # expand yaml file before loading it
        root_dir = os.path.dirname(stream.name)
        stream = yaml_expand(stream.read().split("\n"), root_dir)
        return yaml.safe_load(stream)


class ConfigFileParser(configargparse.YAMLConfigFileParser):
    """Config file parser class."""

    def _load_yaml(self):
        yaml_module, safe_loader, ruamel = super()._load_yaml()
        _ = yaml_module
        return YAMLParser(), safe_loader, ruamel


class DeprecateAction(configargparse.Action):
    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: str | Sequence[Any] | None,
        option_string: str | None = None,
    ) -> None:
        _ = (parser, namespace, values, option_string)
        # Argument is deprecated and thus ignored
        return None


class ArgumentParser(configargparse.ArgumentParser):
    """CLI argument parser class."""

    def __init__(self, *args, **kwargs):

        # default parameters
        kwargs.setdefault("formatter_class", configargparse.ArgumentDefaultsRawHelpFormatter)
        kwargs.setdefault("config_file_parser_class", ConfigFileParser)

        super().__init__(*args, **kwargs)

    def parse_args(
        self,
        args: Iterable[str] | None = None,
        namespace: argparse.Namespace | None = None,
        config_file_contents: str | None = None,
        env_vars: dict[str, str] | None = None,
        *,
        json_options: bool = False,
    ):

        # add DEPRECATED suffix to deprecated options
        for action in self._actions:
            if isinstance(action, DeprecateAction):
                help_text = action.help or ""
                action.help = f"{help_text} -- DEPRECATED".strip()

        # add json arguments if required
        if json_options:
            jgrp = self.add_argument_group("JSON options")
            jgrp.add_argument(
                "--json-indent",
                type=int,
                default=4,
                help=(
                    "On output JSON, indent value on how elements will be pretty-printed"
                    " (0 means compact representation)"
                ),
            )

        # always add logging arguments
        lgrp = self.add_argument_group("Logging options")
        lgrp.add_argument(
            "--logging-format",
            default="[%(asctime)s %(levelname)s %(filename)s:%(lineno)d] %(message)s",
            help="Format for logging information",
        )
        lgrp.add_argument(
            "--logging-level",
            default="INFO",
            choices=list(logging.getLevelNamesMapping().keys()),
            help="Verbosity level for logging information",
        )

        # parser arguments
        args = super().parse_args(
            args=args,
            namespace=namespace,
            config_file_contents=config_file_contents,
            env_vars=env_vars,
        )

        # effectively remove deprecated arguments from namespace
        for action in self._actions:
            if isinstance(action, DeprecateAction):
                delattr(args, action.dest)

        # json options
        if json_options:
            set_defaults(args)

        # logging options
        logging.basicConfig(format=args.logging_format, level=args.logging_level)

        return args


# public classes and constants from configargparse module namespace
Action = configargparse.Action
