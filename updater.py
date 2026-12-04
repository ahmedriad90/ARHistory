# -*- coding: utf-8 -*-
# ARHistory updater. When the History Zap page opens, a background thread reads ONE line from
#   https://raw.githubusercontent.com/ahmedriad90/ARHistory/main/version
# and, when it is newer than the installed version, shows a Yes/No prompt (default No). Yes downloads
# the ipk from the same repo folder, checks it, installs it with opkg in a Console and offers a GUI restart.
# Silent when offline. Never raises into the caller. Python 2 and 3. No dependency on ARBH.
import hashlib
import os
import re
import threading
import time

REPO_RAW = "https://raw.githubusercontent.com/ahmedriad90/ARHistory/main"
VERSION_URL = REPO_RAW + "/version"
PACKAGE = "enigma2-plugin-extensions-arhistory"
IPK_NAME = PACKAGE + "_%s_all.ipk"
VERSION = "1.1.0"          # version of this code, used when opkg has no record of the package
FETCH_TIMEOUT = 8
MIN_GAP = 600              # seconds between two checks (opening the page again within 10 minutes does not ask GitHub again)
POLL_MS = 300
LOG_FILE = "/tmp/arhistory-update.log"
_STATE = {"last": 0.0, "busy": False, "declined": "", "polls": []}


def _log(msg):
	try:
		with open(LOG_FILE, "a") as f:
			f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
	except Exception:
		pass


def _nums(version):
	try:
		return tuple(int(x) for x in re.findall(r"\d+", version or ""))
	except Exception:
		return ()


def _newer(remote, current):
	r, c = _nums(remote), _nums(current)
	return bool(r) and r > c


def parse_version_text(text):
	"""First non-empty, non-comment line = version. Optional extra lines: 32-hex md5, or key=value (md5=, url=)."""
	version, md5, url = "", "", ""
	for line in (text or "").splitlines():
		line = line.strip()
		if not line or line.startswith("#"):
			continue
		if "=" in line:
			key, val = line.split("=", 1)
			key, val = key.strip().lower(), val.strip()
			if key == "version" and not version:
				version = val
			elif key == "md5":
				md5 = val
			elif key == "url":
				url = val
		elif not version:
			version = line
		elif re.match(r"^[0-9a-fA-F]{32}$", line):
			md5 = line
	if not re.match(r"^[0-9][0-9A-Za-z.\-]{0,31}$", version):
		return "", "", ""
	if url and not url.startswith("https://raw.githubusercontent.com/ahmedriad90/ARHistory/"):
		url = ""   # the ipk only ever comes from the ARHistory repo
	return version, (url or (REPO_RAW + "/" + IPK_NAME % version)), md5


def installed_version():
	for status in ("/var/lib/opkg/status", "/usr/lib/opkg/status"):
		try:
			with open(status, "r") as f:
				content = f.read()
		except Exception:
			continue
		for block in content.split("\n\n"):
			if ("Package: %s\n" % PACKAGE) in (block + "\n"):
				m = re.search(r"^Version:\s*(\S+)", block, re.M)
				if m:
					return m.group(1)
	return VERSION


def _urlopen(url):
	try:
		from urllib.request import Request, urlopen
	except ImportError:  # Python 2
		from urllib2 import Request, urlopen
	return urlopen(Request(url, headers={"User-Agent": "ARHistoryUpdate"}), timeout=FETCH_TIMEOUT)


def _fetch_version():
	resp = _urlopen(VERSION_URL)
	try:
		text = resp.read().decode("utf-8", "replace")
	finally:
		resp.close()
	return parse_version_text(text)


def _download(url, path, md5):
	resp = _urlopen(url)
	try:
		blob = resp.read()
	finally:
		resp.close()
	if len(blob) < 2000:
		raise Exception("download too small (%d bytes)" % len(blob))
	if md5 and hashlib.md5(blob).hexdigest().lower() != md5.strip().lower():
		raise Exception("md5 mismatch")
	with open(path, "wb") as f:
		f.write(blob)
	return True


def _timer(callback, ms, single=False):
	from enigma import eTimer
	t = eTimer()
	try:
		t.callback.append(callback)
	except AttributeError:
		t.timeout.get().append(callback)
	t.start(ms, single)
	return t


def _run_async(work, done):
	# work() runs on a thread; done(result) runs on the GUI thread (polled by a timer).
	result = {}

	def target():
		try:
			result["value"] = work()
		except Exception as err:
			result["error"] = str(err)
			_log("error: %s" % err)

	threading.Thread(target=target).start()
	holder = []

	def poll():
		if "value" in result or "error" in result:
			try:
				holder[0].stop()
			except Exception:
				pass
			try:
				_STATE["polls"].remove(holder[0])
			except Exception:
				pass
			try:
				done(result)
			except Exception as err:
				_log("callback error: %s" % err)

	holder.append(_timer(poll, POLL_MS))
	_STATE["polls"].append(holder[0])   # kept here so nothing collects the timer before it fires


def check_on_open(session):
	"""Call when the History Zap page opens. Returns at once; every step after it is in the background."""
	try:
		now = time.time()
		if _STATE["busy"] or now - _STATE["last"] < MIN_GAP:
			return
		_STATE["busy"] = True

		def done(result):
			_STATE["busy"] = False
			if "error" in result:
				return   # offline or GitHub unreachable: silent
			_STATE["last"] = time.time()
			version, url, md5 = result["value"]
			current = installed_version()
			_log("remote=%s installed=%s" % (version, current))
			if not version or not _newer(version, current) or version == _STATE["declined"]:
				return
			_prompt(session, version, url, md5, current)

		_run_async(_fetch_version, done)
	except Exception as err:
		_STATE["busy"] = False
		_log("check skipped: %s" % err)


def _prompt(session, version, url, md5, current):
	from Screens.MessageBox import MessageBox

	def answer(yes):
		if not yes:
			_STATE["declined"] = version   # not asked again for this version until the GUI restarts
			return
		_install(session, version, url, md5)

	session.openWithCallback(answer, MessageBox,
		"A new version of ARHistory is available: %s (installed %s).\nUpdate now?" % (version, current),
		MessageBox.TYPE_YESNO, default=False)


def _install(session, version, url, md5):
	from Screens.MessageBox import MessageBox
	path = "/tmp/" + IPK_NAME % version

	def downloaded(result):
		if "error" in result:
			session.open(MessageBox, "The ARHistory update could not be downloaded.\nCheck the connection and try again later.", MessageBox.TYPE_ERROR, timeout=8)
			return
		from Screens.Console import Console
		cmd = 'opkg install --force-reinstall "%s"' % path

		def installed(*args):
			try:
				os.remove(path)
			except Exception:
				pass
			if _nums(installed_version()) >= _nums(version):
				session.openWithCallback(restart, MessageBox, "ARHistory %s is installed.\nRestart the GUI now to finish?" % version, MessageBox.TYPE_YESNO, default=False)
			else:
				session.open(MessageBox, "The update did not finish. Check the command output and try again.", MessageBox.TYPE_ERROR)

		try:
			session.openWithCallback(installed, Console, title="ARHistory update", cmdlist=[cmd], closeOnSuccess=True)
		except TypeError:
			session.openWithCallback(installed, Console, title="ARHistory update", cmdlist=[cmd])

	def restart(yes):
		if yes:
			from enigma import quitMainloop
			quitMainloop(3)   # restart the GUI

	_run_async(lambda: _download(url, path, md5), downloaded)
