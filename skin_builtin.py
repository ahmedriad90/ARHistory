# -*- coding: utf-8 -*-
# ARHistory built-in skin for the History Zap page. Used only when the active skin has no
# "ARHistoryZapSelector" screen of its own (the ARBH skin ships one and wins). Python 2 and 3 safe.
import os

_DIR = os.path.dirname(os.path.abspath(__file__))
_HEADER = os.path.join(_DIR, "header.png")


def _scale(width):
	# 1920 is the design width. 1280 (HD) and anything else is scaled from it.
	return width / 1920.0


def build(width, height):
	"""Return the skin XML for a desktop of width x height, or None when the size is not supported."""
	if width < 1000 or height < 560:
		return None
	s = _scale(width)

	def n(v):
		return int(round(v * s))

	def pos(x, y):
		return "%d,%d" % (n(x), n(y))

	def size(w, h):
		return "%d,%d" % (n(w), n(h))

	ox = int(round((width - n(1920)) / 2.0))  # centred when the ratio is not 16:9 (x offset only)
	oy = int(round((height - n(1080)) / 2.0))

	def P(x, y):
		return "%d,%d" % (n(x) + ox, n(y) + oy)

	def lab(x, y, w, h, bg, extra=""):
		return '<eLabel position="%s" size="%s" backgroundColor="%s" %s/>' % (P(x, y), size(w, h), bg, extra)

	DIV = "MultiContentEntryText(pos=(%d,%d), size=(%d,%d), font=1, text='', backcolor=0x00343840, backcolor_sel=0x00343840)"
	tpl = (
		"{'template': ["
		"MultiContentEntryText(pos=(%(mx)d,0), size=(%(mw)d,%(h2)d), font=1, flags=RT_HALIGN_CENTER | RT_VALIGN_CENTER, text=1), "
		"MultiContentEntryText(pos=(%(cx)d,%(y8)d), size=(%(cw)d,%(h40)d), font=2, flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | 128, text=2), "
		"MultiContentEntryText(pos=(%(cx)d,%(y50)d), size=(%(tw)d,%(h30)d), font=1, flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER, text=5, color=0x00c4ced6, color_sel=0x00c4ced6), "
		"MultiContentEntryText(pos=(%(sx)d,%(y8)d), size=(%(sw)d,%(h90)d), font=1, flags=RT_HALIGN_CENTER | RT_VALIGN_CENTER, text=7, color=0x0058d278, color_sel=0x0058d278), "
		"MultiContentEntryText(pos=(%(ex)d,%(y6)d), size=(%(ew)d,%(h38)d), font=2, flags=RT_HALIGN_CENTER | RT_VALIGN_CENTER | 128, text=3), "
		"MultiContentEntryText(pos=(%(ex)d,%(y46)d), size=(%(ew)d,%(h54)d), font=3, flags=RT_HALIGN_CENTER | RT_VALIGN_TOP | RT_WRAP, text=4, color=0x00a4b2bd, color_sel=0x00a4b2bd), "
		"MultiContentEntryProgress(pos=(%(cx)d,%(y88)d), size=(%(cw)d,%(h6)d), percent=-8, borderWidth=0, foreColor=0x005aaaf0, foreColorSelected=0x005aaaf0, backColor=0x00333d4c, backColorSelected=0x00333d4c), "
		"%(d1)s, %(d2)s, %(d3)s, "
		"MultiContentEntryText(pos=(0,%(y105)d), size=(%(lw)d,1), font=1, text='', backcolor=0x00343840, backcolor_sel=0x00343840), "
		"MultiContentEntryPixmapAlphaBlend(pos=(%(px)d,%(y11)d), size=(%(pw)d,%(h84)d), png=6, flags=BT_SCALE | BT_KEEP_ASPECT_RATIO | BT_HALIGN_CENTER | BT_VALIGN_CENTER)"
		"], 'fonts': [gFont('Bold',%(f28)d),gFont('Regular',%(f22)d),gFont('Bold',%(f26)d),gFont('Regular',%(f21)d)], 'itemHeight':%(ih)d}"
	)
	v = dict(mx=n(200), mw=n(22), h2=n(92), cx=n(252), y8=n(8), cw=n(344), h40=n(40), y50=n(50), tw=n(240), h30=n(30),
		sx=n(616), sw=n(100), h90=n(90), ex=n(746), y6=n(6), ew=n(704), h38=n(38), y46=n(46), h54=n(54), y88=n(88), h6=max(2, n(6)),
		y105=n(105), lw=n(1480), px=n(16), y11=n(11), pw=n(180), h84=n(84), f28=n(28), f22=n(22), f26=n(26), f21=n(21), ih=n(106))
	v["d1"] = DIV % (n(232), n(18), 1, n(70))
	v["d2"] = DIV % (n(606), n(18), 1, n(70))
	v["d3"] = DIV % (n(726), n(18), 1, n(70))
	template = tpl % v

	def btn(x, key, dot):
		return (
			lab(x, 906, 170, 48, "#00080c10", 'zPosition="8" widgetBorderWidth="1" widgetBorderColor="#00585858" cornerRadius="0"')
			+ '<eLabel position="%s" size="%s" backgroundColor="%s" zPosition="9"/>' % (P(x + 28, 906 + 17), size(14, 14), dot)
			+ '<widget source="%s" render="Label" position="%s" size="%s" font="Regular;%d" foregroundColor="#00f2f6fa" backgroundColor="#00080c10" transparent="1" halign="left" valign="center" zPosition="10"/>'
			% (key, P(x + 56, 906), size(104, 48), n(22))
		)

	parts = [
		'<screen name="ARHistoryZapSelector" position="0,0" size="%d,%d" title="History Zap" backgroundColor="transparent" flags="wfNoBorder">' % (width, height),
		lab(160, 90, 1600, 900, "#ff000000", 'zPosition="-3" alphaBlend="1" widgetBorderWidth="2" widgetBorderColor="#00585858" cornerRadius="0"'),
		lab(162, 92, 1596, 896, "#26050505", 'zPosition="-2" alphaBlend="1" widgetBorderWidth="1" widgetBorderColor="#00585858" cornerRadius="0"'),
		'<eLabel text="ARHistory" position="%s" size="%s" font="Bold;%d" foregroundColor="#005a9df0" backgroundColor="transparent" transparent="1" valign="center" halign="left" zPosition="3"/>' % (P(200, 110), size(190, 46), n(32)),
		lab(398, 117, 1, 38, "#007f909d", 'zPosition="5"'),
		'<widget source="Title" render="Label" position="%s" size="%s" font="Bold;%d" foregroundColor="#00f2f6fa" backgroundColor="transparent" transparent="1" halign="left" valign="center" noWrap="1" zPosition="3"/>' % (P(420, 112), size(860, 42), n(30)),
		lab(200, 180, 1520, 1, "#007f909d", 'zPosition="3"'),
		lab(200, 882, 1520, 1, "#007f909d", 'zPosition="3"'),
		'<widget source="global.CurrentTime" render="Label" position="%s" size="%s" font="Bold;%d" foregroundColor="#005a9df0" backgroundColor="transparent" transparent="1" halign="center" valign="center" noWrap="1" zPosition="5"><convert type="ClockToText">Format:%%H:%%M</convert></widget>' % (P(1376, 108), size(254, 32), n(29)),
		'<widget source="global.CurrentTime" render="Label" position="%s" size="%s" font="Regular;%d" foregroundColor="#00aabecd" backgroundColor="transparent" transparent="1" halign="center" valign="center" noWrap="1" zPosition="5"><convert type="ClockToText">Format:%%a %%d %%b %%Y</convert></widget>' % (P(1376, 142), size(254, 23), n(16)),
		lab(1368, 108, 1, 56, "#007f909d", 'zPosition="5"'),
		lab(1638, 108, 1, 56, "#007f909d", 'zPosition="5"'),
	]
	if os.path.exists(_HEADER):
		parts.append('<ePixmap position="%s" size="%s" pixmap="%s" alphatest="blend" scale="1" zPosition="5"/>' % (P(1672, 108), size(56, 56), _HEADER))
	parts.append('<widget source="menu" render="Listbox" position="%s" size="%s" foregroundColor="#00f2f6fa" foregroundColorSelected="#00f2f6fa" backgroundColorSelected="#00113a52" transparent="1" scrollbarMode="showNever" zPosition="3"><convert type="TemplatedMultiContent">%s</convert></widget>' % (P(220, 224), size(1480, 640), template))
	parts.append(btn(689, "key_red", "#00f85149"))
	parts.append(btn(875, "key_green", "#003fb950"))
	parts.append(btn(1061, "key_yellow", "#00e6c651"))
	parts.append("</screen>")
	return "<skin>" + "".join(parts) + "</skin>"
