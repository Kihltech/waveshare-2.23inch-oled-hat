#!/usr/bin/env python3
"""
Test 04: Column offset diagnostic.

The SSD1305 has a 132-column GDDRAM but the display is only 128 pixels wide.
This test cycles through different column offsets (0-4) so you can visually
determine which one produces a correctly aligned image.

For each offset, it draws:
  - A 1px border around the full 128x32 area
  - The offset value as text
  - A right-edge marker (vertical line at x=127)

The correct offset will show:
  - Border perfectly aligned on all 4 edges
  - No garbage pixels to the right
  - Right-edge marker visible and flush with the display edge

Run: python3 test_04_offset_diagnostic.py
"""

import time
from PIL import Image, ImageDraw
from ssd1305 import SSD1305, WIDTH, HEIGHT


def test_offset(oled, offset):
    """Test a specific column offset value."""
    # Override the column address range with this offset
    image = Image.new('1', (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)

    # 1px border
    draw.rectangle([0, 0, WIDTH - 1, HEIGHT - 1], outline=1)

    # Corner markers (3x3 filled squares)
    draw.rectangle([0, 0, 2, 2], fill=1)
    draw.rectangle([WIDTH - 3, 0, WIDTH - 1, 2], fill=1)
    draw.rectangle([0, HEIGHT - 3, 2, HEIGHT - 1], fill=1)
    draw.rectangle([WIDTH - 3, HEIGHT - 3, WIDTH - 1, HEIGHT - 1], fill=1)

    # Offset label
    draw.text((30, 10), f"Offset = {offset}", fill=1)

    # Right-edge vertical bar at the last 2 columns
    draw.rectangle([WIDTH - 2, 6, WIDTH - 1, HEIGHT - 7], fill=1)

    # Left-edge vertical bar at the first 2 columns
    draw.rectangle([0, 6, 1, HEIGHT - 7], fill=1)

    # Convert image to buffer
    oled._image_to_buffer(image)

    # Send with the specified column offset
    oled.command(0x21, offset, offset + oled.width - 1)
    oled.command(0x22, 0, oled.pages - 1)
    oled.data(oled.buffer)


def main():
    print("=" * 60)
    print("Waveshare 2.23\" OLED HAT — Column Offset Diagnostic")
    print("=" * 60)
    print()
    print("This test cycles through column offsets 0 to 4.")
    print("Look for the offset where:")
    print("  - The border is perfectly aligned on ALL edges")
    print("  - No garbage/stray pixels on the right side")
    print("  - The right-edge bar is flush with the display edge")
    print()

    oled = SSD1305()
    try:
        oled.init()
        time.sleep(0.3)

        for offset in range(5):
            print(f"[TEST] Column offset = {offset}  (press Ctrl+C to stop)")
            test_offset(oled, offset)
            time.sleep(4)

        # Also test the COM pin configuration variants
        print()
        print("Now testing COM pin configurations with offset=2...")
        print()

        com_configs = [
            (0x02, "Sequential, no L/R remap"),
            (0x12, "Alternative, no L/R remap"),
            (0x22, "Sequential, L/R remap"),
            (0x32, "Alternative, L/R remap"),
        ]

        for com_val, desc in com_configs:
            print(f"[TEST] COM config 0x{com_val:02X}: {desc}")
            oled.command(0xDA, com_val)
            time.sleep(0.2)

            image = Image.new('1', (WIDTH, HEIGHT), 0)
            draw = ImageDraw.Draw(image)
            draw.rectangle([0, 0, WIDTH - 1, HEIGHT - 1], outline=1)
            draw.text((4, 4), f"COM=0x{com_val:02X}", fill=1)
            draw.text((4, 16), desc[:22], fill=1)

            oled._image_to_buffer(image)
            oled.command(0x21, 2, 2 + oled.width - 1)
            oled.command(0x22, 0, oled.pages - 1)
            oled.data(oled.buffer)
            time.sleep(4)

        print()
        print("-" * 60)
        print("Diagnostic complete.")
        print()
        print("Please report:")
        print("  1. Which column offset looked correct (0-4)?")
        print("  2. Which COM config displayed properly?")
        print("  3. Any remaining glitches?")

    except KeyboardInterrupt:
        print("\nAborted.")
    finally:
        oled.cleanup()


if __name__ == "__main__":
    main()
