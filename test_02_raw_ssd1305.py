#!/usr/bin/env python3
"""
Test 02: Raw SSD1305 initialization and display test.

Performs a hardware-level test:
  1. Reset the display via RST pin
  2. Send the SSD1305 initialization sequence
  3. Fill the screen white (all pixels on)
  4. Clear the screen
  5. Display a checkerboard pattern
  6. Test display inversion

This verifies the SPI communication, GPIO control, and SSD1305
init sequence are all working correctly.

Run: python3 test_02_raw_ssd1305.py
"""

import time
import sys

from ssd1305 import SSD1305


def test_init(oled):
    """Test basic initialization — display should wake up."""
    print("[TEST] Initializing SSD1305...")
    oled.init()
    time.sleep(0.5)
    print("[OK]   Display initialized (should be blank/dark)")


def test_fill_white(oled):
    """Fill entire display with white pixels."""
    print("[TEST] Filling screen white (all pixels on)...")
    oled.fill_screen()
    time.sleep(2)
    print("[OK]   Screen should be fully lit")


def test_clear(oled):
    """Clear the display."""
    print("[TEST] Clearing screen...")
    oled.clear()
    time.sleep(1)
    print("[OK]   Screen should be blank")


def test_checkerboard(oled):
    """Display a checkerboard pattern to verify pixel mapping."""
    print("[TEST] Displaying checkerboard pattern...")
    for page in range(oled.pages):
        for x in range(oled.width):
            # Alternate every 4 pixels for visibility
            if (x // 4 + page) % 2 == 0:
                oled.buffer[page * oled.width + x] = 0xFF
            else:
                oled.buffer[page * oled.width + x] = 0x00
    oled.display()
    time.sleep(2)
    print("[OK]   Checkerboard displayed — verify even pattern with no offset")


def test_stripes_horizontal(oled):
    """Display horizontal stripes (alternating pages)."""
    print("[TEST] Displaying horizontal stripes...")
    for page in range(oled.pages):
        val = 0xFF if page % 2 == 0 else 0x00
        for x in range(oled.width):
            oled.buffer[page * oled.width + x] = val
    oled.display()
    time.sleep(2)
    print("[OK]   Horizontal stripes — verify 4 bands (2 lit, 2 dark)")


def test_stripes_vertical(oled):
    """Display vertical stripes."""
    print("[TEST] Displaying vertical stripes...")
    for page in range(oled.pages):
        for x in range(oled.width):
            oled.buffer[page * oled.width + x] = 0xFF if (x // 8) % 2 == 0 else 0x00
    oled.display()
    time.sleep(2)
    print("[OK]   Vertical stripes — verify even spacing across full width")


def test_inversion(oled):
    """Test display inversion."""
    print("[TEST] Testing display inversion...")
    oled.invert(True)
    time.sleep(1.5)
    oled.invert(False)
    time.sleep(0.5)
    print("[OK]   Inversion toggled — colors should have briefly swapped")


def test_contrast(oled):
    """Test contrast control."""
    print("[TEST] Testing contrast sweep...")
    oled.fill_screen()
    for contrast in range(0, 256, 16):
        oled.set_contrast(contrast)
        time.sleep(0.15)
    oled.set_contrast(0x7F)  # Reset to middle
    time.sleep(0.5)
    print("[OK]   Contrast swept 0→255 — brightness should have changed")


def main():
    print("=" * 60)
    print("Waveshare 2.23\" OLED HAT — Raw SSD1305 Test")
    print("=" * 60)
    print()
    print("Ensure the HAT is seated on the GPIO header.")
    print("Press Ctrl+C at any time to abort.")
    print()

    oled = SSD1305()
    try:
        test_init(oled)
        test_fill_white(oled)
        test_clear(oled)
        test_checkerboard(oled)
        test_stripes_horizontal(oled)
        test_stripes_vertical(oled)
        test_inversion(oled)
        test_contrast(oled)

        print()
        print("-" * 60)
        print("All raw tests completed.")
        print()
        print("Expected results:")
        print("  - Fill white:   Entire screen brightly lit")
        print("  - Clear:        Screen goes dark")
        print("  - Checkerboard: Even 4px squares, no offset or skipping")
        print("  - H-stripes:    Two lit + two dark horizontal bands")
        print("  - V-stripes:    Even vertical bars across full width")
        print("  - Inversion:    Brief color swap")
        print("  - Contrast:     Smooth brightness ramp")
        print()
        print("If the checkerboard has offset pixels or skipped lines,")
        print("the column offset or COM config may need adjustment.")
        print()
        print("Proceed to test_03_driver_demo.py for Pillow rendering.")

    except KeyboardInterrupt:
        print("\nAborted by user.")
    finally:
        oled.cleanup()


if __name__ == "__main__":
    main()
