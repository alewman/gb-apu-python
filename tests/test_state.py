# SPDX-License-Identifier: MIT
"""Save states: every board stream replayed with the APU saved half way, its state loaded into a
fresh APU, and the replay continued there must give every read, PCM read, digital output and
sample the uninterrupted replay gives (tests/test_board_streams.py's judge). Also: every
attribute of every part is either saved or named as the host's (``STATE``/``CONFIG``), a state
of another model or version is refused before anything changes, and the AGB row's wave banks
survive the trip."""

from __future__ import annotations

import copy
import hashlib

import pytest
from test_board_streams import STREAMS, load

from gb_apu_python import AGB, APU, CGB, DMG, MODELS, NR30, NR52, WAVE_RAM, Envelope


def replay_split(stream: dict) -> str | None:
    """As test_board_streams.replay, but the APU's state goes into a fresh APU (built and set up
    as the board's was), and the replay goes on with that one, before every register write and
    every 16th event: the moments a single save half way would rarely meet (a trigger's start-up
    delay, a sweep calculation in flight, the noise counter's glitches)."""
    model = MODELS[stream["header"]["model"]]
    apu = APU(model=model)
    apu.skip_boot()
    apu.capture = True
    events = stream["events"]
    samples = b""
    for i, event in enumerate(events):
        if i and (event[0] == "w" or i % 16 == 0):
            samples += apu.take_samples().tobytes()
            state = apu.save_state()
            apu = APU(model=model)
            apu.capture = True
            apu.load_state(copy.deepcopy(state))
        kind = event[0]
        if kind == "t":
            for _ in range(event[2]):
                apu.tick(event[1])
        elif kind == "w":
            apu.frame_clock_high = bool(event[3])
            apu.write(event[1], event[2])
        elif kind == "r":
            if apu.read(event[1]) != event[2]:
                return f"event {i}: read ${event[1]:04X}"
        elif kind == "p":
            if apu.pcm(event[1]) != event[2]:
                return f"event {i}: PCM{event[1]}"
        elif kind == "f":
            apu.frame_tick()
        elif kind == "s":
            apu.secondary_tick()
        elif kind == "c" and list(apu.digital()) != event[1:]:
            return f"event {i}: digital {apu.digital()}, want {tuple(event[1:])}"
    samples += apu.take_samples().tobytes()
    if hashlib.sha256(samples).hexdigest() != stream["header"]["samples_sha256"]:
        return "the samples differ"
    return None


@pytest.mark.skipif(not STREAMS, reason="no streams: run scripts/export_board_streams.py")
@pytest.mark.parametrize("path", STREAMS, ids=[p.name.removesuffix(".json.gz") for p in STREAMS])
def test_board_stream_saved_half_way(path):
    assert replay_split(load(path)) is None


def attributes(obj) -> set[str]:
    names = set(getattr(obj, "__dict__", {}))
    names |= {s for s in getattr(type(obj), "__slots__", ()) if hasattr(obj, s)}
    return names


@pytest.mark.parametrize("model", [DMG, CGB, AGB], ids=lambda m: m.name)
def test_every_attribute_saved_or_named(model):
    apu = APU(model=model)
    apu.write(NR52, 0x80)
    apu.write(0xFF14, 0x87)
    apu.write(0xFF23, 0x80)
    apu.frame_clock_high = True
    apu.run(10000)
    assert attributes(apu) <= set(APU.STATE) | set(APU.CONFIG)
    assert not set(APU.STATE) & set(APU.CONFIG)
    for part in (apu.ch1, apu.ch2, apu.ch3, apu.ch4):
        assert attributes(part) == set(part.STATE) | set(getattr(part, "CONFIG", ()))
    for env in (apu.ch1.env, apu.ch2.env, apu.ch4.env):
        assert attributes(env) == set(Envelope.STATE)
    if apu.agb_wave is not None:
        assert attributes(apu.agb_wave) == {"banks", "count", "second"}


def test_refused_before_anything_changes():
    apu = APU(model=AGB)
    apu.write(NR52, 0x80)
    state = apu.save_state()
    other = APU(model=CGB)
    before = other.save_state()
    with pytest.raises(ValueError):
        other.load_state(state)
    assert other.save_state() == before
    newer = dict(state, version=APU.STATE_VERSION + 1)
    fresh = APU(model=AGB)
    before = fresh.save_state()
    with pytest.raises(ValueError):
        fresh.load_state(newer)
    assert fresh.save_state() == before


@pytest.mark.parametrize("model", [DMG, CGB, AGB], ids=lambda m: m.name)
def test_odd_cycles_and_a_high_clock_survive(model):
    """What the board streams never do and a host may: ``run`` with an odd T count (the T it
    has not passed on yet, ``_held_t``; the GBA's board runs the APU in whatever count its clock
    gives) and the sequencer clock left high (``frame_clock_high``, read when NR52 powers on)."""
    apu = APU(model=model)
    apu.frame_clock_high = True
    apu.write(NR52, 0x80)
    apu.write(0xFF12, 0xF3)
    apu.write(0xFF14, 0x87)
    apu.run(1001)
    other = APU(model=model)
    other.load_state(apu.save_state())
    for b in (apu, other):
        b.write(NR52, 0x00)
        b.write(NR52, 0x80)  # powers on with the clock as saved
        b.write(0xFF12, 0xF3)
        b.write(0xFF14, 0x87)
    for _ in range(40):
        for b in (apu, other):
            b.run(333)
            b.frame_tick()
            b.secondary_tick()
        assert apu.save_state() == other.save_state()
        assert apu.digital() == other.digital()


def test_agb_wave_banks_round_trip():
    apu = APU(model=AGB)
    apu.write(NR52, 0x80)
    for bank in (0, 1):
        apu.write(NR30, 0x40 if bank == 0 else 0x00)  # the CPU reaches the bank not selected
        for i in range(16):
            apu.write(WAVE_RAM + i, (i * 17 + bank * 5) & 0xFF)
    apu.write(NR30, 0xE0)  # DAC on, 64 digits, bank 1 selected
    apu.write(0xFF1D, 0x00)
    apu.write(0xFF1E, 0x87)
    apu.run(5000)
    other = APU(model=AGB)
    other.load_state(apu.save_state())
    assert other.save_state() == apu.save_state()
    for _ in range(20):
        apu.run(333)
        other.run(333)
        assert apu.digital() == other.digital()
        assert apu.capture_state() == other.capture_state()
