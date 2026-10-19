"""Named random streams from the one fixed seed, so a change in one part does not shift another."""
import zlib

import numpy as np

import config


def rng(name):
    return np.random.default_rng([config.SEED, zlib.crc32(name.encode("utf-8"))])
