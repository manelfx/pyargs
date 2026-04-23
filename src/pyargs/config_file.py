import base64
import configparser
import json
import logging
import os
import tempfile


class ConfigFile:
    def __init__(self, filename, default="default", prefix="", sort_keys=True):
        self.filename = filename
        self.default = default
        self.prefix = prefix
        self.sort_keys = sort_keys
        self.full_fn = os.path.expanduser(filename)
        self.hndl = configparser.ConfigParser()
        self.hndl.read(self.full_fn)

    def profile_name(self, profile):
        # sections must be "[<prefix><profile>]", unless it is default section
        if self.prefix and profile != self.default:
            profile = f"{self.prefix}{profile}"
        return profile

    def get(self, profile, entry, b64=False):
        logging.info(f"Retrieving {entry} from {self.filename}/{profile}")
        profile = self.profile_name(profile)
        if profile in self.hndl:
            value = self.hndl[profile].get(entry)
            return self.__from_b64(value) if b64 else value
        return None

    def put(self, profile, entry, value, b64=False):
        profile = self.profile_name(profile)
        if not self.hndl.has_section(profile):
            self.hndl.add_section(profile)
        self.hndl[profile][entry] = self.__to_b64(value) if b64 else value

    def write(self):
        # write config in tmp file, then replace target file
        # this is done to guarantee atomicity
        tmp_fd, tmp_fn = tempfile.mkstemp(dir=os.path.dirname(self.full_fn))
        os.close(tmp_fd)
        with open(tmp_fn, "w") as fhndl:
            # if required, rewrite sections alphabetically,
            # so config file is sorted by section name
            if self.sort_keys:
                sorted_sections = dict(sorted(self.hndl.items()))
                self.hndl.clear()
                self.hndl.read_dict(sorted_sections)
            self.hndl.write(fhndl)
        os.replace(tmp_fn, self.full_fn)

    @staticmethod
    def __to_b64(value):
        return base64.b64encode(json.dumps(value).encode()).decode("utf-8")

    @staticmethod
    def __from_b64(value):
        return json.loads(base64.b64decode(value).decode("utf-8"))
