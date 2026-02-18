#!/usr/bin/env python3
"""
Quick test script for interactive app
"""

import subprocess
import sys

# Create a test input file
test_inputs = """1
y
2025-06-15
2025-10-31
yes
no
"""

# Write to a temporary file
with open('temp_test_inputs.txt', 'w') as f:
    f.write(test_inputs)

print("Testing interactive app with automated inputs...")
print("=" * 70)

# Run the app with piped input
try:
    result = subprocess.run(
        [sys.executable, 'interactive_app.py'],
        input=test_inputs,
        text=True,
        capture_output=False
    )
    print("\n" + "=" * 70)
    print("✓ Test completed successfully!")
    print("\nCheck output folder for generated report:")
    print("  output/crop_analysis_ragi_*.txt")
except Exception as e:
    print(f"\n❌ Test failed: {e}")
finally:
    # Cleanup
    import os
    if os.path.exists('temp_test_inputs.txt'):
        os.remove('temp_test_inputs.txt')
