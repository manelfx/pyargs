"""Unit tests for pyargs module."""

import os

import configargparse

import pyargs


def test_pyargs_expand():
    """Test pyargs new expand capabilities."""

    options = ["one", "two", "three"]

    def parse_args(argparser, filename):

        # add argument options
        argparser.add_argument("-c", is_config_file=True)
        for opt in options:
            argparser.add_argument(f"--{opt}")

        # parse cmd with yaml file
        cfgfile = os.path.join(os.path.dirname(__file__), filename)
        args = argparser.parse_args(["-c", cfgfile])
        print(vars(args))
        return args

    # using configargparse
    config_argparser = configargparse.ArgumentParser()
    config_args = parse_args(config_argparser, "test_argparse_all.yaml")
    config_dict = vars(config_args)
    # lets expand env variables ourselves
    for opt in options:
        config_dict[opt] = os.path.expandvars(config_dict[opt])

    # using pyargs -- with no inline
    ni_argparser = pyargs.ArgumentParser()
    ni_args = parse_args(ni_argparser, "test_argparse_all.yaml")
    ni_dict = vars(ni_args)

    # using pyargs -- with inline
    wi_argparser = pyargs.ArgumentParser()
    wi_args = parse_args(wi_argparser, "test_argparse_one.yaml")
    wi_dict = vars(wi_args)

    # main options must be the same with inlining
    for opt in options:
        assert config_dict[opt] == wi_dict[opt]

    # we expect logging options with pyargs module
    assert "logging_level" in wi_dict

    # except for -c option, all options must be the same w/ or w/o inlining
    wi_dict.pop("c")
    ni_dict.pop("c")
    assert wi_dict == ni_dict
