# ARHistory. Standalone plugin, no menu entry, starts with the session.
# 1) Keeps the last 20 zap history entries in one small file so they survive a restart.
# 2) Adds a progress value (current event, 0-100) to each History Zap row and, only then,
#    switches the screen to the skin layout "ARHistoryZapSelector" that draws the bar.
# 3) Settings screen (Plugins list): switch on/off and how many entries to keep (5 to 50).
# Off = stock Enigma2 behaviour, no file writes. Appearance and one history file only.
# No keys, softcam or receiver settings are touched. Every step is guarded: any error leaves
# the stock Enigma2 behaviour and the stock skin screen.
import io
import json
import os
import re
from time import time

from Components.config import config, ConfigSubsection, ConfigYesNo, ConfigSelectionNumber
from Plugins.Plugin import PluginDescriptor

config.plugins.ARHistory = ConfigSubsection()
config.plugins.ARHistory.enabled = ConfigYesNo(default=True)
config.plugins.ARHistory.count = ConfigSelectionNumber(5, 50, 5, default=20, wraparound=True)

HISTORY_FILE = "/etc/enigma2/arhistory.json"
MAX_ITEMS = 50   # upper limit of the setting
STOCK_SIZE = 20  # Enigma2 default (HISTORYSIZE)
MAX_FILE = 262144
MAX_REF = 600
MAX_PATH = 9
SKIN_WITH_BAR = ["ARHistoryZapSelector", "HistoryZapSelector"]
_SERVICE_REF = re.compile(r"^[0-9]+:[0-9]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:[0-9A-Fa-f]+:")
try:
	_TEXT = basestring  # Python 2
except NameError:
	_TEXT = str
_STATE = {"installed": False, "last": None}


def _enabled():
	try:
		return bool(config.plugins.ARHistory.enabled.value)
	except Exception:
		return False


def _limit():
	try:
		return max(5, min(MAX_ITEMS, int(config.plugins.ARHistory.count.value)))
	except Exception:
		return STOCK_SIZE



def _log(text):
	try:
		print("[ARHistory] %s" % text)
	except Exception:
		pass


def _clean(text):
	return isinstance(text, _TEXT) and 0 < len(text) <= MAX_REF and all(ord(c) >= 32 and ord(c) != 127 for c in text)


def _dump(history, limit=STOCK_SIZE):
	# history: list of paths, each path a list of eServiceReference, last = the service.
	items = []
	for path in list(history)[-limit:]:
		try:
			strings = [str(x.toString()) for x in path]
		except Exception:
			continue
		if not strings or len(strings) > MAX_PATH or not all(_clean(s) for s in strings):
			continue
		if not _SERVICE_REF.match(strings[-1]):
			continue
		items.append(strings)
	return json.dumps({"v": 1, "items": items}, ensure_ascii=True, separators=(",", ":"))


def _save(history):
	try:
		if not _enabled():
			return
		data = _dump(history, _limit())
		if data == _STATE["last"]:
			return
		tmp = HISTORY_FILE + ".tmp"
		with io.open(tmp, "w", encoding="ascii") as handle:
			handle.write(u"%s" % data)
			handle.flush()
			os.fsync(handle.fileno())
		getattr(os, "replace", os.rename)(tmp, HISTORY_FILE)
		_STATE["last"] = data
	except Exception as err:
		_log("save skipped: %s" % err)
		try:
			os.remove(HISTORY_FILE + ".tmp")
		except Exception:
			pass


def _load(limit=STOCK_SIZE):
	# Returns a list of paths (lists of eServiceReference), oldest first, or [] on any problem.
	try:
		from enigma import eServiceReference, eServiceCenter
		st = os.lstat(HISTORY_FILE)
		import stat
		if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_FILE:
			return []
		with io.open(HISTORY_FILE, "r", encoding="ascii") as handle:
			doc = json.loads(handle.read(MAX_FILE + 1))
		if not isinstance(doc, dict) or doc.get("v") != 1 or not isinstance(doc.get("items"), list):
			return []
		handler = eServiceCenter.getInstance()
		result = []
		seen = set()
		for strings in doc["items"][-limit:]:
			if not isinstance(strings, list) or not 0 < len(strings) <= MAX_PATH or not all(_clean(s) for s in strings):
				continue
			if not _SERVICE_REF.match(strings[-1]) or strings[-1] in seen:
				continue
			strings = [str(x) for x in strings]
			refs = [eServiceReference(s) for s in strings]
			service = refs[-1]
			if not service.valid() or service.flags & (eServiceReference.isDirectory | eServiceReference.isMarker):
				continue
			info = handler.info(service)
			if not info or not (info.getName(service) or "").strip():
				continue  # service gone, or an entry that would show as an empty row
			seen.add(strings[-1])
			result.append(refs)
		_STATE["last"] = None
		return result
	except Exception as err:
		_log("load skipped: %s" % err)
		return []


def _progress(info, ref):
	try:
		event = info.getEvent(ref)
		if not event:
			return 0
		begin = event.getBeginTime()
		length = event.getDuration()
		if not begin or not length or length <= 0:
			return 0
		return max(0, min(100, int((time() - begin) * 100 // length)))
	except Exception:
		return 0


def _restore(instance, limit):
	# Loads the saved history once per session, only into an empty history.
	if not getattr(instance, "_arhistory_loaded", False):
		instance._arhistory_loaded = True
		if not instance.history:
			saved = _load(limit)
			if saved:
				instance.history[:0] = saved[-limit:]
				return True
	return False


def _install_history(CS):
	cls = CS.ChannelSelection
	if getattr(cls, "_arhistory_history", False):
		return
	original = cls.addToHistory

	def addToHistory(self, ref):
		if not _enabled():
			apply_settings(CS)
			return original(self, ref)
		limit = _limit()
		try:
			CS.HISTORYSIZE = limit  # the core trims with this module value
			_restore(self, limit)
		except Exception as err:
			_log("restore skipped: %s" % err)
		result = original(self, ref)
		try:
			excess = len(self.history) - limit
			if excess > 0:
				del self.history[:excess]
				self.history_pos = len(self.history) - 1
		except Exception:
			pass
		_save(getattr(self, "history", []))
		return result

	cls.addToHistory = addToHistory
	cls._arhistory_history = True


def _use_builtin_skin(screen):
	# Gives the screen a built-in layout for skins that have no "ARHistoryZapSelector" screen. A skin that has
	# one (ARBH) keeps using its own. Returns False (stock behaviour) for an unsupported size or any problem.
	try:
		from enigma import getDesktop
		from xml.dom import minidom
		from Plugins.Extensions.ARHistory.skin_builtin import build
		desktop = getDesktop(0).size()
		text = build(int(desktop.width()), int(desktop.height()))
		if not text:
			return False
		minidom.parseString(text)
		screen.skin = text
		return True
	except Exception as err:
		_log("built-in skin skipped: %s" % err)
		return False


def _install_progress(CS):
	cls = CS.HistoryZapSelector
	if getattr(cls, "_arhistory_progress", False):
		return
	original = cls.__init__

	def __init__(self, session, *args, **kwargs):
		original(self, session, *args, **kwargs)
		if not _enabled():
			return
		try:
			from enigma import eServiceCenter
			handler = eServiceCenter.getInstance()
			rows = []
			if not self.list or not all(isinstance(r, tuple) and len(r) == 8 for r in self.list):
				return  # a different image layout: leave the stock screen untouched
			for row in self.list:
				value = 0
				try:
					info = handler.info(row[0])
					if info:
						value = _progress(info, row[0])
				except Exception:
					value = 0
				rows.append(tuple(row) + (value,))
			if len(rows) != len(self.list):
				return
			self.list = rows
			self["menu"].list = rows  # same source the stock code created, now with a 9th value
			if _use_builtin_skin(self):
				self.skinName = ["ARHistoryZapSelector"]  # the active skin's own screen if it has one, else the built-in one
			else:
				self.skinName = list(SKIN_WITH_BAR)  # read after __init__, only when the bar data exists
			try:
				from Plugins.Extensions.ARHistory.updater import check_on_open
				check_on_open(self.session)  # returns at once; the check runs in the background
			except Exception as err:
				_log("update check skipped: %s" % err)
		except Exception as err:
			_log("progress skipped: %s" % err)
			return
		try:
			# Red = Exit (no zap), Green = ARHistory settings, Yellow = event information. The stock page uses no colour keys.
			from Components.Sources.StaticText import StaticText
			from Components.ActionMap import ActionMap
			self["key_red"] = StaticText("Exit")
			self["key_green"] = StaticText("Settings")
			self["key_yellow"] = StaticText("EPG")
			self["arhistorykeys"] = ActionMap(["ColorActions"], {"red": self.cancelClick, "green": lambda: _open_settings(self.session), "yellow": lambda: _open_eventview(self)}, -1)
		except Exception as err:
			_log("colour keys skipped: %s" % err)

	cls.__init__ = __init__
	cls._arhistory_progress = True


def _open_eventview(screen):
	# Yellow: the standard Event information page for the event shown in the selected row (the same
	# event the row's progress bar is drawn from). A channel without an event gets a short message.
	try:
		row = screen["menu"].getCurrent()
		ref = row[0]
		from enigma import eServiceCenter
		info = eServiceCenter.getInstance().info(ref)
		event = info.getEvent(ref) if info else None
		if not event:
			from Screens.MessageBox import MessageBox
			screen.session.open(MessageBox, "No event information for this channel", MessageBox.TYPE_INFO, timeout=3)
			return
		from Screens.EventView import EventViewSimple
		from ServiceReference import ServiceReference
		try:
			screen.session.open(EventViewSimple, event, ServiceReference(ref))
		except Exception as err:
			_log("event view retry with the raw reference: %s" % err)
			screen.session.open(EventViewSimple, event, ref)
	except Exception as err:
		_log("event view skipped: %s" % err)


def apply_settings(CS=None):
	# Called after the settings screen is saved and whenever the feature is found switched off.
	try:
		if CS is None:
			import Screens.ChannelSelection as CS
		CS.HISTORYSIZE = _limit() if _enabled() else STOCK_SIZE
		if _enabled():
			instance = getattr(CS.ChannelSelection, "instance", None)
			if instance is not None:
				excess = len(instance.history) - _limit()
				if excess > 0:
					del instance.history[:excess]
					instance.history_pos = len(instance.history) - 1
	except Exception as err:
		_log("apply skipped: %s" % err)


def install():
	if _STATE["installed"]:
		return
	try:
		import Screens.ChannelSelection as CS
		_install_history(CS)
		_install_progress(CS)
		_STATE["installed"] = True
		_log("installed")
	except Exception as err:
		_log("not installed: %s" % err)


def sessionstart(reason, session=None, **kwargs):
	if reason == 0:
		install()
		apply_settings()


def _setup_class():
	from Screens.Setup import Setup
	from Components.config import getConfigListEntry

	class ARHistorySetup(Setup):
		skinName = ["ARHistorySetup", "Setup"]  # the ARBH skin has its own screen; other skins use the standard Setup

		def __init__(self, session):
			Setup.__init__(self, session)

		def createSetup(self, appendItems=None, prependItems=None):
			if self.list:
				return
			cfg = config.plugins.ARHistory
			self.list = [
				getConfigListEntry(_("Zap history memory"), cfg.enabled, _("On keeps your last zaps after a restart and shows a progress bar. Off is the normal Enigma2 behaviour.")),
				getConfigListEntry(_("Entries to keep"), cfg.count, _("How many channels the History Zap list remembers (5 to 50). Stock Enigma2 keeps 20."))
			]
			self["config"].list = self.list
			self.setTitle(_("Settings"))

		def keySave(self):
			Setup.keySave(self)
			apply_settings()

	return ARHistorySetup


def _open_settings(session):
	try:
		session.open(_setup_class())
	except Exception as err:
		_log("settings screen failed: %s" % err)
		try:
			from Screens.MessageBox import MessageBox
			session.open(MessageBox, "ARHistory settings could not open.", MessageBox.TYPE_ERROR, timeout=5)
		except Exception:
			pass


def _servicelist(session):
	try:
		return session.infobar.servicelist
	except Exception:
		pass
	try:
		from Screens.InfoBar import InfoBar
		return InfoBar.instance.servicelist
	except Exception:
		return None


def main(session, **kwargs):
	# Plugins list entry: opens the History Zap page. Settings open instead when ARHistory is off,
	# when the history is empty, or when the page cannot be reached.
	try:
		if _enabled():
			servicelist = _servicelist(session)
			if servicelist is not None:
				try:
					if _restore(servicelist, _limit()):
						servicelist.history_pos = len(servicelist.history) - 1
				except Exception as err:
					_log("restore skipped: %s" % err)
				if len(servicelist.history) > 0:
					servicelist.historyZap(0)
					return
	except Exception as err:
		_log("history list not opened: %s" % err)
	_open_settings(session)


def Plugins(**kwargs):
	result = [
		PluginDescriptor(where=PluginDescriptor.WHERE_SESSIONSTART, fnc=sessionstart),
		PluginDescriptor(name="ARHistory", description="History Zap list, memory and settings", where=PluginDescriptor.WHERE_PLUGINMENU, icon="plugin.png", fnc=main),
	]
	return result
