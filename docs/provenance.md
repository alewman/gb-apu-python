# Provenance

Audited 2026-11-13 (provenance audit, wave 1) against the family's licence rules
(emulator-lineage `docs/charter.md`, "Licences and provenance"). Method: every comment and
docstring in `src/`, the tests, scripts and docs; the whole git history (12 commits, including
the gameboy-python commits the APU was extracted with); gameboy-python's records of how the APU
was written (`docs/validation.md`, milestones 4 and 7, "Copyleft clean-up"); and
`provenance_check.py` (pcengine-python) run against **SameBoy's `Core/`** only, because SameBoy
is Expat-licensed and reading it is gameboy-python's documented practice:

    python3 -I pcengine-python/scripts/provenance_check.py --repo gb-apu-python \
        --reference gameboy-python/reference/src/SameBoy/Core

It reported `apu.c` (7 code runs, 2 tables): the NR43 clock-select glitch (our lines on
`old_bit`/`glitch_bit`/`new_bit` against `apu.c` around line 1388) and the read-mask table. No
GPL source (Gambatte, NanoBoyAdvance, mooneye-gb, giibiiadvance) and no MPL source (mGBA) was
opened for this audit.

Verdicts: **clean** (own work from facts or permissive sources, cited), **cite** (clean, but a
source must be named or a notice kept), **rewrite** (derived from code we may not take),
**unclear** (what would settle it is said).

## The code

| Piece | Where its behaviour came from | Source licence | Verdict |
| --- | --- | --- | --- |
| Register map, `READ_MASKS`, `DUTY`, `NOISE_DIVISORS`, NR52, PCM12/34 | Pan Docs `Audio_Registers.md` (the read masks match SameBoy's table too: they are the hardware's) | CC0 | clean |
| DMG channels: lengths and the extra length clock, the DMG sweep (`_trigger_sweep`, `_clock_sweep`, the negate-then-clear rule), the DMG noise LFSR, the wave channel, the frame sequencer steps | Pan Docs `Audio_details.md` / Obscure Behaviour, held by blargg `dmg_sound` 12/12 (hardware-verified) | CC0; blargg's ROMs run as tests | clean |
| `WAVE_TRIGGER_DELAY`, `WAVE_WINDOW`, `CORRUPT_LO/HI` | FITTED to blargg `dmg_sound` 09, 10, 12, and labelled so | (measurement) | clean |
| DMG wave-trigger corruption (`_trigger_wave_corruption`) | Pan Docs' description; the age window fitted | CC0 | clean |
| `HPF_CHARGE` and the high-pass | Pan Docs `Audio_details.md` (0.999958, quoted as a number) | CC0 | clean |
| The mixer (`_mix`, `_sample`) | own labelled fit (DAC mapping, NR50/NR51) | own | clean |
| `skip_boot` register values | Pan Docs `Power_Up_Sequence.md` table | CC0 | clean |
| CGB register differences (length counters on power-off, wave RAM while playing, no trigger corruption) | blargg `cgb_sound` 08-12 verdicts, Pan Docs | CC0 / tests | clean |
| `Envelope` (3-bit countdown, secondary-edge reload, lock) and its NRx2 "zombie" write glitches, DMG and CGB forms | **SameBoy `Core/apu.c`** (`GB_envelope_clock_t`, `_nrx2_glitch`, `nrx2_glitch`): same names (`should_lock`, `locked`), same structure, translated; measured by SameSuite | Expat (MIT) | **cite**: Expat notice now kept in the module header (added 2026-11-13) |
| Pulse channels in 2 MHz ticks (`lf_div`, `delay`, `suppressed`, `did_tick`, `just_reloaded`, the CGB D/E phantom step, the NRx4 frequency-change undo) | **SameBoy `apu.c`** (`GB_apu_run`, NRx4 write), translated; SameSuite 63/63 | Expat | **cite** (as above) |
| CGB sweep (`_sweep_calculation`, `_sweep_done`, `_sweep_restart`, `_write_nr10`, `_run_sweep`, `restart_hold`, `unshifted`) | **SameBoy `apu.c`**, translated | Expat | **cite** (as above) |
| CGB noise (14-bit counter, `_noise_start` alignment table, `background_active`, `_write_nr43` glitch) | **SameBoy `apu.c`**, translated (provenance_check code hit); only the deterministic variants kept | Expat | **cite** (as above) |
| `WAVE_POWER_ON` (16 bytes, "84 40 43 AA ...") | cites "Pan Docs; the board's skip-boot state", but **Pan Docs does not hold these bytes** (checked: not in `pandocs/src`, not in SameBoy's `Core/`), and nothing in gameboy-python's records names the source. It arrived in gameboy-python b696e68 (milestone 4, 2026-10-09) | unknown | **unclear**: settle by finding a hardware read-out (a DMG unit's power-on wave RAM, published in prose) or replace with a value from a permissive source; power-on wave RAM is per-unit noise, so any recorded unit's bytes would do |
| AGB row (`wave_banks`, `_shift_wave`, `_other_bank`, the 75 % force, `READ_MASKS_AGB`) | GBATEK "GBA Sound Channel 3" (prose, quoted in gba-python); followed where mGBA and NanoBoyAdvance differ | GBATEK: free to read (facts) | **unclear**: docs/contract.md describes mGBA's `src/gb/audio.c` (MPL-2.0) and NanoBoyAdvance's (GPL-3.0) behaviour in detail, so both sources were open during the work (commit 25a3891, 2026-11-11). The code follows GBATEK against both on the one point where they differ, and is a few lines of ring rotation, so nothing points to copying; but the rule is that GPL source is not open while writing the code it informs. Settle by a short clean-room rewrite of these four pieces from GBATEK alone, compared against the current code and the seam tests |
| `audible()` | the Gambatte test suite's `_outaudio0/1` file-name convention; gameboy-python's record says it is "my reading of Gambatte's audio criterion ... not the testrunner's code" | test ROMs GPL-2, run closed-box | **cite**: reword the docstring to cite the test suite's naming convention and the 76/87 verdicts it is held by, not "Gambatte's criterion" (gameboy-python had `testrunner.cpp` open in that period, see its "Copyleft clean-up"; the predicate is four lines of generic logic) |

## Tests, scripts, data

| Item | Verdict |
| --- | --- |
| `tests/test_apu.py`, `scripts/mutation.py`, `scripts/export_board_streams.py` | clean (own) |
| `tests/streams/*.json.gz`: the calls gameboy-python's board made into the APU while running blargg `dmg_sound`/`cgb_sound` (no licence file) and SameSuite `apu/` (X11). Register traffic, digital outputs and sample hashes, no ROM bytes | clean (an I/O trace of a closed-box run, not the ROMs' code); note blargg's tests carry no licence |

## History

Nothing from a GPL source appears in or was removed from this repository's history (searched
every commit for Gambatte, mGBA, NanoBoyAdvance, higan/bsnes, giibiiadvance, "copied",
"transcribed"). The only Gambatte mentions are the `audible()` docstring and the `_outaudio`
validation row. The SameBoy translation entered at gameboy-python 5b5e154 (2026-10-21) and is in
the public history without the Expat notice until 2026-11-13; the notice is now kept, which is
what Expat asks of current copies.

## Owed

- SPDX headers (family-wide pass): `src/gb_apu_python/__init__.py` should read
  `SPDX-License-Identifier: MIT` with the SameBoy Expat notice beside it (already there).
- The two **unclear** items above, and the `audible()` docstring rewording.
- The README "Credits" already names SameBoy; it could say "translated from SameBoy's `apu.c`
  (Expat)" rather than "SameBoy's model".
