# Setup guide for Claude

The user has a GeekMagic SmallTV PRO and wants it to show their Claude Code usage. Do the whole setup yourself, run the commands, and tell the user what you see at the end. Answer in the user's language.

## Before you start

The device must already be on the user's home WiFi. That step needs the WiFi password, so the user does it on their phone: section 1 of `README.md` (`README.es.md` in Spanish). Never ask for the password.

If the device is not on the WiFi yet, walk them through that section and wait.

## Steps

1. **Python.** Check for 3.10 or newer. Install the dependency: `python -m pip install -r requirements.txt`.
2. **Preview.** Run `python smalltv_claude.py --preview` and look at `preview.gif`. It must show the model, effort, context, tokens and cost.
3. **Find the device.** Run `python smalltv_claude.py --find`. It asks each address of the local network for `/v.json` and prints the address, the model and the firmware. It changes nothing.
   - Only `GeekMagic SmallTV-PRO` has been tested. If it is another model, tell the user before you go on, and let them decide.
   - On an office or shared network, don't search. Ask the user for the address the device shows on its screen while it starts, and use `--find --ip <address>`.
   - `SmallTV not found`: the computer and the device must be on the same network. A VPN, a guest network or a router that isolates WiFi clients also hides it. Ask the user for the address on the screen and try `--ip`.
4. **Save the address.** Copy `config.example.json` to `config.json` and put the address from step 3 in `ip`. If the router later gives the device another address, this value has to change. Set `context_window` to the window of the model the user works with: `1000000` or `200000`.
   - Compare the model in the preview with `prices.json`. If it is missing, the cost shows `US$ ?`: look up the official API price, show it to the user, and add it if they agree.
5. **Set it up.** Run `python smalltv_claude.py --setup`. It replaces `claude.gif` on the device, selects the picture app and restarts it. It takes about 30 seconds and ends with `ready`.
6. **Other pictures.** Read `http://<address>/filelist?dir=/image/`. If there are pictures besides `claude.gif`, the device rotates through them. Ask the user before you delete any.
7. **Follow the active session.** Add `hook.py` as a `UserPromptSubmit` hook in the user's `~/.claude/settings.json`, with the absolute path to this folder. Back up the file first, keep every hook that is already there, and check that the result is valid JSON. The exact block is in `README.md`, section "Follow the session you are typing in".
8. **Start it with the computer.** Start `smalltv_claude.py` in the background without a window, and make it start at login:
   - Windows: a shortcut in the `shell:startup` folder that runs `pythonw.exe` with the full path to `smalltv_claude.py`.
   - macOS: a LaunchAgent. Linux: a systemd user service. Neither has been tested with this project, so check that it runs.
   - Run only one copy at a time.
9. **Check.** `http://<address>/.sys/app.json` must say `"theme":"4"`, and the file list must include `claude.gif`. `smalltv.log` must have an `uploaded` line. You can't see the screen, so ask the user whether it shows their model.

## Device facts

- The device takes plain HTTP requests on port 80, with no password.
- `/set?theme=N` selects the app: 0 Bitcoin, 1 CoinGecko, 2 Stocks, 3 Weather, 4 Picture, 5 Monitor, 6 Clock, 7 Ideas.
- `/set?reboot=1` restarts it. `/set?reset=1` erases its settings, WiFi included: never use it unless the user asks.
- Don't update the firmware. This was tested on V3.3.76EN.
- Each upload writes to flash. Don't upload in a loop.
