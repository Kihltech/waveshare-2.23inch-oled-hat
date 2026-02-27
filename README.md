# Waveshare 2.23inch OLED HAT

Proof of concept driver and test suite for the Waveshare 2.23" OLED HAT with SSD1305 controller on Raspberry Pi.

The goal is to verify functionality, then contribute a generic SSD1305 driver to the [luma.oled](https://github.com/rm-hull/luma.oled) project.

## Hardware Specifications

| Specification       | Value                                      |
|---------------------|--------------------------------------------|
| Controller          | SSD1305                                    |
| Display Resolution  | 128 × 32 pixels                            |
| Controller GDDRAM   | 132 × 64 (display uses first 128×32 portion) |
| Interface (default) | 4-wire SPI                                 |
| Interface (alt)     | I2C (requires resoldering 0R resistors)    |
| Display Color       | White                                      |
| Display Size        | 2.23" diagonal                             |
| Viewing Angle       | > 160°                                     |
| Power Supply        | 3.3V / 5V                                  |
| Logic Level         | 3.3V                                       |

## SPI Pinout (Default)

| HAT Pin | RPi Pin  | BCM GPIO | Function                             |
|---------|----------|----------|--------------------------------------|
| VCC     | Pin 1    | —        | 3.3V Power                           |
| GND     | Pin 6    | —        | Ground                               |
| DIN     | Pin 19   | GPIO10   | SPI MOSI                             |
| CLK     | Pin 23   | GPIO11   | SPI SCLK                             |
| CS      | Pin 24   | GPIO8    | SPI CE0 (Chip Select)                |
| DC      | Pin 18   | GPIO24   | Data/Command selection               |
| RST     | Pin 22   | GPIO25   | Reset (active low)                   |

## Prerequisites

Tested on Raspberry Pi 4B running Raspberry Pi OS Debian Bookworm.

```bash
# Enable SPI
sudo raspi-config
# -> Interface Options -> SPI -> Enable
# Reboot after enabling

# Verify SPI is available
ls /dev/spidev*
# Should show /dev/spidev0.0 and /dev/spidev0.1

# Install system dependencies
sudo apt update
sudo apt install -y python3-pip python3-pil python3-numpy python3-venv

# Clone the repository
git clone https://github.com/Kihltech/waveshare-2.23inch-oled-hat.git
cd waveshare-2.23inch-oled-hat

# Create and activate virtual environment
python3 -m venv --system-site-packages venv
source venv/bin/activate

# Install Python dependencies
pip install spidev lgpio pillow
```

## Quick Start

Run the tests in order:

```bash
# Test 1: SPI bus and GPIO connectivity check
python3 test_01_spi_check.py

# Test 2: Raw SSD1305 initialization and fill screen
python3 test_02_raw_ssd1305.py

# Test 3: Full driver with Pillow rendering
python3 test_03_driver_demo.py
```

## SSD1305 vs SSD1306 Key Differences

The SSD1305 is similar to the SSD1306 but has important differences:

- **No internal charge pump** — the SSD1305 relies on external VCC (12V typ.) for the OLED panel, whereas SSD1306 has a built-in charge pump. The Waveshare HAT has an onboard DC-DC converter.
- **132×64 GDDRAM** — the internal buffer is 132 columns wide (vs 128 on SSD1306), requiring a column offset of 2 for centered 128-pixel display.
- **Brightness control** — uses a different command (0x82) for area color brightness, in addition to the standard contrast command (0x81).
- **Charge pump command differs** — SSD1306 uses 0x8D, SSD1305 does not support this command.

## Project Structure

```
├── README.md
├── ssd1305.py                # Standalone SSD1305 SPI driver module
├── test_01_spi_check.py      # SPI bus verification
├── test_02_raw_ssd1305.py    # Raw initialization and pixel test
├── test_03_driver_demo.py    # Full demo with text and graphics
├── test_04_offset_diagnostic.py  # Column offset diagnostic tool
└── .gitignore
```

## References

- [Waveshare Wiki](https://www.waveshare.com/wiki/2.23inch_OLED_HAT)
- [SSD1305 Datasheet (PDF)](https://cdn-shop.adafruit.com/datasheets/SSD1305.pdf)
- [luma.oled GitHub Issue #309](https://github.com/rm-hull/luma.oled/issues/309) — SSD1305 compatibility discussion
- [luma.oled Documentation](https://luma-oled.readthedocs.io/)

## License

MIT
