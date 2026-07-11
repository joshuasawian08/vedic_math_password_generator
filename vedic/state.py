from __future__ import annotations

import secrets
import struct

state_size = 32
word_count = 4
word_size = 8

def generate_state()->bytes:
    return secrets.token_bytes(state_size)

def split_state(state: bytes)->tuple[int, int, int, int]:
    if len(state) != state_size:
        raise ValueError(
            f"State must contain exactly {state_size} bytes"
        )
    return struct.unpack(">4Q", state)

def merge_state(words: tuple[int, int, int, int])->bytes:
    if len(words) != word_count:
        raise ValueError(f"Expected {word_count} words")

    for word in words:
        if not 0 <= word <= 0xFFFFFFFFFFFFFFFF:
            raise ValueError(
                "Each word must fit inside 64 bits"
            )
    return  struct.pack("4Q", *words)

s = generate_state()