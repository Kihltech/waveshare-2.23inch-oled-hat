#!/usr/bin/env python3
"""
Test 03: Full SSD1305 driver demo with Pillow rendering.

Demonstrates:
  1. Text rendering with default font
  2. System stats display (like Waveshare's stats.py)
  3. Graphics primitives (rectangles, lines, circles)
  4. Scrolling text
  5. Border test (verifies all edges are visible)

Run: python3 test_03_driver_demo.py
"""

import time
import subprocess
from PIL import Image, ImageDraw, ImageFont

from ssd1305 import SSD1305

WIDTH = 128
HEIGHT = 32


def get_system_stats():
    """Gather basic system stats."""
    stats = {}
    try:
        with open('/proc/loadavg', 'r') as f:
            stats['load'] = f.read().split()[0]
    except Exception:
        stats['load'] = '?'

    try:
        result = subprocess.run(['hostname', '-I'], capture_output=True, text=True)
        ips = result.stdout.strip().split()
        stats['ip'] = ips[0] if ips else 'no IP'
    except Exception:
        stats['ip'] = '?'

    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            stats['temp'] = f"{int(f.read().strip()) / 1000:.1f}°C"
    except Exception:
        stats['temp'] = '?'

    try:
        with open('/proc/meminfo', 'r') as f:
            lines = f.readlines()
            total = int(lines[0].split()[1])
            avail = int(lines[2].split()[1])
            used_pct = (total - avail) / total * 100
            stats['mem'] = f"{used_pct:.0f}%"
    except Exception:
        stats['mem'] = '?'

    return stats


def test_hello_world(oled):
    """Display Hello World text."""
    print("[TEST] Hello World text...")
    image = Image.new('1', (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)
    # Default font
    draw.text((2, 2), "Hello World!", fill=1)
    draw.text((2, 18), "SSD1305 @ 128x32", fill=1)
    oled.display(image)
    time.sleep(3)
    print("[OK]   Text rendered")


def test_system_stats(oled):
    """Display system statistics."""
    print("[TEST] System stats display...")
    stats = get_system_stats()
    image = Image.new('1', (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)
    draw.text((2, 0), f"IP: {stats['ip']}", fill=1)
    draw.text((2, 10), f"Load: {stats['load']}  {stats['temp']}", fill=1)
    draw.text((2, 20), f"Mem: {stats['mem']}", fill=1)
    oled.display(image)
    time.sleep(4)
    print("[OK]   Stats displayed")


def test_border(oled):
    """Draw a 1px border around the entire display edge."""
    print("[TEST] Border test (verifies all 4 edges visible)...")
    image = Image.new('1', (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, WIDTH - 1, HEIGHT - 1], outline=1, fill=0)
    # Add corner markers
    draw.rectangle([0, 0, 3, 3], fill=1)                       # Top-left
    draw.rectangle([WIDTH - 4, 0, WIDTH - 1, 3], fill=1)       # Top-right
    draw.rectangle([0, HEIGHT - 4, 3, HEIGHT - 1], fill=1)     # Bottom-left
    draw.rectangle([WIDTH - 4, HEIGHT - 4, WIDTH - 1, HEIGHT - 1], fill=1)  # Bottom-right
    # Center crosshair
    cx, cy = WIDTH // 2, HEIGHT // 2
    draw.line([cx - 5, cy, cx + 5, cy], fill=1)
    draw.line([cx, cy - 5, cx, cy + 5], fill=1)
    oled.display(image)
    time.sleep(3)
    print("[OK]   Border drawn — verify all 4 edges and corners are visible")


def test_graphics(oled):
    """Draw various graphics primitives."""
    print("[TEST] Graphics primitives...")
    image = Image.new('1', (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)

    # Filled rectangle
    draw.rectangle([2, 2, 20, 14], outline=1, fill=1)
    # Empty rectangle
    draw.rectangle([24, 2, 42, 14], outline=1, fill=0)
    # Circle
    draw.ellipse([46, 2, 58, 14], outline=1, fill=0)
    # Filled circle
    draw.ellipse([62, 2, 74, 14], outline=1, fill=1)
    # Diagonal lines
    draw.line([2, 18, 30, 30], fill=1)
    draw.line([2, 30, 30, 18], fill=1)
    # Triangle
    draw.polygon([(40, 30), (55, 18), (70, 30)], outline=1)
    # Dashed-ish horizontal line
    for x in range(78, 126, 4):
        draw.line([x, 24, x + 2, 24], fill=1)

    oled.display(image)
    time.sleep(3)
    print("[OK]   Graphics rendered")


def test_scrolling_text(oled):
    """Scroll text across the display."""
    print("[TEST] Scrolling text (software scroll)...")
    text = "   Waveshare 2.23\" OLED HAT -- SSD1305 driver proof of concept -- RPi 4B Bookworm   "
    font = ImageFont.load_default()

    # Measure text width
    dummy = Image.new('1', (1, 1))
    dummy_draw = ImageDraw.Draw(dummy)
    bbox = dummy_draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]

    for offset in range(0, text_width - WIDTH + 1, 2):
        image = Image.new('1', (WIDTH, HEIGHT), 0)
        draw = ImageDraw.Draw(image)
        draw.text((-offset, 10), text, font=font, fill=1)
        oled.display(image)
        time.sleep(0.03)

    time.sleep(1)
    print("[OK]   Scroll completed")


def main():
    print("=" * 60)
    print("Waveshare 2.23\" OLED HAT — Full Driver Demo")
    print("=" * 60)
    print()

    oled = SSD1305()
    try:
        oled.init()
        time.sleep(0.3)

        test_hello_world(oled)
        test_system_stats(oled)
        test_border(oled)
        test_graphics(oled)
        test_scrolling_text(oled)

        print()
        print("-" * 60)
        print("All demo tests completed successfully!")
        print()
        print("If everything displayed correctly, the SSD1305 driver is")
        print("working and ready for the luma.oled contribution.")

    except KeyboardInterrupt:
        print("\nAborted by user.")
    finally:
        oled.cleanup()


if __name__ == "__main__":
    main()
