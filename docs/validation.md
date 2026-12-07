# Validation

## What judges the APU

The hardware judges are test ROMs, run on gameboy-python (the APU needs a CPU to run them):

| Suite | Model | Result | Rerun (in gameboy-python) |
|---|---|---|---|
| blargg `dmg_sound` singles | DMG | 12 of 12 | `pytest tests/test_apu.py -k dmg_sound` |
| blargg `cgb_sound` singles | CGB | 12 of 12 | `pytest tests/test_apu.py -k cgb_sound` |
| SameSuite `apu/` (sample-accurate through PCM12/PCM34) | CGB E | the 63 that apply to a CGB E (of 70) | `scripts/cgb_suites.py same-suite` |
| Gambatte `_outaudio` ROMs | DMG | as gameboy-python lists them | `scripts/gambatte_audio.py` |

The blargg rows were rerun on 2026-11-12 with this repository at b8cab61 in place of the board's
pin (gameboy-python 36e14e1, PyPy): 24 of 24. SameSuite was last measured on the board itself.

## What this repository checks on its own

CI (PyPy) runs the board streams, the seam tests and ruff on every push to `main` and every pull
request; nothing in it needs a ROM.

- **Board streams** (`tests/test_board_streams.py`): `scripts/export_board_streams.py` records every
  call gameboy-python's board makes into the APU while it runs the 94 judge ROMs above (dmg_sound and
  cgb_sound singles on their models, all 70 of SameSuite apu/ on the CGB, passing or not), from the skip-boot hand-off. The
  replay must return every register and PCM read the board saw, the digital outputs after every
  sequencer step, and samples with the same SHA-256. The streams were recorded from gameboy-python
  3c8e378, before the extraction, so they hold the APU's behaviour as it was.
- **Seam tests** (`tests/test_apu.py`): the model rows, `run` against the per-M-cycle calls, the
  sequencer being the host's, the clock level at power-on, the outputs a mixing host reads, wave RAM,
  the snapshot.
- **The AGB row** has no hardware judge (docs/contract.md "The AGB row"): its rules are GBATEK's,
  each held by a seam test and a seeded fault. gba-python compares its whole sound output with
  NanoBoyAdvance's on commercial music, which hears the wave banks but not the shift register.
- **Seeded faults** (`scripts/mutation.py`): 31 mutants, one rule broken each (duty, noise divisors
  and taps, wave shift, nibble order and period, sequencer steps for length, sweep and envelope,
  NR52, length widths, the DMG/CGB power-off rules, the spent first step, wave start-up and
  corruption timing, DAC polarity, panning, PCM nibbles; for the AGB the bank the CPU reaches, the
  bank that plays, the 64-digit order, the bank switch after 32 digits, the shift register, the restart,
  the force bit and its level, the readable bits, the nibble order of a write; the odd T `run` holds); each
  must fail the tests. 30 of 30 were caught (2026-11-11; rerun at b8cab61 on 2026-11-12, PyPy, same).
  The AGB row's nine were replaced by ten when the row was rewritten clean-room (2026-11-25,
  `agb.py`); those ten and the four wave-channel faults beside them: 14 of 14 caught with a
  one-stream gate (the AGB rules are held by the seam tests; the board streams are DMG and CGB). The 7-bit noise width is heard by no judge ROM, so it has its own rule test
  (`test_noise_lfsr_periods`): without it that mutant went unseen.

## The extraction

gameboy-python's own APU results before (3c8e378, `apu/` in the board) and after (the board pinning
this repository), on CPython and PyPy, must be identical: the verdicts and, per ROM, the hashes of
the 44.1 kHz samples, of the digital outputs at every VBlank and of the last frame.

## Save states (2026-12-07)

`APU.save_state()` / `load_state()` (`37973e9`), for gba-python's board states: every attribute
of the APU and its parts is in `STATE` (saved) or `CONFIG` (the model row and the host's
settings), checked by `tests/test_state.py`; a state of another model or version is refused
before anything changes.

- **The judge**: every board stream replayed with the state handed to a fresh APU before every
  register write and every 16th event gives the same reads, PCM reads, digital outputs and sample
  hash as the uninterrupted replay: 94 of 94 (PyPy 7.3.20). `test_odd_cycles_and_a_high_clock_survive`
  (`ddc3d14`) adds what the streams never do: an odd T count to `run` and the sequencer clock left
  high. pytest at `ddc3d14`: 221 passed (218 at `37973e9` plus the 3 new).
- **Seeded faults** (`scripts/mutation.py --only-state`: each saved field left out of
  `load_state`): 61 of 70 caught at `37973e9` by the replays; `ddc3d14`'s test catches two more
  (`_held_t`, `frame_clock_high`, each checked by hand: 3 of 3 failing), so 63 of 70. Missed:
  `_old_frequency` (an equivalent fault: set at the start of an NRx4 write and read only within
  it) and six blind spots of the replays, moments a hand-over never met: `sweep_unshifted`,
  `Pulse.just_reloaded`, `Noise.counter_active`, `Noise.did_step_counter`,
  `Envelope.should_lock`, `Envelope.locked`. gb-apu-rust's rung 2 (`13cdff1`) compares both
  tiers' states field by field at 9,883 hand-overs and catches all but `calc_instant` of the
  70 there; between the two repositories every fault but the equivalent one is caught.
