# ARHistory

Enigma2 plugin: keeps your last zapped channels (5 to 50, default 20) across restarts and shows the History Zap list with a progress bar, a satellite column, the event title and a two-line description. Yellow opens the standard Event information page for the selected channel's current event.

Current version: 1.2.16 (ipk: `enigma2-plugin-extensions-arhistory_1.2.16_all.ipk`)

Layout in 1.2.0: five columns on the History Zap page (logo | channel and time | satellite position | program | minutes left over total minutes) and a detail panel on the right with the channel, the program, the time, a short description, a progress ring with the minutes left and the satellite position. Long text is shortened with `...` so it stays inside its column. No posters, no other plugin needed.

New in 1.2.1: the History Zap page always uses this layout, whatever skin is active (a skin screen can no longer replace it), and ARHistory now also appears in the plugin list and the extensions list, so the image's own button setup can put it on any key.

New in 1.2.2: the built-in layout no longer asks the page for a skin source it does not have (that could leave the screen undrawn and the GUI frozen when the page was opened from the plugin list or an assigned key). Before using its layout the plugin now checks every widget and source it names against the screen and keeps the image's own screen when one is missing, and a failure only gets logged instead of opening a second screen.

New in 1.2.3: when the History Zap page fails to open, the plugin now puts the screen and its keys back (enigma2 leaves the keys dead otherwise), writes the full error to /tmp/arhistory.log, and checks the built-in list layout before using it, keeping the image's own screen when the check fails.

New in 1.2.4: fixes the page not opening at all. The built-in layout is now given its own screen name ("ARHistoryBuiltin", defined by no skin). Earlier versions gave the page an empty list of screen names, which makes enigma2 raise an error while reading the skin (UnboundLocalError in readSkin), so the page never appeared.

New in 1.2.5: look only. The page and the detail panel are fully solid (the live picture no longer shows through), program titles are centred in their column, and the progress ring is larger with smaller text so "minutes left" and the caption keep a clear gap from the ring edge.

New in 1.2.6: fixes the detail panel still letting the live picture through (the panel list cleared its selected row with a transparent colour, so the picture showed inside the panel), gives the selected row a translucent blue glass bar (a deep blue tint at about 70% opacity, softer at the left, a pale line along its top edge, sharp corners), so the picture behind still shows through it, and fits the ring text inside the ring: the minutes number is smaller and both lines keep a clear gap from the ring edge (about 19 px at the top and 15 px at the sides, measured on the ring inner circle).

New in 1.2.7: fixes the History Zap page opening with the header only (the list, the detail panel and the buttons were not built): the selection colour of the list was passed in the wrong place in the generated screen, so the list position and size were unreadable, and the row colours were written as text instead of numbers. The update check now runs on every open of the page (still one check at a time) instead of at most once per 10 minutes. With the ARBH skin the settings page shows the developer name in its header.

New in 1.2.8: the Settings page is drawn by the plugin itself, so ARHistory no longer depends on the ARBH skin or on any other plugin. It has the same header as the History Zap page (with the developer name at the header right), 84 px rows and round colour-key markers; the marker and its label are centred inside each button on both pages.

New in 1.2.9: fixes the crash when the History Zap page opened. A ServiceReference from the image's own list ended up in a place where the screen expects text or a picture, which raised a TypeError and left the list without its picons and most of its text. The plugin no longer rearranges the image's rows: it finds the service reference itself, keeps the image's own fields where they are and appends its own values after them. Both screens now have a solid background, so live video no longer shows around the panel.

New in 1.2.10: the plugin works with every image. It builds its own rows from the service reference instead of reading the image's row by position, so the History Zap page no longer depends on how the image orders its fields. Any unknown layout or error falls back to the image's own screen instead of crashing. The satellite position is read from the channel data. The list and the detail panel keep their dividers and a solid background, and the live video is dimmed only outside the frame. The key buttons use a fixed slot for the coloured dot. The log is written to /tmp/arhistory.log, or /tmp/arhistory-update.log if that fails.

New in 1.2.11: fixes the crash on the History Zap page. A channel without a picon left an empty text where enigma2 expects a picture or nothing. enigma2 then failed to draw the row and left an error that crashed the screen a moment later. Every picture slot now holds a loaded picture or nothing, and the plugin checks each row again before the list gets it.

New in 1.2.12: fixes the crash and the video showing through the History Zap list. The row template used a colour that enigma2 reads as a pointer to the first value of the row, so every redraw raised an error. The list and the detail panel are no longer marked transparent, so they paint their own solid background.

New in 1.2.13: the plugin no longer depends on the image. It keeps its own zap history (it listens to the service start event and writes the same small file as before) and has its own History Zap page. Nothing of the image is patched: the image's History key opens the image's own screen again, and ARHistory opens only from its own entry (the plugins list, or a key you assign to it in the button setup). A zap from the page goes through the core player after the parental pin check. If the page cannot be built, that one opening shows the image's own History Zap screen. Picons are found in the usual picon folders by reference or by name. Entries recorded by earlier versions are kept.

New in 1.2.14: look and spacing only. The selected row is a solid blue bar with a light blue frame, drawn inside the row with a margin, so the live picture no longer shows above or below it. Even outer margins on the whole page (header, list, detail panel, buttons), more room around the picons, the detail panel text and the ring, and the name and time lines are centred in each row. The key buttons have a fixed layout with the colour dot and the label centred. The version badge is a wider pill on the right of the header, next to the clock. The Settings page uses the same header and margins.

New in 1.2.15: the History Zap page and the Settings page use a black glass look: a dark gradient selection bar with the light blue frame, darker opaque backgrounds, and a thin grey frame around the detail panel and the settings list. The update check runs again when the History Zap page opens (it had been dropped from the page code in 1.2.13). The update message now lists what is new in that version, read from "- " lines after the md5 line of the version file (up to 6 lines); older version files without those lines still work.

New in 1.2.16: look only. The Settings page has its dark glass panel back, sized to its rows (no empty block under them) and centred on the screen. In the detail panel the programme title and time are centred between their two dividers, and the description is centred in its own band with a wider text area.

## Keys on the History Zap page
- Red: Exit
- Green: ARHistory settings
- Yellow: EPG (event information)

## Install
Both ways need the ipk file from the root of this repository (branch `main`).

By Telnet:

    wget -O /tmp/enigma2-plugin-extensions-arhistory_1.2.16_all.ipk https://raw.githubusercontent.com/ahmedriad90/ARHistory/main/enigma2-plugin-extensions-arhistory_1.2.16_all.ipk
    opkg install --force-reinstall /tmp/enigma2-plugin-extensions-arhistory_1.2.16_all.ipk
    rm -f /tmp/enigma2-plugin-extensions-arhistory_1.2.16_all.ipk
    init 4; sleep 2; init 3

By hand: copy the ipk to `/tmp` on the receiver, run the `opkg install --force-reinstall` line above, then restart the GUI (`init 4; sleep 2; init 3`).

Settings: Plugins > ARHistory.

## Updates
When History Zap is opened, ARHistory checks `version` in this repo in the background (8 s timeout, silent when offline, once on every open, never two checks at the same time). If it is newer than the installed version, a Yes/No message appears on screen. Yes downloads the ipk from this repo, checks size (and md5 if the version file has a second line `md5=<32 hex>`), installs it with opkg in a Console, then asks to restart the GUI. To release: upload `enigma2-plugin-extensions-arhistory_<ver>_all.ipk` to the repo root, then change the one line in `version`. Versions before 1.2.0 have no updater and need one manual install.

## Compatibility (what was and was not tested)
- Architecture: all. No dependency on any skin or other plugin. It hooks the image's own History Zap screen (`Screens.ChannelSelection.HistoryZapSelector`). If that screen has another layout than expected, the plugin leaves the stock screen untouched.
- Settings page: drawn by the plugin under its own screen name, so no skin can replace it. If the layout cannot be built, the image's own Setup screen is used.
- Settings page: drawn by the plugin under its own screen name, so no skin can replace it. If the layout cannot be built, the image's own Setup screen is used.
- Settings page: drawn by the plugin under its own screen name, so no skin can replace it. If the layout cannot be built, the image's own Setup screen is used.
- Skin: the plugin always uses its built-in layout, generated for 1920x1080 and scaled for 1280x720 (other sizes of at least 1000x560 are scaled the same way; smaller desktops keep the stock screen). A skin screen cannot replace it. If the layout fails its checks, the image's own History Zap screen is used.
- Python 2 and 3: code reviewed for syntax that works in both. Compiled and run only under Python 3.10. Not tested under Python 2.
- Not tested on a real receiver or on any image other than the author's.

## What is inside the ipk
- `plugin.py`: history file, settings, EPG key
- `skin_builtin.py`: built-in layout
- `rings/`: 51 progress ring pictures (every 2 %) used by the detail panel
- `dot-red.png`, `dot-green.png`, `dot-yellow.png`: round colour-key markers
- `header.png`, `plugin.png`: icons
- History file written by the plugin: `/etc/enigma2/arhistory.json` (only while ARHistory is on)
