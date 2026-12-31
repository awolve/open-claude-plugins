"""Unit tests: pulling binary attachments. SharePoint writes metadata into an
Office file it stores, so its size never equals the service's. A pull must not
write such a file again (OneDrive forks it into conflict copies), and must still
fetch a document that really changed.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
import zipfile
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)
office_content = specs_cli.office_content

PLAIN = {
    "[Content_Types].xml": '<Types><Override PartName="/ppt/presentation.xml" ContentType="p"/></Types>',
    "_rels/.rels": '<Relationships><Relationship Id="rId1" Type="t/officeDocument" Target="ppt/presentation.xml"/></Relationships>',
    "ppt/presentation.xml": "<p:presentation/>",
    "ppt/slides/slide1.xml": "<a:t>Hello</a:t>",
    "docProps/core.xml": '<c><dcterms:modified xsi:type="x">2026-11-10T17:22:27Z</dcterms:modified></c>',
}


def office(parts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(zipfile.ZipInfo(name, (2026, 11, 10, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def stored(marker, **changes):
    """PLAIN after SharePoint has stored it."""
    parts = dict(PLAIN)
    parts["[Content_Types].xml"] = PLAIN["[Content_Types].xml"].replace(
        "</Types>", '<Override PartName="/customXml/itemProps1.xml" ContentType="c"/><Override PartName="/docProps/custom.xml" ContentType="d"/></Types>')
    parts["_rels/.rels"] = PLAIN["_rels/.rels"].replace(
        "</R", '<Relationship Id="rId8" Type="t/customXml" Target="customXml/item1.xml"/><Relationship Id="rId9" Type="t/custom" Target="docProps/custom.xml"/></R')
    parts["customXml/item1.xml"] = f'<?xml version="1.0"?><ct:contentTypeSchema n="{marker}" xmlns:ct="http://schemas.microsoft.com/office/2006/metadata/contentType"/>'
    parts["customXml/itemProps1.xml"] = f'<ds:datastoreItem ds:itemID="{marker}"/>'
    parts["docProps/custom.xml"] = f'<Properties><property pid="2" name="ContentTypeId"><v>{marker}</v></property></Properties>'
    parts["[trash]/0001.dat"] = marker
    parts.update(changes.get("parts", {}))
    return office(parts)


class SameContentTest(unittest.TestCase):
    def test_sharepoint_metadata_and_saved_time_are_ignored(self):
        self.assertTrue(office_content.same_content(office(PLAIN), stored("A")))
        self.assertTrue(office_content.same_content(stored("A"), stored("B")))
        later = dict(PLAIN, **{"docProps/core.xml": PLAIN["docProps/core.xml"].replace("17:22", "18:49")})
        self.assertTrue(office_content.same_content(office(PLAIN), office(later)))

    def test_document_changes_and_own_custom_data_are_not(self):
        for part, data in (("ppt/slides/slide1.xml", "<a:t>Hallo</a:t>"), ("ppt/notesSlides/n1.xml", "<n/>"),
                           ("customXml/item2.xml", '<invoice xmlns="urn:x">1</invoice>')):
            self.assertFalse(office_content.same_content(office(PLAIN), stored("A", parts={part: data})), part)

    def test_hostile_files_are_refused_quickly(self):
        start = time.monotonic()
        for part, data in (("docProps/custom.xml", '<property name="ContentTypeId">' * 60000),
                           ("docProps/custom.xml", "<property " + 'name="ContentTypeId" ' * 100000 + "</property>"),
                           ("ppt/_rels/presentation.xml.rels", '<Relationship Target="' + "/" * 1000000 + ">"),
                           ("customXml/item1.xml", "<a " * 600000), ("[Content_Types].xml", "<Default " * 200000),
                           ("docProps/core.xml", "<dcterms:modified " * 100000)):
            office_content.same_content(office(dict(PLAIN, **{part: data})), office(PLAIN))
        self.assertLess(time.monotonic() - start, 5)
        with mock.patch.object(office_content, "_MAX_UNPACKED", 100):
            self.assertFalse(office_content.same_content(office(PLAIN), office(PLAIN)))

    def test_anything_unreadable_is_not_the_same(self):
        self.assertFalse(office_content.same_content(b"junk", b"junk"))
        self.assertFalse(office_content.same_content(office(PLAIN), b""))
        self.assertFalse(office_content.same_content(office({"a.txt": "x"}), office({"a.txt": "x"})))


class AttachmentPullTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="att-proj-")
        self.cache = tempfile.mkdtemp(prefix="att-cache-")
        self.specs = os.path.join(self.root, "specs")
        self.path = os.path.join(self.specs, "001-thing", "deck.pptx")
        self.remote = {"id": "a1", "feature": "001-thing", "filename": "deck.pptx", "updated_at": "2026-11-10T11:27:22Z"}
        self.content = office(PLAIN)
        self.downloads = 0
        for p in (mock.patch.dict(os.environ, {"CORTEX_OFFLINE_CACHE": self.cache}),
                  mock.patch.object(specs_cli, "api_request", self._api),
                  mock.patch.object(specs_cli.urllib.request, "urlopen", self._download)):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(shutil.rmtree, self.root, True)
        self.addCleanup(shutil.rmtree, self.cache, True)

    def _api(self, url, *a, **k):
        return 200, json.dumps({"documents": [], "attachments": [dict(self.remote, size_bytes=len(self.content))]})

    def _download(self, req, timeout=None):
        self.downloads += 1
        return io.BytesIO(self.content)

    def pull(self):
        return specs_cli.pull_project("demo", self.specs, "https://example.invalid", {}, quiet=True)

    def put(self, data):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "wb") as f:
            f.write(data)
        os.utime(self.path, ns=(10**18, 10**18))

    def read(self):
        with open(self.path, "rb") as f:
            return f.read()

    def test_a_file_sharepoint_changed_is_never_written_again(self):
        self.pull()
        self.assertEqual(self.read(), self.content)
        self.put(stored("A"))
        for _ in range(3):
            self.assertEqual(self.pull()["synced"], 0)
        self.assertEqual(self.read(), stored("A"))
        self.assertEqual(os.stat(self.path).st_mtime_ns, 10**18)
        self.assertEqual(self.downloads, 2)  # the first pull, and one comparison

    def test_another_change_by_sharepoint_is_compared_once_more_and_left(self):
        self.put(stored("A"))
        self.pull()
        self.put(stored("B, a longer marker"))
        self.pull()
        self.pull()
        self.assertEqual(self.read(), stored("B, a longer marker"))
        self.assertEqual(self.downloads, 2)

    def test_a_new_version_is_fetched(self):
        self.put(stored("A"))
        self.pull()
        self.content = office(dict(PLAIN, **{"ppt/slides/slide1.xml": "<a:t>New</a:t>"}))
        self.remote.update(id="a2", updated_at="2026-12-01T00:00:00Z")
        self.assertEqual(self.pull()["synced"], 1)
        self.assertEqual(self.read(), self.content)

    def test_an_empty_or_cut_off_file_is_replaced(self):
        for broken in (b"", stored("A")[:200]):
            self.put(broken)
            self.pull()
            self.assertEqual(self.read(), self.content)

    def test_without_a_writable_cache_the_file_is_still_left_alone(self):
        self.put(stored("A"))
        with mock.patch.object(specs_cli.conflict_store, "_atomic_write", side_effect=OSError):
            self.pull()
            self.pull()
        self.assertEqual(self.read(), stored("A"))


if __name__ == "__main__":
    unittest.main()
