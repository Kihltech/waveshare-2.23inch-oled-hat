#!/usr/bin/env python3
"""
Standalone SSD1305 OLED driver for Raspberry Pi via SPI.

Designed for the Waveshare 2.23inch OLED HAT (128x32, SSD1305 controller).
Uses lgpio for GPIO control (compatible with Raspberry Pi OS Bookworm)
and spidev for SPI communication.

SSD1305 Key Characteristics:
  - GDDRAM: 132 x 64 pixels (only 128x32 used on this display)
  - Column offset: 2 (132-128=4, centered: offset=2)
  - No internal charge pump (external VCC via onboard DC-DC)
  - Page addressing: 4 pages of 8 pixels each for 32-pixel height

Reference: SSD1305 Datasheet (Solomon Systech)
"""

import time
import spidev
import lgpio

# Default GPIO pins for the Waveshare 2.23" OLED HAT
RST_PIN = 25  # BCM GPIO25 — Reset (active low)
DC_PIN = 24   # BCM GPIO24 — Data/Command (low=command, high=data)
CS_PIN = 8    # BCM GPIO8  — CE0 (active low, managed by spidev)

# Display dimensions
WIDTH = 128
HEIGHT = 32
PAGES = HEIGHT // 8  # 4 pages

# SSD1305 column offset — GDDRAM is 132 columns wide, display is 128
COLUMN_OFFSET = 4


class SSD1305:
    """SSD1305 OLED driver over SPI for Raspberry Pi."""

    def __init__(self, width=WIDTH, height=HEIGHT, rst=RST_PIN, dc=DC_PIN,
                 spi_bus=0, spi_device=0, spi_speed=8000000):
        self.width = width
        self.height = height
        self.pages = height // 8
        self.rst = rst
        self.dc = dc

        # Buffer: 1 byte per 8 vertical pixels, arranged in pages
        self.buffer = [0x00] * (self.width * self.pages)

        # Initialize lgpio
        self.gpio = lgpio.gpiochip_open(0)
        lgpio.gpio_claim_output(self.gpio, self.rst)
        lgpio.gpio_claim_output(self.gpio, self.dc)

        # Initialize SPI
        self.spi = spidev.SpiDev()
        self.spi.open(spi_bus, spi_device)
        self.spi.max_speed_hz = spi_speed
        self.spi.mode = 0  # SPI mode 0 (CPOL=0, CPHA=0)
        self.spi.no_cs = False

    def command(self, *cmds):
        """Send one or more command bytes to the SSD1305."""
        lgpio.gpio_write(self.gpio, self.dc, 0)  # DC low = command
        for cmd in cmds:
            self.spi.writebytes([cmd])

    def data(self, data_bytes):
        """Send data bytes to the SSD1305 GDDRAM."""
        lgpio.gpio_write(self.gpio, self.dc, 1)  # DC high = data
        # spidev has a transfer limit, send in chunks
        chunk_size = 4096
        for i in range(0, len(data_bytes), chunk_size):
            self.spi.writebytes(data_bytes[i:i + chunk_size])

    def reset(self):
        """Hardware reset the SSD1305."""
        lgpio.gpio_write(self.gpio, self.rst, 1)
        time.sleep(0.01)
        lgpio.gpio_write(self.gpio, self.rst, 0)
        time.sleep(0.01)
        lgpio.gpio_write(self.gpio, self.rst, 1)
        time.sleep(0.1)

    def init(self):
        """Initialize the SSD1305 display with the correct configuration."""
        self.reset()

        self.command(0xAE)        # Display OFF

        # Timing & driving
        self.command(0xD5, 0xF0)  # Set display clock divide ratio/frequency
                                  # High nibble=frequency, low nibble=divide ratio
        self.command(0xA8, 0x1F)  # Set multiplex ratio: 32-1 = 0x1F

        self.command(0xD3, 0x00)  # Set display offset: 0
        self.command(0x40)        # Set display start line: 0

        # Memory addressing
        self.command(0x20, 0x00)  # Set memory addressing mode: Horizontal

        # Segment/COM remapping for correct orientation
        self.command(0xA1)        # Segment remap: column 127 mapped to SEG0
        self.command(0xC8)        # COM scan direction: remapped (bottom to top)

        # COM pins hardware config for 128x32
        self.command(0xDA, 0x12)  # COM pins: alternative, no L/R remap

        # Contrast
        self.command(0x81, 0x7F)  # Set contrast: middle value

        # Area color mode (SSD1305 specific)
        self.command(0xD8, 0x05)  # Set area color mode: monochrome + low power

        # Precharge period
        self.command(0xD9, 0x62)  # Set pre-charge period: phase1=2, phase2=6

        # VCOMH deselect level
        self.command(0xDB, 0x30)  # ~0.83 x Vcc

        # Entire display follows RAM
        self.command(0xA4)        # Display follows RAM content
        self.command(0xA6)        # Normal display (not inverted)

        # Turn on
        self.command(0xAF)        # Display ON

    def display(self, image=None):
        """
        Write buffer (or Pillow Image) to the SSD1305 GDDRAM.

        If a Pillow Image is provided, it is converted to the page-format
        buffer before sending. The image should be mode '1' (1-bit pixels),
        sized (self.width x self.height).
        """
        if image is not None:
            self._image_to_buffer(image)

        # Set column address range (with offset for 132-wide GDDRAM)
        self.command(0x21, COLUMN_OFFSET, COLUMN_OFFSET + self.width - 1)
        # Set page address range
        self.command(0x22, 0, self.pages - 1)
        # Send the buffer
        self.data(self.buffer)

    def _image_to_buffer(self, image):
        """Convert a Pillow 1-bit Image to the SSD1305 page buffer format."""
        if image.mode != '1':
            image = image.convert('1')
        pixels = list(image.getdata())
        for page in range(self.pages):
            for x in range(self.width):
                byte = 0
                for bit in range(8):
                    y = page * 8 + bit
                    if y < self.height:
                        pixel_index = y * self.width + x
                        if pixels[pixel_index]:  # White pixel
                            byte |= (1 << bit)
                self.buffer[page * self.width + x] = byte

    def fill(self, value=0x00):
        """Fill the entire display buffer with a byte value."""
        self.buffer = [value] * (self.width * self.pages)

    def clear(self):
        """Clear the display (all pixels off)."""
        self.fill(0x00)
        self.display()

    def fill_screen(self):
        """Turn on all pixels."""
        self.fill(0xFF)
        self.display()

    def set_contrast(self, contrast):
        """Set display contrast (0-255)."""
        self.command(0x81, contrast & 0xFF)

    def invert(self, enable=True):
        """Invert the display."""
        self.command(0xA7 if enable else 0xA6)

    def display_on(self, on=True):
        """Turn display on or off."""
        self.command(0xAF if on else 0xAE)

    def cleanup(self):
        """Clear display and release resources."""
        try:
            self.clear()
            self.display_on(False)
        except Exception:
            pass
        try:
            self.spi.close()
        except Exception:
            pass
        try:
            lgpio.gpiochip_close(self.gpio)
        except Exception:
            pass
