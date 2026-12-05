#!/usr/bin/env python3
import argparse
import asyncio
import json
import time
import uuid

from scenario_clock import ScenarioClock

MAX_LINE = 65536


def emit(obj):
    print(json.dumps(obj, separators=(",", ":")), flush=True)


class Driver:
    def __init__(self, config, clock=None):
        self.config = config
        self.router_host = config["router"]["host"]
        self.router_port = int(config["router"]["port"])
        self.nodes = list(config["nodes"])
        self.timeout = int(config.get("request_timeout_ms", 900)) / 1000.0
        if self.timeout <= 0:
            raise ValueError("request_timeout_ms must be positive")
        self.pending = {}
        self.leader_hint = None
        self.started = time.monotonic()
        self.clock = clock

    async def send(self, message):
        writer = None
        try:
            _, writer = await asyncio.open_connection(self.router_host, self.router_port)
            writer.write((json.dumps(message, separators=(",", ":")) + "\n").encode("utf-8"))
            await writer.drain()
            return True
        except OSError:
            return False
        finally:
            if writer is not None:
                writer.close()

    async def handle_conn(self, reader, writer):
        try:
            while True:
                line = await reader.readline()
                if not line or len(line) > MAX_LINE:
                    break
                try:
                    msg = json.loads(line.decode("utf-8"))
                except Exception:
                    continue
                self.receive(msg)
        finally:
            writer.close()
            await writer.wait_closed()

    def receive(self, msg):
        # Correlate each acknowledgement to a specific wire request. The
        # logical request_id remains stable across retries; message IDs do not.
        if not isinstance(msg, dict) or not isinstance(msg.get("payload"), dict):
            return
        payload = msg["payload"]
        reply = payload.get("in_reply_to")
        if not isinstance(reply, str) or reply not in self.pending:
            return
        fut, destination, expected_types, request_id = self.pending[reply]
        if (msg.get("version") != 1 or msg.get("type") not in expected_types
                or msg.get("source") != destination or msg.get("destination") != "client"
                or (request_id is not None and payload.get("request_id") != request_id)):
            return
        if not fut.done():
            fut.set_result(msg)

    async def request(self, destination, message_type, payload, timeout=None):
        budget = self.timeout if timeout is None else min(timeout, self.timeout)
        if budget <= 0:
            return None
        mid = f"client-{uuid.uuid4().hex[:12]}"
        fut = asyncio.get_running_loop().create_future()
        # Lab 2 documents client_response; the historical reference also uses
        # client_command_response. Keep the original wire message for evidence.
        expected_types = {"client_command": ("client_response", "client_command_response"),
                          "status_request": ("status_response",)}[message_type]
        self.pending[mid] = (fut, destination, expected_types, payload.get("request_id"))
        msg = {
            "version": 1,
            "type": message_type,
            "message_id": mid,
            "source": "client",
            "destination": destination,
            "payload": payload,
        }

        async def exchange():
            if await self.send(msg):
                return await fut
            return None

        try:
            # Includes connection/write time, not just response wait.
            return await asyncio.wait_for(exchange(), timeout=budget)
        except asyncio.TimeoutError:
            return None
        finally:
            self.pending.pop(mid, None)
            if not fut.done():
                fut.cancel()

    async def command(self, action, deadline=None):
        command = action["command"]
        request_id = action.get("request_id", f"req-{uuid.uuid4().hex[:8]}")
        # Bound the whole operation, including unavailable peers. A retry
        # never changes the logical command or extends the scenario schedule.
        limit = time.monotonic() + max(3.0, 3 * self.timeout)
        if deadline is not None:
            limit = min(limit, deadline)
        target = action.get("target", "auto")
        attempts = 0
        while time.monotonic() < limit:
            remaining = list(self.nodes)
            while remaining:
                budget = limit - time.monotonic()
                if budget <= 0:
                    break
                # Recompute priority after every redirect. A peer is tried at
                # most once per round, even with cyclic or stale hints.
                node = next((n for n in (self.leader_hint, target) if n in remaining), remaining[0])
                remaining.remove(node)
                attempts += 1
                response = await self.request(
                    node, "client_command", {"request_id": request_id, "command": command},
                    timeout=budget,
                )
                if response is None:
                    continue
                payload = response["payload"]
                emit({"event": "client_observation", "kind": "command", "target": node, "response": response})
                hint = payload.get("leader_id")
                if isinstance(hint, str) and hint in self.nodes:
                    self.leader_hint = hint
                if payload.get("status") == "ok":
                    self.leader_hint = response["source"]
                    return True
            # Avoid hammering a cluster undergoing an election. Do not sleep
            # beyond the deadline or spin on an immediate not_leader reply.
            delay = min(0.10, limit - time.monotonic())
            if delay > 0:
                await asyncio.sleep(delay)
        emit({"event": "client_timeout", "kind": "command", "request_id": request_id,
              "attempts": attempts})
        return False

    async def status(self, action):
        target = action.get("target", "all")
        targets = self.nodes if target == "all" else [target]
        for node in targets:
            response = await self.request(node, "status_request", {})
            if response is None:
                emit({"event": "client_timeout", "kind": "status", "target": node})
            else:
                emit({"event": "client_observation", "kind": "status", "target": node, "response": response})

    async def run_actions(self):
        actions = sorted(self.config.get("actions", []), key=lambda a: int(a.get("at_ms", 0)))
        for index, action in enumerate(actions):
            at = int(action.get("at_ms", 0)) / 1000.0
            delay = at - (time.monotonic() - self.started)
            if delay > 0:
                await asyncio.sleep(delay)
            if self.clock is not None:
                # asyncio timers may wake fractionally early. Do not dispatch
                # before the scheduled millisecond on the shared clock.
                while self.clock.elapsed_ms() < int(action.get("at_ms", 0)):
                    await asyncio.sleep(0.001)
                emit(dict(event="scenario_client_action", action_index=index,
                          scheduled_ms=int(action.get("at_ms", 0)),
                          elapsed_ms=self.clock.elapsed_ms()))
            if action["type"] == "command":
                deadline = (self.started + int(actions[index + 1].get("at_ms", 0)) / 1000.0
                            if index + 1 < len(actions) else None)
                await self.command(action, deadline=deadline)
            elif action["type"] == "status":
                await self.status(action)


async def async_main(path, clock_path=None):
    with open(path, "r", encoding="utf-8") as f:
        config = json.load(f)
    clock = ScenarioClock(clock_path, "client") if clock_path else None
    driver = Driver(config, clock)
    server = await asyncio.start_server(
        driver.handle_conn,
        config["listen"]["host"],
        int(config["listen"]["port"]),
        limit=MAX_LINE + 1,
    )
    async with server:
        if clock is not None:
            driver.started = await clock.arm()
        await driver.run_actions()
        await asyncio.sleep(0.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--scenario-clock")
    args = ap.parse_args()
    asyncio.run(async_main(args.config, args.scenario_clock))


if __name__ == "__main__":
    main()
