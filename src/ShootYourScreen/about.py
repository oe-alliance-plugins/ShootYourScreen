from importlib.util import find_spec
from os import statvfs
from os.path import exists

from Components.ActionMap import HelpableActionMap
from Components.ScrollLabel import ScrollLabel
from Components.SystemInfo import SystemInfo
from Components.Sources.StaticText import StaticText
from Screens.HelpMenu import HelpableScreen
from Screens.Screen import Screen

from . import _, __version__
from .capture import GRAB
from .pip import FFMPEG
from .settings import FALLBACK_PATH, isMounted, screenshotFolder, settings
from .tools import scaledSkin


class ShootYourScreenAbout(Screen, HelpableScreen):  # Looks like the information screens of the skin.
	skin = """
	<screen name="ShootYourScreenAbout" position="center,center" size="980,570">
		<widget name="information" position="10,10" size="960,490" font="Regular;20" split="1" colposition="300" dividechar="|" />
		<widget source="key_red" render="Label" position="10,520" size="200,40" backgroundColor="#009f1313" font="Regular;20" halign="center" valign="center" />
	</screen>"""

	def __init__(self, session):
		self.skin = scaledSkin(self.skin)
		Screen.__init__(self, session)
		HelpableScreen.__init__(self)
		self.skinName = ["ShootYourScreenAbout", "Information"]
		if hasattr(self, "setImage"):
			self.setImage("InformationReceiver")  # The Information screen of some skins needs an image.
		self.setTitle(_("About ShootYourScreen"))
		self["key_red"] = StaticText(_("Close"))
		self["information"] = ScrollLabel(self.information())
		self["actions"] = HelpableActionMap(self, ["OkCancelActions", "ColorActions", "DirectionActions"], {
			"ok": (self.close, _("Close")),
			"cancel": (self.close, _("Close")),
			"red": (self.close, _("Close")),
			"up": (self["information"].pageUp, _("Move up a screen")),
			"down": (self["information"].pageDown, _("Move down a screen")),
			"left": (self["information"].pageUp, _("Move up a screen")),
			"right": (self["information"].pageDown, _("Move down a screen"))
		}, prio=0)

	def information(self):
		def line(title, text):
			return f"{title}:|{text}"

		def boxInfo(*items):
			return " ".join([str(SystemInfo.get(x)) for x in items if SystemInfo.get(x)]) or "-"

		def available(found):
			return _("available") if found else _("missing")

		return "\n".join([
			line(_("Version"), __version__),
			"",
			line(_("Receiver"), boxInfo("displaybrand", "displaymodel")),
			line(_("Model"), boxInfo("machinebuild")),
			line(_("Image"), boxInfo("displaydistro", "imageversion")),
			line(_("Display type"), boxInfo("displaytype")),
			line(_("Front display can be captured"), _("yes") if settings.frontdisplay.value else _("no")),
			"",
			line("grab", available(exists(GRAB))),
			line("ffmpeg", available(exists(FFMPEG))),
			line("Pillow", available(find_spec("PIL"))),
			"",
			line(_("Path for screenshots"), screenshotFolder()),
			line(_("Free space"), self.freeSpace()),
			"",
			line(_("Author"), "plnick"),
			line(_("Source code"), "github.com/oe-alliance-plugins/ShootYourScreen"),
			line(_("License"), "GPLv3")
		])

	def freeSpace(self):
		path = settings.path.value or FALLBACK_PATH
		try:
			if isMounted(path):
				status = statvfs(path)
				return f"{status.f_bavail * status.f_frsize // (1024 * 1024)} MB"
		except OSError as err:
			print(f"[ShootYourScreen] No free space of '{path}': {err}")
		return _("The drive is missing, screenshots are saved in /tmp.")
