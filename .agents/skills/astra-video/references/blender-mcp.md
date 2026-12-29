# Live Blender inspection

For a saved scene, use [preflight](geometry.md#compare-a-revision) first. It works offline and needs no live connection. For changes to an open working copy, this optional connector uses [Blender Lab MCP](https://www.blender.org/lab/mcp-server/). It gives an assistant a way to inspect the scene between edits. Keep the final construction steps in a reproducible script.

**Trust boundary.** The full upstream server can run Python with your account's permissions. Its add-on listens on a local socket. Any process able to reach it can potentially run code. Use only a trusted machine, client and scene, keep the port on loopback and close the session after use. Never forward the port or expose it on a shared network. Separate preferences and disabled file auto-execution do not sandbox requests. Do not start a live session for an ordinary brief, price check or plan.

## Install and diagnose

Use Python 3.11+, Git and Blender 5.1+ for this route. Use `py -3` on Windows. Set `BLENDER` to the executable if discovery fails. In another workspace, replace `python3 astra.py` with `python3 -IB "<path-to-astra-video>/scripts"`.

```sh
python3 astra.py bridge setup
python3 astra.py bridge doctor
python3 astra.py bridge doctor --deep
```

- `setup` downloads [Blender Lab v1.0.3](https://projects.blender.org/lab/blender_mcp/src/tag/v1.0.3), checks commit `2cea8d566dde07fbac28a61d698909d69724e853` and installs the server in a separate Python environment. The upstream revision is pinned. Python dependencies are resolved at install time. Use `--reinstall` for a fresh environment. The old one stays available on disk.
- Files live under `~/.local/share/dipperpol/astra-video/blender-mcp/` or `ASTRA_VIDEO_HOME` plus `blender-mcp/`. The installer leaves normal Blender add-ons and agent settings alone.
- `doctor` negotiates the local MCP protocol and checks the available inspection tools. `--deep` starts a temporary factory session of Blender in background mode, reads the factory scene and cube dimensions, then stops the process and checks that its port closed. No personal file or render is involved. Both live modes use Blender's online flag for the local socket in that process.

## Open a trusted working copy

Start a dedicated Blender instance from the first terminal. Omit `--blend` for factory startup. Use a fresh port if the default 9876 is occupied. Supply the same port everywhere.

```sh
python3 astra.py bridge open --blend work/rail/take-03.blend --port 9876
```

In a second terminal, check the scene and object names before any change. These commands ask only for metadata. Output can include private object or file names. Keep it local.

```sh
python3 astra.py bridge inspect --port 9876
python3 astra.py bridge inspect --port 9876 --object WheelTread
```

To connect a trusted MCP client, choose its **stdio** transport. Set its program to the absolute path of Python 3.11+ and pass the arguments below as separate values. Replace the script path with the installed skill directory followed by `/scripts`. The client starts this command. No client is configured automatically.

```json
["-IB", "/absolute/path/to/astra-video/scripts", "bridge", "serve", "--port", "9876"]
```

Use only the requested tools. For an inspection, limit calls to `get_objects_summary` and `get_object_detail_summary`. For an authorized edit, save a new revision, verify the intended scene, make one change and recheck the affected object. If a call times out, inspect existing objects, names, data blocks and the last saved revision before retrying. An import can finish after the client gives up.

**Shutdown** — save any permitted changes to a new working file outside temporary folders. Disconnect the client and close the dedicated Blender window. This stops its listener. The client and Blender are separate processes. Ending the client alone leaves Blender running. If the connection is unavailable, check the port and scene and use the offline file reader when it answers the question.
