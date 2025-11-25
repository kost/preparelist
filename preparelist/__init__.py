"""
preparelist - Wordlist manipulation tools for non-ASCII characters

This package provides tools for splitting and transforming wordlists
containing special characters from various character sets.
"""

__version__ = "0.1.0"
__author__ = "kost"
__license__ = "MIT"

from .core import (
    has_special_chars,
    load_transformation_config,
    transform_text,
    split_wordlist,
    transform_wordlist,
)

__all__ = [
    "has_special_chars",
    "load_transformation_config",
    "transform_text",
    "split_wordlist",
    "transform_wordlist",
]
