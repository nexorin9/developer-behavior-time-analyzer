#!/usr/bin/env python
"""Test script to identify JSON serialization issues"""

import json
from datetime import date

# Test with date object
test_data = {
    "key1": "value1",
    "key2": date(2026, 3, 7),
    "key3": {"nested_key": date(2026, 3, 8)}
}

print("Testing date serialization...")
try:
    result = json.dumps(test_data, default=str)
    print("SUCCESS: Converted to string")
    print(result)
except TypeError as e:
    print(f"ERROR: {e}")

# Test with custom converter
def convert_dates(obj):
    if isinstance(obj, date):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: convert_dates(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_dates(item) for item in obj]
    return obj

print("\nTesting with custom converter...")
try:
    result = json.dumps(test_data, default=convert_dates)
    print("SUCCESS: Converted with custom converter")
    print(result)
except TypeError as e:
    print(f"ERROR: {e}")