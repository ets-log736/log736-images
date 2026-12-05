import asyncio
import contextlib
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch, AsyncMock

from fault_router import Router
from raft_client import Driver
from scenario_clock import ScenarioClock


class ClockTests(unittest.IsolatedAsyncioTestCase):
    async def test_both_services_arm_same_atomic_epoch(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
            path = Path(d) / 'start.json'
            clocks = [ScenarioClock(path, role) for role in ('router', 'client')]
            tasks = [asyncio.create_task(c.arm()) for c in clocks]
            await asyncio.sleep(.02)
            self.assertTrue(all(not t.done() for t in tasks))
            epoch = time.monotonic_ns() + 1_000_000_000
            pending = path.with_suffix('.tmp')
            pending.write_text(json.dumps(dict(version=1, epoch_ns=epoch)))
            pending.rename(path)
            self.assertEqual(await asyncio.gather(*tasks), [epoch/1e9]*2)
            self.assertTrue(all(c.elapsed_ms() < 0 for c in clocks))
            self.assertEqual({json.loads(l)['epoch_ns'] for l in out.getvalue().splitlines()}, {epoch})

    async def test_missing_or_late_epoch_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'start.json'
            with self.assertRaisesRegex(RuntimeError, 'not published'):
                await ScenarioClock(p, 'client').arm(timeout=0)
            p.write_text(json.dumps(dict(version=1, epoch_ns=time.monotonic_ns()-1)))
            with self.assertRaisesRegex(RuntimeError, 'late'):
                await ScenarioClock(p, 'client').arm()

    async def test_faults_inactive_before_epoch_even_without_window(self):
        c = ScenarioClock('/not-used', 'router')
        r = Router({'nodes':{}, 'rules':[]}, 1, c)
        rule = {'type':'unavailable', 'from':'node-1', 'window':{'start_ms':2200,'duration_ms':4500}}
        permanent = {'type':'unavailable'}
        msg = {'source':'node-1'}
        self.assertFalse(r.active(permanent, msg))
        c.epoch_ns = 10_000_000_000
        for ms, expected in [(-1,False),(0,False),(2199,False),(2200,True),(6699,True),(6700,False)]:
            with patch('scenario_clock.time.monotonic_ns', return_value=c.epoch_ns + ms*1_000_000):
                self.assertEqual(r.active(rule,msg),expected)
                self.assertEqual(r.active(permanent,msg),ms>=0)

    async def test_legacy_router_window_unchanged(self):
        r = Router({'nodes':{}}, 1)
        with patch.object(r,'elapsed_ms',return_value=100):
            self.assertTrue(r.active({'window':{'start_ms':100,'duration_ms':5}},{}))
            self.assertTrue(r.active({},{}))

    async def test_client_dispatches_after_shared_epoch(self):
        c = ScenarioClock('/not-used','client'); c.epoch_ns=time.monotonic_ns()+30_000_000
        d = Driver({'router':{'host':'router','port':7600},'nodes':['n'],
                    'actions':[{'at_ms':10,'type':'status'}]},c)
        d.started=c.epoch_ns/1e9
        d.status=AsyncMock()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            await d.run_actions()
        d.status.assert_awaited_once()
        record=json.loads(out.getvalue()); self.assertEqual(record['scheduled_ms'],10)
        self.assertGreaterEqual(record['elapsed_ms'],10)
