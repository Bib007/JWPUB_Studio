import json
import unittest
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
import updates as u
from catalog import MESSAGES, LANGUAGES
from string import Formatter


class Releases(unittest.TestCase):
    def test_platforms(self):
        for os, machine, file in [
            ("Windows","AMD64","Windows-x64-Setup.exe"),
            ("Windows","ARM64","Windows-arm64-Setup.exe"),
            ("Darwin","arm64","macOS-arm64.dmg"),
            ("Darwin","x86_64","macOS-x86_64.dmg"),
        ]:
            name = "JWPUB-Studio-" + file
            url = u.SITE + "/download/v0.1.2/" + name
            data = dict(tag_name="v0.1.2", assets=[dict(name=name, browser_download_url=url)])
            self.assertEqual(u.installer(data, os, machine), url)
            self.assertEqual(u.installer(data, os, "unknown"), u.SITE + "/tag/v0.1.2")
            data["assets"][0]["browser_download_url"] = "https://example.org/" + name
            self.assertEqual(u.installer(data, os, machine), u.SITE + "/tag/v0.1.2")

    @patch("updates.build_opener")
    def test_api(self, opener):
        request = opener.return_value.open
        for error in [TimeoutError(), HTTPError(u.API, 429, "rate", {}, None), OSError()]:
            request.side_effect = error
            self.assertIsNone(u.check())
        request.side_effect = None
        for tag, draft, pre, ok in [("v0.1.10",False,False,True),("v0.1.1",False,False,False),
                                     ("v0.2.0",True,False,False),("v0.2.0",False,True,False),
                                     ("v1.0.0-beta",False,False,False)]:
            request.return_value.__enter__.return_value.read.return_value = json.dumps(
                dict(tag_name=tag,draft=draft,prerelease=pre,body="<img src=x>"))
            self.assertEqual(u.available(u.check()), ok)
            self.assertFalse(u.available(u.check(),tag))
            self.assertEqual(u.available(u.check(),tag,True), ok)

    def test_schedule(self):
        store = MagicMock()
        store.value.side_effect = lambda key, default, **kw: default
        self.assertTrue(u.due(store))
        store.value.side_effect = lambda key, default, **kw: 0
        self.assertFalse(u.due(store))

    def test_catalogs(self):
        fields = lambda value: [k for _, k, _, _ in Formatter().parse(value) if k is not None]
        for language in LANGUAGES:
            self.assertEqual(MESSAGES[language].keys(), MESSAGES["en"].keys())
            for key, text in MESSAGES[language].items():
                self.assertTrue(text)
                self.assertEqual(fields(text),fields(MESSAGES["en"][key]))
