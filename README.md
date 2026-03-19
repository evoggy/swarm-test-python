# Swarm Test Python

Test scripts for Crazyflie swarm operations using the [cflib2](https://github.com/bitcraze/crazyflie-lib-python-v2) Python bindings.

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- A Crazyradio dongle
- Crazyflie(s) running the [swarmkeeper](https://github.com/bitcraze/swarmkeeper) app firmware

## Installation

```bash
uv sync
```

This will install all dependencies including `cflib2` (built from Rust source, may take a minute).

## Scripts

### delayed_blink.py

Power cycles a Crazyflie (STM32 domain off/on) and then broadcasts a synchronized LED blink with a 5-second delay using the swarmkeeper P2P protocol. All Crazyflies on the same channel running the swarmkeeper app will blink white simultaneously.

```bash
uv run python delayed_blink.py <uri> [channel]
```

**Arguments:**

- `uri` - Crazyflie radio URI, e.g. `radio://0/80/2M/E7E7E7E7E7`
- `channel` - (optional) Radio channel to broadcast on. Defaults to the channel in the URI.

**Example:**

```bash
uv run python delayed_blink.py radio://0/80/2M/E7E7E7E7E7
```

**What it does:**

1. Powers off the STM32 domain (keeps nRF51 alive)
2. Waits 5 seconds
3. Powers on the STM32 domain
4. Waits 5 seconds
5. Broadcasts a delayed sync blink command over 5 seconds with decreasing countdown, so all receivers execute the blink at the same time
