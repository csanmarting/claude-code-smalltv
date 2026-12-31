# Claude Code on a GeekMagic SmallTV PRO

[Español](README.es.md)

A small desk display that shows what Claude Code is doing right now: model, effort level, context used, total tokens and estimated cost. It updates by itself when you change model or switch session.

<img src="docs/smalltv.jpg" width="360" alt="Yellow SmallTV PRO showing MYTHOS 5.2, ULTRACODE, 23 percent of the context used"> <img src="docs/screen.gif" width="240" alt="The animated screen for Ultracode">

- Works on the stock firmware. You don't open the device or flash anything.
- Everything stays on your local network. It only reads the session files Claude Code already keeps on your computer.
- Ultracode and max get an animated ring. The other effort levels change colour.

Tested on Windows 11 with Python 3.12 and a SmallTV PRO on firmware V3.3.76EN. macOS and Linux are not tested yet.

## What the screen shows

From top to bottom, in the photo above:

| On screen | What it means |
| --- | --- |
| `MYTHOS 5.2` | The Claude model that gave the last answer. |
| `ULTRACODE` | The effort level. Low is red, medium yellow, high orange, xhigh cyan, Ultracode and max purple or rainbow with the moving ring. |
| `234k/1.0M` | Tokens in the context now, out of the size of the window. |
| `23%` and the bar | How full the context is. Green below 60%, orange up to 85%, red from there. |
| `20.1M tok` | All the tokens of the session, counting what is read from the cache. |
| `US$ 15` | Estimated cost of the session at API list prices. |

It checks the session every 15 seconds and sends a new picture only when something changed. An upload takes several seconds. A model change shows up after Claude's next answer.

## What you need

- A GeekMagic **SmallTV PRO** ([official site](https://geekmagic.cc/products/smalltv-pro/), or [the listing where I bought mine](https://www.aliexpress.com/item/1005010250156249.html)). Other GeekMagic models are not tested.
- A 2.4 GHz WiFi network that your computer can also reach. The device does not support 5 GHz.
- Python 3.10 or newer, and Claude Code.

## 1. Connect the device to your WiFi

The first time, the device does not know your WiFi, so it creates its own. You join that one with your phone just to tell it which network to use.

1. Plug it into USB power. The cable only gives it power.
2. On your phone, open the WiFi settings and join the network called `SmallTV PRO`. It has no password. If the phone warns that it has no internet, stay connected.
3. In the phone's browser, type `192.168.4.1` in the address bar. That is always the device's address while you are on its own WiFi.
4. In **Network**, choose your home WiFi, type its password and tap **SAVE**.
5. The device restarts and `SmallTV PRO` disappears. Put your phone back on your home WiFi.

If the page does not load, turn off mobile data for a moment: the phone sends the request over the mobile network because this WiFi has no internet.

<img src="docs/wifi-1.png" width="300" alt="Network page of the device, with the list of WiFi networks"> <img src="docs/wifi-2.png" width="300" alt="WiFi chosen and password field ready">

If it remembers an old network and `SmallTV PRO` does not show up, cut the power twice while the boot bar is filling, then let it start the third time. If you can still open its page, **System > Factory Reset** also brings it back. Your uploaded pictures stay.

### Which address does it have now?

`192.168.4.1` only works on the device's own WiFi. On your home WiFi, your router gives it a different address, such as `192.168.1.50`. The device shows it on its screen while it starts. Write it down.

You don't have to look for it: Claude finds the device by itself. Only if it can't, tell it the address you saw.

## 2. Let Claude do the rest

Open Claude Code on your computer and paste this:

```
Set up my GeekMagic SmallTV PRO with https://github.com/csanmarting/claude-code-smalltv
It is already on my WiFi. Clone the repo, follow its CLAUDE.md and do everything:
find the device, set it up, add the hook and make it start with my computer.
```

Claude finds the device, sends the picture, leaves it on screen and keeps it running. It asks for your permission along the way, as usual. The WiFi step above is the only one you do yourself, because it needs your password.

That's all. The rest of this page is for doing it by hand or changing something.

## Do it by hand

### Install and check

```
git clone https://github.com/csanmarting/claude-code-smalltv
cd claude-code-smalltv
python -m pip install -r requirements.txt
python smalltv_claude.py --preview
```

`--preview` writes `preview.gif` without touching the device. If it looks right, set up the device:

```
python smalltv_claude.py --setup
```

This sends the picture, makes the device start in its picture app and restarts it. You don't have to choose anything on the device.

If it doesn't find the device, add its address: `python smalltv_claude.py --setup --ip 192.168.1.50`.

It looks for the device by asking each address of your local network. To skip that search, copy `config.example.json` to `config.json` and put the device address in `ip`. Do this on an office network.

### If you see something else on screen

`--setup` already does this. If the device shows Bitcoin, the weather or another picture, check it by hand. Open the device address in your browser:

1. In **System**, under **Auto Start APP**, choose `5.Picture`.
2. In **Picture**, turn on **Enable image auto display**, set **GIF loop count** to `999` and save.
3. In the same page, delete the other pictures and leave only `claude.gif`, or the device will rotate through all of them.

<img src="docs/picture.png" width="360" alt="Picture page with auto display on and the GIF loop count at 999">

### Keep it running

```
python smalltv_claude.py
```

On Windows, to start it with your session and without a window, create a shortcut in the `shell:startup` folder that runs `pythonw.exe` with the full path to `smalltv_claude.py`.

### Follow the session you are typing in (recommended)

Without this step it shows the session that wrote last. With several sessions open, add this hook to `~/.claude/settings.json`, using your own path. If you already have a `hooks` section, merge it.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          { "type": "command", "command": "python \"C:/path/to/claude-code-smalltv/hook.py\"", "timeout": 5 }
        ]
      }
    ]
  }
}
```

## If something goes wrong

Tell Claude what you see on the screen and ask it to fix it. This is what it will check:

| What you see | What to do |
| --- | --- |
| `SmallTV PRO` is not in the phone's WiFi list | Cut the power twice while the boot bar is filling and let it start the third time. |
| `192.168.4.1` does not load | Turn off mobile data and check that the phone is still on `SmallTV PRO`. |
| Your WiFi is not in the device's list | It only sees 2.4 GHz networks. Turn on that band in your router and tap **RESCAN**. |
| The device goes back to its own WiFi after **SAVE** | The password was probably mistyped. Do step 1 again. |
| `SmallTV not found` | The computer must be on the same network as the device. Turn off the VPN, avoid the guest network, or use `--ip`. |
| It shows Bitcoin, the weather or the clock | Run `python smalltv_claude.py --setup` again. |
| The picture is frozen | Check that `smalltv_claude.py` is running and read the last lines of `smalltv.log`, in the same folder. |
| It worked and stopped after you restarted the router | The address changed. Clear `ip` in `config.json`, or write the new one. |
| It shows a different session | Add the hook from the section above. |
| The cost says `US$ ?` | The model is not in `prices.json`. Add it with its official API price. |

## Remove it

1. Stop `smalltv_claude.py` and delete its shortcut from the startup folder.
2. Take the `hook.py` block out of `~/.claude/settings.json`.
3. In the device page, choose another app in **System** and delete `claude.gif` in **Picture**.
4. Delete the project folder. The device works as before, because its firmware was never changed.

## Settings

`config.json` is optional and git ignores it.

| Key | Default | What it does |
| --- | --- | --- |
| `ip` | empty | Device address. Empty means search the local network. |
| `image_name` | `claude.gif` | File name on the device. |
| `interval_seconds` | `15` | How often it reads the session. |
| `context_window` | `1000000` | Claude Code does not record the window size. Use `200000` if that is yours. |

## Good to know

- **Cost is an estimate** at API list prices, read on 2026-12-31 and kept in `prices.json`. On a subscription it is not what you pay. A model missing from the table shows `US$ ?`.
- **Subagents** keep their own files and are not counted.
- **Flash wear:** each upload writes to the device memory, so it only uploads when the picture changes.
- The session files are not a documented format. A Claude Code update can break the reading.

Not affiliated with GeekMagic or Anthropic. MIT license.
