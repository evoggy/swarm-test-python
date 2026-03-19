"""
Power cycle a Crazyflie and broadcast a delayed synchronized LED blink
using the swarmkeeper app protocol.

Usage:
    python delayed_blink.py <uri> [channel]

    uri     - Crazyflie URI, e.g. radio://0/80/2M/E7E7E7E7E7
    channel - Radio channel to broadcast on (default: parsed from URI)
"""

import asyncio
import re
import struct
import sys
import time

from cflib2 import Crazyflie, LinkContext


BROADCAST_ADDR = [0xFF, 0xE7, 0xE7, 0xE7, 0xE7]

# P2P packet header
P2P_MARKER = 0xF3
P2P_PORT_0 = 0x80  # 0x80 | port (port=0)

# Swarmkeeper protocol
CMD_SYNC_EXECUTE = 0x01
FUNC_WHITE_BLINK = 0x00

TOTAL_DELAY_MS = 5000
BROADCAST_INTERVAL_MS = 100


def parse_radio_uri(uri: str) -> tuple[int, int]:
    """Parse radio://N/CH/... and return (radio_nth, channel)."""
    m = re.match(r"radio://(\d+)/(\d+)/", uri)
    if not m:
        raise ValueError(f"Cannot parse radio URI: {uri}")
    return int(m.group(1)), int(m.group(2))


def build_p2p_sync_execute(function_index: int, delay_ms: int) -> list[int]:
    """Build a P2P packet for the swarmkeeper CMD_SYNC_EXECUTE command."""
    delay_le = struct.pack("<H", delay_ms)
    return [
        P2P_MARKER,
        P2P_PORT_0,
        CMD_SYNC_EXECUTE,
        function_index,
        delay_le[0],
        delay_le[1],
    ]


async def main():
    if len(sys.argv) < 2:
        print(__doc__.strip())
        sys.exit(1)

    uri = sys.argv[1]
    radio_nth, channel = parse_radio_uri(uri)

    if len(sys.argv) >= 3:
        channel = int(sys.argv[2])

    context = LinkContext()

    # Power off STM32 domain
    print(f"Powering off STM32 domain ({uri}) ...")
    await Crazyflie.power_off_stm32_domain(context, uri)

    print("Waiting 5 seconds ...")
    await asyncio.sleep(5)

    # Power on STM32 domain
    print(f"Powering on STM32 domain ({uri}) ...")
    await Crazyflie.power_on_stm32_domain(context, uri)

    print("Waiting 5 seconds ...")
    await asyncio.sleep(5)

    # Broadcast delayed sync blink (5s countdown with repeated broadcasts)
    print(f"Broadcasting delayed sync blink on radio {radio_nth}, channel {channel} ...")
    start = time.monotonic()
    while True:
        elapsed_ms = int((time.monotonic() - start) * 1000)
        remaining_ms = TOTAL_DELAY_MS - elapsed_ms
        if remaining_ms <= 0:
            break

        packet = build_p2p_sync_execute(FUNC_WHITE_BLINK, remaining_ms)
        await context.send_radio_broadcast(radio_nth, channel, BROADCAST_ADDR, packet)

        await asyncio.sleep(BROADCAST_INTERVAL_MS / 1000)

    print("Done.")


asyncio.run(main())
