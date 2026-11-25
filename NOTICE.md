<!-- SPDX-License-Identifier: MIT -->
# Notices

gb-apu-python is MIT (see `LICENSE`). It holds code translated from elsewhere, kept under its
own notice, and records facts read in other sources, credited here. The full account is
[docs/provenance.md](docs/provenance.md).

## Taken, with its notice

**SameBoy** (Lior Halphon, https://github.com/LIJI32/SameBoy, `Core/apu.c` as checked out at
`c458e7c`): the CGB-family timing in `src/gb_apu_python/__init__.py` (the `Envelope` class and
its NRx2 write glitches, the pulse channels in 2 MHz ticks with `lf_div`, the CGB sweep
calculation, the CGB noise counter and the NR43 clock-select glitch) is translated from it.
SameBoy is under the Expat licence; its notice, also kept at the top of that file:

    Copyright (c) 2015-2026 Lior Halphon

    Permission is hereby granted, free of charge, to any person obtaining a copy of this software
    and associated documentation files (the "Software"), to deal in the Software without
    restriction, including without limitation the rights to use, copy, modify, merge, publish,
    distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
    Software is furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all copies or
    substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
    INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
    PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR
    ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
    ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.

## Facts read, credited

- **Pan Docs** (gbdev, CC0): the register map, the read masks, the channels' rules, the high-pass
  constant, the skip-boot register values.
- **blargg**'s `dmg_sound` and `cgb_sound` test ROMs, **LIJI**'s SameSuite (X11) APU ROMs and the
  Gambatte test suite's `_outaudio` ROMs: run as judges through gameboy-python; their register
  traffic is recorded in `tests/streams/`, no ROM bytes.
- **GBATEK** (Martin Korth), "GBA Sound Channel 3": the AGB row's rules.
