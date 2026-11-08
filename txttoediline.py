#!/usr/bin/env python3
"""
Convert a simple “callsign grid‑locator timestamp” log file to the
required “date;timestamp:callsign;mode;raport given;;raport taken;;;my locator;0;;N;N;”
format.

Usage
-----
    python log_converter.py <input_file>

The input file must contain one record per line:

        callsign   grid_locator   timestamp

where *grid_locator* is a string that normally contains a number (e.g.
“ko29ik”).  The script extracts the numeric part, adds 30 to obtain the
“raport” values, builds the other fields and prints the result to STDOUT.

The name of the input file itself contains the date (digits only).  
That date string is used unchanged as the “date” field in the output.
"""

import argparse
import re
import sys


def extract_date_from_filename(fname: str) -> str:
    """
    Return the digit part of the filename (everything before the first dot).
    Example:  "261103.txt" → "261103"
    """
    name = fname.split('.')[0]
    if not name.isdigit():
        raise ValueError(f'Filename "{fname}" does not contain a digit‑only date part.')
    return name


def extract_number(s: str) -> int:
    """
    Find the first integer inside *s* (regular expression).  If none is found,
    return 0.
    """
    m = re.search(r'\d+', s)
    return int(m.group()) if m else 0


def make_my_locator(grid: str) -> str:
    """
    Produce the “my locator” field.

    The example expects the original grid string with its last *letter*
    replaced by ‘j’.  If the string ends with a non‑letter we simply append
    ‘j’.
    """
    if not grid:
        return "j"
    # replace the final alphabetic character, otherwise just add 'j'
    if grid[-1].isalpha():
        return grid[:-1] + 'j'
    else:
        return grid + 'j'


def transform_line(line: str, date_str: str) -> str:
    """
    Convert a single input line to the required output format.
    Returns the formatted line (without trailing newline).
    """
    # split on any whitespace – the file uses simple spaces
    parts = line.strip().split()
    if len(parts) < 3:
        raise ValueError(f'Line does not contain three fields: "{line}"')

    callsign, grid_locator, timestamp = parts[0], parts[1], parts[2]

    # 1. callsign → upper‑case
    callsign_up = callsign.upper()

    # 2. mode → length of the grid locator
    mode = len(grid_locator)

    # 3. raport values – take the first number inside the grid locator,
    #    add 30 (as seen in the example)
    num = extract_number(grid_locator) + 30

    # 4. my locator
    my_loc = make_my_locator(grid_locator)

    # Build the output line exactly as required:
    # date;timestamp;callsign;mode;raport given;;raport taken;;;my locator;0;;N;N;
    out = (
        f"{date_str};{timestamp};"
        f"{callsign_up};{mode};{num};;"
        f"{num};;;"
        f"{my_loc};0;;N;N;"
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert log file to the required format.")
    parser.add_argument("input_file", help="Path to the log file (date part is taken from the filename).")
    args = parser.parse_args()

    try:
        date_str = extract_date_from_filename(args.input_file)
    except ValueError as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(1)

    try:
        with open(args.input_file, "r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, start=1):
                raw = raw.rstrip("\n")
                if not raw.strip():          # skip empty lines
                    continue
                try:
                    converted = transform_line(raw, date_str)
                    print(converted)
                except Exception as exc:
                    sys.stderr.write(f"Line {lineno}: {exc}\n")
    except OSError as e:
        sys.stderr.write(f"Cannot read file '{args.input_file}': {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
