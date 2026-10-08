#!/usr/bin/env python3
import sys
import argparse
from datetime import datetime, timedelta

def convert_to_utc(ts_str, tz_offset_hours):
    """Convert HHMM timestamp from local time (tz_offset_hours) to UTC."""
    if len(ts_str) != 4 or not ts_str.isdigit():
        raise ValueError(f"Invalid timestamp format: {ts_str}")
    
    h = int(ts_str[:2])
    m = int(ts_str[2:])
    total_minutes = h * 60 + m - tz_offset_hours * 60
    
    day_change = 0
    while total_minutes < 0:
        total_minutes += 24 * 60
        day_change -= 1
    while total_minutes >= 24 * 60:
        total_minutes -= 24 * 60
        day_change += 1
        
    return f"{total_minutes // 60:02d}{total_minutes % 60:02d}", day_change

def main():
    parser = argparse.ArgumentParser(
        description="Convert TSV QSO data to plain-text log format."
    )
    parser.add_argument("input_file", help="Path to the input TSV file")
    parser.add_argument("-o", "--output", default=None, help="Output file path (default: stdout)")
    parser.add_argument("-d", "--date", default="2026-10-03", help="Base date in YYYY-MM-DD format")
    parser.add_argument("-f", "--freq", default="3500", help="Frequency in kHz")
    parser.add_argument("-m", "--mode", default="PH", help="Mode (e.g., PH, CW)")
    parser.add_argument("-c", "--cont", default="HM", help="Continent/Zone")
    parser.add_argument("-y", "--mycallsign", default="ES0MVM", help="Your callsign")
    parser.add_argument("-tz", "--tzoffset", type=int, default=3,
                        help="Timezone offset of input timestamps from UTC (hours)")
    args = parser.parse_args()

    try:
        base_date = datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        print("Error: Invalid date format. Use YYYY-MM-DD.", file=sys.stderr)
        sys.exit(1)

    out = open(args.output, 'w', encoding='utf-8') if args.output else sys.stdout
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                parts = line.split('\t')
                if len(parts) < 4:
                    print(f"Warning: Skipping line {line_num} (expected 4 tab-separated columns)", file=sys.stderr)
                    continue

                callsign = parts[0].strip().upper()
                received_serial = parts[1].strip()
                given_serial = parts[2].strip()
                ts = parts[3].strip()

                try:
                    utc_time, day_mod = convert_to_utc(ts, args.tzoffset)
                    current_date = base_date + timedelta(days=day_mod)
                    date_str = current_date.strftime("%Y-%m-%d")
                except Exception as e:
                    print(f"Warning: Skipping line {line_num} ({e})", file=sys.stderr)
                    continue

                # Format serials with leading zeros (3 digits)
                try:
                    recv_ser = f"{int(received_serial):03d}"
                    give_ser = f"{int(given_serial):03d}"
                except ValueError:
                    print(f"Warning: Skipping line {line_num} (invalid serial number)", file=sys.stderr)
                    continue

                # Construct log line: last field is fixed '1' as requested
                log_line = (
                    f"QSO:{args.freq:>5}{args.mode:>3}{date_str:>11}{utc_time:>5} "
                    f"{args.mycallsign}       59 {give_ser:>3}  "
                    f"{args.cont:>3} {callsign}       59 {recv_ser:>3}   1 "
                )
                out.write(log_line + "\n")

    except FileNotFoundError:
        print(f"Error: Input file '{args.input_file}' not found.", file=sys.stderr)
        sys.exit(1)
    finally:
        if args.output and out != sys.stdout:
            out.close()

if __name__ == "__main__":
    main()
