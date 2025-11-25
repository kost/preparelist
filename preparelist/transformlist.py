"""
transformlist - Transform wordlist characters according to configuration
"""

import argparse
import sys
from pathlib import Path
from .core import load_transformation_config, transform_wordlist


def main():
    """Main entry point for transformlist command."""
    parser = argparse.ArgumentParser(
        description='Transform wordlist characters according to configuration file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  transformlist -i words.txt -o transformed.txt -c config.json
  transformlist -i words.txt -o transformed.txt -c config.json --case-insensitive
  transformlist -i words.txt -o transformed.txt -c config.json --handle-titlecase
  transformlist -i words.txt -o transformed.txt -c config.json --only-transformed
  transformlist -i words.txt -o out.txt -c config.json --input-encoding iso-8859-2
  transformlist -i words.txt -o out.txt -c config.json --output-encoding ascii
        """
    )

    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input wordlist file'
    )

    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output wordlist file'
    )

    parser.add_argument(
        '-c', '--config',
        required=True,
        help='Transformation configuration file (JSON format)'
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
        '--case-insensitive',
        action='store_true',
        help='Apply transformations to both uppercase and lowercase'
    )

    parser.add_argument(
        '--handle-titlecase',
        action='store_true',
        help='Generate titlecase variants for multi-character sequences (e.g., "nj" also matches "Nj")'
    )

    parser.add_argument(
        '--only-transformed',
        action='store_true',
        help='Only output lines where transformation occurred'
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

    # Check if config file exists
    if not Path(args.config).is_file():
        print(f"Error: Config file '{args.config}' not found", file=sys.stderr)
        return 1

    try:
        if args.verbose:
            print(f"Reading from: {args.input}")
            print(f"Config file: {args.config}")
            print(f"Input encoding: {args.input_encoding}")
            print(f"Output encoding: {args.output_encoding}")
            print(f"Case sensitive: {not args.case_insensitive}")
            print(f"Handle titlecase: {args.handle_titlecase}")
            print(f"Only transformed: {args.only_transformed}")

        # Load transformation config
        transformations = load_transformation_config(args.config)

        if args.verbose:
            print(f"\nTransformations loaded: {len(transformations)} rules")
            for src, dst in list(transformations.items())[:5]:
                print(f"  '{src}' -> '{dst}'")
            if len(transformations) > 5:
                print(f"  ... and {len(transformations) - 5} more")

        # Transform wordlist
        total_lines, lines_written = transform_wordlist(
            args.input,
            args.output,
            transformations,
            args.input_encoding,
            args.output_encoding,
            case_sensitive=not args.case_insensitive,
            handle_titlecase=args.handle_titlecase,
            only_transformed=args.only_transformed
        )

        if args.verbose:
            print(f"\nResults:")
            print(f"  Total lines read: {total_lines}")
            print(f"  Lines written: {lines_written}")
            if args.only_transformed:
                print(f"  Lines skipped (no transformation): {total_lines - lines_written}")
            print(f"  Output written to: {args.output}")
        else:
            if args.only_transformed:
                print(f"Processed {total_lines} lines, wrote {lines_written} transformed lines")
            else:
                print(f"Processed {total_lines} lines")

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        if args.verbose:
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
