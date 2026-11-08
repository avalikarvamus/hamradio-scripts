#!/usr/bin/env python3
import sys
import re
from datetime import datetime, timedelta

def parse_date_from_filename(filename):
    """Extracts YYYY-MM-DD from a ddmmyy.txt filename."""
    base = filename.replace('.txt', '')
    if len(base) != 6 or not base.isdigit():
        raise ValueError("Filename must be in ddmmyy format (e.g., 071126.txt)")
    
    day = int(base[0:2])
    month = int(base[2:4])
    year = int(base[4:6])
    
    # Year cutoff: <50 -> 20xx, >=50 -> 19xx
    year += 2000 if year < 50 else 1900
    return f"{year:04d}-{month:02d}-{day:02d}"

def convert_to_utc(timestamp_str):
    """Converts HHMM Estonian local time (UTC+2) to UTC."""
    local_dt = datetime.strptime(timestamp_str, "%H%M")
    # Estonia standard time is UTC+2. 
    # For automatic DST handling, replace with: 
    # from zoneinfo import ZoneInfo; estonia = ZoneInfo("Europe/Tallinn")
    # utc_dt = local_dt.replace(tzinfo=estonia).astimezone(ZoneInfo("UTC"))
    utc_dt = local_dt - timedelta(hours=2)
    return utc_dt.strftime("%H%M")

def main():
    if len(sys.argv) < 2:
        print("Usage: python qso_convert.py <input_file.txt> [MY_CALLSIGN]")
        print("Example: python qso_convert.py 071126.txt ES0MVM")
        sys.exit(1)

    input_file = sys.argv[1]
    my_callsign = sys.argv[2] if len(sys.argv) > 2 else "MYCALL"

    try:
        date_str = parse_date_from_filename(input_file)
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)

    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            parts = line.strip().split()
            if len(parts) != 4:
                continue  # Skip empty or malformed lines
            
            callsign, recv_serial, given_serial, timestamp = parts

            try:
                utc_time = convert_to_utc(timestamp)
                
                # Format output matching your requested structure
                # Serial numbers are zero-padded to 3 digits as in your example
                out_line = (
                    f"QSO:  3500 PH {date_str} {utc_time} "
                    f"{my_callsign:<12}59  "
                    f"{int(given_serial):03d}    "
                    f"{callsign:<12}59  "
                    f"{int(recv_serial):03d}"
                )
                print(out_line)
                
            except ValueError:
                print(f"⚠️  Skipping line {line_num}: invalid timestamp '{timestamp}'")

if __name__ == "__main__":
    main()
