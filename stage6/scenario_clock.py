"""Read-only, one-shot host monotonic epoch for Lab 2 candidate services."""
import asyncio
import json
from pathlib import Path
import time


class ScenarioClock:
    def __init__(self, path, role):
        self.path = Path(path)
        self.role = role
        self.epoch_ns = None

    async def arm(self, timeout=60):
        deadline = time.monotonic() + timeout
        while self.epoch_ns is None:
            try:
                record = json.loads(self.path.read_text(encoding='utf-8'))
            except FileNotFoundError:
                if time.monotonic() >= deadline:
                    raise RuntimeError('Scenario epoch was not published')
                await asyncio.sleep(0.01)
                continue
            epoch = record.get('epoch_ns') if isinstance(record, dict) else None
            now = time.monotonic_ns()
            if (not isinstance(record, dict) or set(record) != {'version', 'epoch_ns'}
                    or record['version'] != 1 or type(epoch) is not int
                    or not now <= epoch <= now + 10_000_000_000):
                raise RuntimeError('Invalid or late scenario epoch')
            self.epoch_ns = epoch
            print(json.dumps(dict(event='scenario_clock_armed', role=self.role,
                                  epoch_ns=epoch, observed_ns=now)), flush=True)
        return self.epoch_ns / 1e9

    def elapsed_ms(self):
        if self.epoch_ns is None:
            return None
        return (time.monotonic_ns() - self.epoch_ns) // 1_000_000
