#!/usr/bin/env python3
"""
Test 01: SPI bus and GPIO verification.

Checks that:
  1. SPI device files exist
  2. spidev can open the bus
  3. lgpio can access the GPIO chip and control DC/RST pins
  4. A basic SPI transfer works (loopback not required)

Run: python3 test_01_spi_check.py
"""

import os
import sys


def check_spi_device():
    """Verify SPI device files exist."""
    spi_devices = ["/dev/spidev0.0", "/dev/spidev0.1"]
    found = []
    for dev in spi_devices:
        if os.path.exists(dev):
            found.append(dev)
    if found:
        print(f"[OK]   SPI devices found: {', '.join(found)}")
        return True
    else:
        print("[FAIL] No SPI devices found. Enable SPI via raspi-config.")
        return False


def check_spidev():
    """Verify spidev module works."""
    try:
        import spidev
        spi = spidev.SpiDev()
        spi.open(0, 0)
        spi.max_speed_hz = 1000000
        spi.mode = 0
        # Attempt a dummy transfer
        spi.xfer2([0x00])
        spi.close()
        print(f"[OK]   spidev: opened SPI0.0 successfully")
        return True
    except Exception as e:
        print(f"[FAIL] spidev: {e}")
        return False


def check_lgpio():
    """Verify lgpio can control GPIO pins."""
    RST_PIN = 25
    DC_PIN = 24
    try:
        import lgpio
        h = lgpio.gpiochip_open(0)
        lgpio.gpio_claim_output(h, RST_PIN)
        lgpio.gpio_claim_output(h, DC_PIN)

        # Toggle RST and DC pins
        lgpio.gpio_write(h, RST_PIN, 1)
        lgpio.gpio_write(h, DC_PIN, 0)
        lgpio.gpio_write(h, RST_PIN, 0)
        lgpio.gpio_write(h, DC_PIN, 1)
        lgpio.gpio_write(h, RST_PIN, 1)

        lgpio.gpiochip_close(h)
        print(f"[OK]   lgpio: GPIO chip opened, RST (GPIO{RST_PIN}) and DC (GPIO{DC_PIN}) toggled")
        return True
    except Exception as e:
        print(f"[FAIL] lgpio: {e}")
        return False


def check_pillow():
    """Verify Pillow is available."""
    try:
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('1', (128, 32), 0)
        draw = ImageDraw.Draw(img)
        draw.text((0, 0), "test", fill=1)
        print(f"[OK]   Pillow: Image creation and drawing works")
        return True
    except Exception as e:
        print(f"[FAIL] Pillow: {e}")
        return False


def main():
    print("=" * 60)
    print("Waveshare 2.23\" OLED HAT — SPI & GPIO Verification")
    print("=" * 60)
    print()

    results = []
    results.append(("SPI device files", check_spi_device()))
    results.append(("spidev module", check_spidev()))
    results.append(("lgpio module", check_lgpio()))
    results.append(("Pillow library", check_pillow()))

    print()
    print("-" * 60)
    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    print(f"Results: {passed}/{total} checks passed")
    if passed == total:
        print("All prerequisites met. Proceed to test_02_raw_ssd1305.py")
    else:
        print("Fix the issues above before continuing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
