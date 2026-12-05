"""Candidate client regressions; no containers or network required."""
import asyncio
import contextlib
import io
import json
import time
import unittest
from unittest.mock import AsyncMock

from raft_client import Driver


def driver():
    return Driver({'router': {'host': 'router', 'port': 7600},
                   'nodes': ['node-1', 'node-2', 'node-3'], 'request_timeout_ms': 50})


def reply(msg, status='ok', **fields):
    return {'version': 1, 'type': 'client_command_response', 'source': msg['destination'],
            'destination': 'client', 'payload': {'in_reply_to': msg['message_id'],
                'request_id': msg['payload']['request_id'], 'status': status, **fields}}


class ClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_retries_same_logical_request_beyond_two_sweeps(self):
        d = driver(); seen = []
        async def send(msg):
            seen.append(msg)
            d.receive(reply(msg, 'ok' if len(seen) == 7 else 'not_leader', leader_id='node-1'))
            return True
        d.send = send
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(await asyncio.wait_for(d.command({'request_id': 'p3', 'command': {'op': 'MULT', 'value': 2}}), 2))
        self.assertEqual(len(seen), 7)
        self.assertEqual({m['payload']['request_id'] for m in seen}, {'p3'})
        self.assertEqual(len({m['message_id'] for m in seen}), 7)
        self.assertEqual({json.dumps(m['payload']['command']) for m in seen}, {'{"op": "MULT", "value": 2}'})
        self.assertEqual(d.pending, {})

    async def test_redirect_reorders_current_round(self):
        d = driver(); visited = []
        async def send(msg):
            visited.append(msg['destination'])
            d.receive(reply(msg, 'ok' if len(visited) == 2 else 'not_leader', leader_id='node-3'))
            return True
        d.send = send
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(await d.command({'request_id': 'r', 'command': {'op':'ADD','value':1}}))
        self.assertEqual(visited, ['node-1', 'node-3'])

    async def test_wrong_source_type_request_and_late_reply_not_accepted(self):
        d = driver(); seen = []
        async def send(msg):
            seen.append(msg)
            valid = reply(msg)
            for bad in (dict(valid, source='node-2'), dict(valid, type='status_response'),
                        dict(valid, payload=dict(valid['payload'], request_id='other'))):
                d.receive(bad)
                self.assertFalse(d.pending[msg['message_id']][0].done())
            d.receive(valid)
            return True
        d.send = send
        result = await d.request('node-1', 'client_command', {'request_id':'r','command':{'op':'ADD','value':1}})
        self.assertEqual(result['payload']['status'], 'ok')
        d.receive(reply(seen[0]))
        self.assertEqual(d.pending, {})

    async def test_documented_command_response_is_preserved(self):
        for wire_type in ('client_response', 'client_command_response'):
            with self.subTest(wire_type=wire_type):
                d = driver()
                async def send(msg):
                    valid = dict(reply(msg, result=17, log_index=1, term=1), type=wire_type)
                    for bad in (dict(valid, source='node-2'), dict(valid, destination='node-2'),
                                dict(valid, version=2), dict(valid, type='status_response'),
                                dict(valid, type=['client_response']),
                                dict(valid, payload=dict(valid['payload'], request_id='other')),
                                dict(valid, payload=dict(valid['payload'], in_reply_to='stale'))):
                        d.receive(bad)
                        self.assertFalse(d.pending[msg['message_id']][0].done())
                    d.receive(valid)
                    return True
                d.send = send
                with contextlib.redirect_stdout(io.StringIO()) as captured:
                    self.assertTrue(await d.command({'request_id':'r1', 'command':{'op':'SET','value':17}}))
                observation = json.loads(captured.getvalue())
                self.assertEqual(observation['response']['type'], wire_type)
                self.assertEqual(observation['response']['payload']['result'], 17)
                self.assertEqual(d.pending, {})

    async def test_command_response_types_cannot_satisfy_status_request(self):
        d = driver()
        async def send(msg):
            valid = {'version':1, 'type':'status_response', 'source':msg['destination'],
                     'destination':'client', 'payload':{'in_reply_to':msg['message_id'], 'role':'leader'}}
            for wire_type in ('client_response', 'client_command_response'):
                d.receive(dict(valid, type=wire_type))
                self.assertFalse(d.pending[msg['message_id']][0].done())
            d.receive(valid)
            return True
        d.send = send
        result = await d.request('node-1', 'status_request', {})
        self.assertEqual(result['type'], 'status_response')

    async def test_timeout_includes_send_and_clears_pending(self):
        d = driver()
        async def send(msg):
            await asyncio.Event().wait()
        d.send = send
        self.assertIsNone(await asyncio.wait_for(d.request('node-1', 'status_request', {}), 1))
        self.assertEqual(d.pending, {})

    async def test_already_expired_deadline_emits_failure_without_send(self):
        d = driver(); d.send = AsyncMock()
        with contextlib.redirect_stdout(io.StringIO()) as captured:
            self.assertFalse(await d.command({'request_id':'r','command':{'op':'ADD','value':1}}, time.monotonic()-1))
        d.send.assert_not_called()
        self.assertEqual(json.loads(captured.getvalue())['event'], 'client_timeout')

    async def test_schedule_passes_next_action_deadline(self):
        d = driver(); d.started = time.monotonic()-10
        d.config['actions'] = [{'type':'command','at_ms':0,'request_id':'r','command':{'op':'SET','value':1}},
                               {'type':'status','at_ms':900,'target':'all'}]
        d.command = AsyncMock(return_value=False); d.status = AsyncMock()
        await d.run_actions()
        self.assertAlmostEqual(d.command.call_args.kwargs['deadline'], d.started+.9)
        d.status.assert_awaited_once()


if __name__ == '__main__':
    unittest.main()
