"""
Core library functions for wordlist manipulation.
"""

import json
import re
from typing import Dict, List, Tuple, Optional


def has_special_chars(text: str) -> bool:
    """
    Check if text contains non-ASCII characters.

    Args:
        text: String to check

    Returns:
        True if text contains non-ASCII characters, False otherwise
    """
    try:
        text.encode('ascii')
        return False
    except UnicodeEncodeError:
        return True


def load_transformation_config(config_path: str) -> Dict[str, str]:
    """
    Load transformation configuration from a JSON file.

    Args:
        config_path: Path to the JSON configuration file

    Returns:
        Dictionary mapping source characters to target characters

    Raises:
        FileNotFoundError: If config file doesn't exist
        json.JSONDecodeError: If config file is invalid JSON
    """
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    # Validate that config is a dictionary
    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object (dictionary)")

    return config


def transform_text(
    text: str,
    transformations: Dict[str, str],
    case_sensitive: bool = True,
    handle_titlecase: bool = False
) -> Tuple[str, bool]:
    """
    Transform text according to character mapping rules.

    Args:
        text: Input text to transform
        transformations: Dictionary mapping source to target characters/strings
        case_sensitive: If False, apply transformations to both cases
        handle_titlecase: If True, generate titlecase variants for multi-char sequences

    Returns:
        Tuple of (transformed_text, was_transformed)
        - transformed_text: The text after applying transformations
        - was_transformed: True if any transformation was applied, False otherwise
    """
    result = text

    # Build complete transformation map
    transform_map = dict(transformations)

    if not case_sensitive:
        # Add uppercase/lowercase variants
        additional_transforms = {}
        for src, dst in transformations.items():
            # Add uppercase source
            if src.islower():
                additional_transforms[src.upper()] = dst.upper()
            elif src.isupper():
                additional_transforms[src.lower()] = dst.lower()
        transform_map.update(additional_transforms)

    if handle_titlecase:
        # Add titlecase variants for multi-character sequences
        additional_transforms = {}
        for src, dst in transformations.items():
            # Only process multi-character sequences
            if len(src) > 1:
                # Generate titlecase: first char upper, rest lower
                titlecase_src = src[0].upper() + src[1:].lower()

                # Generate corresponding titlecase destination
                if len(dst) > 1:
                    titlecase_dst = dst[0].upper() + dst[1:].lower()
                else:
                    # For single-char destinations, use title() or upper()
                    titlecase_dst = dst.title() if dst.islower() else dst.upper()

                # Only add if not already in the map
                if titlecase_src not in transform_map:
                    additional_transforms[titlecase_src] = titlecase_dst

        transform_map.update(additional_transforms)

    # Sort by length (longest first) to handle multi-character sequences
    sorted_keys = sorted(transform_map.keys(), key=len, reverse=True)

    for src in sorted_keys:
        dst = transform_map[src]
        result = result.replace(src, dst)

    # Check if any transformation occurred
    was_transformed = result != text

    return result, was_transformed


def split_wordlist(
    input_file: str,
    output_special: str,
    output_normal: str,
    input_encoding: str = 'utf-8',
    output_encoding: str = 'utf-8'
) -> Tuple[int, int]:
    """
    Split wordlist into files with and without special characters.

    Args:
        input_file: Path to input wordlist file
        output_special: Path to output file for words with special chars
        output_normal: Path to output file for words without special chars
        input_encoding: Character encoding of input file
        output_encoding: Character encoding for output files

    Returns:
        Tuple of (special_count, normal_count)
    """
    special_count = 0
    normal_count = 0

    with open(input_file, 'r', encoding=input_encoding, errors='replace') as infile, \
         open(output_special, 'w', encoding=output_encoding) as special_file, \
         open(output_normal, 'w', encoding=output_encoding) as normal_file:

        for line in infile:
            line = line.rstrip('\n\r')

            if has_special_chars(line):
                special_file.write(line + '\n')
                special_count += 1
            else:
                normal_file.write(line + '\n')
                normal_count += 1

    return special_count, normal_count


def transform_wordlist(
    input_file: str,
    output_file: str,
    transformations: Dict[str, str],
    input_encoding: str = 'utf-8',
    output_encoding: str = 'utf-8',
    case_sensitive: bool = True,
    handle_titlecase: bool = False,
    only_transformed: bool = False
) -> Tuple[int, int]:
    """
    Transform wordlist according to character mapping rules.

    Args:
        input_file: Path to input wordlist file
        output_file: Path to output file
        transformations: Dictionary mapping source to target characters
        input_encoding: Character encoding of input file
        output_encoding: Character encoding for output file
        case_sensitive: If False, apply transformations to both cases
        handle_titlecase: If True, generate titlecase variants for multi-char sequences
        only_transformed: If True, only write lines where transformation occurred

    Returns:
        Tuple of (total_lines_read, lines_written)
    """
    total_lines = 0
    lines_written = 0

    with open(input_file, 'r', encoding=input_encoding, errors='replace') as infile, \
         open(output_file, 'w', encoding=output_encoding) as outfile:

        for line in infile:
            line = line.rstrip('\n\r')
            total_lines += 1

            transformed, was_transformed = transform_text(
                line, transformations, case_sensitive, handle_titlecase
            )

            # Write line if: not filtering OR transformation occurred
            if not only_transformed or was_transformed:
                outfile.write(transformed + '\n')
                lines_written += 1

    return total_lines, lines_written
