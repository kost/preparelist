"""
splitlist - Split wordlist into files with/without special characters
"""

import argparse
import sys
from pathlib import Path
from .core import split_wordlist


def main():
    """Main entry point for splitlist command."""
    parser = argparse.ArgumentParser(
        description='Split wordlist into files with and without special characters',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  splitlist -i words.txt -s special.txt -n normal.txt
  splitlist -i words.txt -s special.txt -n normal.txt --input-encoding iso-8859-2
  splitlist -i words.txt -s special.txt -n normal.txt --output-encoding ascii
        """
    )

    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input wordlist file'
    )

    parser.add_argument(
        '-s', '--special',
        required=True,
        help='Output file for words with special characters'
    )

    parser.add_argument(
        '-n', '--normal',
        required=True,
        help='Output file for words without special characters'
    )

    parser.add_argument(
        '--input-encoding',
        default='utf-8',
        help='Input file character encoding (default: utf-8)'
    )

    parser.add_argument(
        '--output-encoding',
        default='utf-8',
        help='Output file character encoding (default: utf-8)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    args = parser.parse_args()

    # Check if input file exists
    if not Path(args.input).is_file():
        print(f"Error: Input file '{args.input}' not found", file=sys.stderr)
        return 1

    try:
        if args.verbose:
            print(f"Reading from: {args.input}")
            print(f"Input encoding: {args.input_encoding}")
            print(f"Output encoding: {args.output_encoding}")

        special_count, normal_count = split_wordlist(
            args.input,
            args.special,
            args.normal,
            args.input_encoding,
            args.output_encoding
        )

        if args.verbose:
            print(f"\nResults:")
            print(f"  Words with special chars: {special_count} -> {args.special}")
            print(f"  Words without special chars: {normal_count} -> {args.normal}")
            print(f"  Total: {special_count + normal_count}")
        else:
            print(f"Special: {special_count}, Normal: {normal_count}")

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
