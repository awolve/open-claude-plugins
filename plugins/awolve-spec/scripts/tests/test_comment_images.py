"""Unit tests for images on item comments: `--attach` on the bug and backlog
comment commands, and the image lines in the comment lists.

Run from the scripts dir:  python3 -m unittest discover -s tests
"""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("specs_cli", os.path.join(SCRIPTS_DIR, "specs-cli.py"))
specs_cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(specs_cli)

SERVICE_URL = "https://specs.example.com"
CFG = {"service_url": SERVICE_URL, "projects": [{"id": "proj", "path": "./specs"}]}
API = f"{SERVICE_URL}/api/portal"
BUG = {"id": "b1", "number": 1, "kind": "bug", "title": "Breadcrumb shows slug", "status": "open"}
IMAGE = {"id": "a1", "filename": "shot.png", "contentType": "image/png", "sizeBytes": 4}


@contextlib.contextmanager
def _env(routes, multipart=None):
    """The CLI with config, auth and both HTTP paths replaced. `multipart` is
    what the service answers to a form: (status, text)."""
    calls, forms = [], []

    def fake_api(url, method="GET", headers=None, data=None):
        calls.append((method, url, data))
        key = (method, url[len(API):])
        if key in routes:
            return routes[key]
        raise AssertionError(f"unexpected request {method} {url}")

    def fake_form(url, method, headers, content_type, body_bytes):
        forms.append((method, url, content_type, body_bytes))
        return multipart or (201, json.dumps({"id": "c1", "attachments": [IMAGE]}))

    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(specs_cli.config, "read_config", return_value=CFG), \
         mock.patch.object(specs_cli.auth, "get_headers", return_value={"Authorization": "Bearer x"}), \
         mock.patch.object(specs_cli, "api_request", side_effect=fake_api), \
         mock.patch.object(specs_cli, "_multipart_request", side_effect=fake_form), \
         contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        yield out, err, calls, forms


class CommentImagesTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.png = os.path.join(self.dir.name, "shot.png")
        with open(self.png, "wb") as f:
            f.write(b"\x89PNG")
        self.pdf = os.path.join(self.dir.name, "notes.pdf")
        with open(self.pdf, "wb") as f:
            f.write(b"%PDF")

    def test_split_attach_takes_every_pair(self):
        self.assertEqual(
            specs_cli._split_attach(["proj", "1", "--attach", "a.png", "text", "--attach", "b.png"]),
            (["proj", "1", "text"], ["a.png", "b.png"]),
        )

    def test_bug_comment_with_an_image_goes_to_the_item_endpoint_as_a_form(self):
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG))}
        with _env(routes) as (out, _err, _calls, forms):
            specs_cli.add_bug_comment("proj", "1", "See the screenshot", images=[self.png])
        method, url, content_type, body = forms[0]
        self.assertEqual((method, url), ("POST", f"{API}/items/b1/comments"))
        self.assertTrue(content_type.startswith("multipart/form-data; boundary="))
        self.assertIn(b'name="body"\r\n\r\nSee the screenshot', body)
        self.assertIn(b'name="images"; filename="shot.png"\r\nContent-Type: image/png\r\n\r\n\x89PNG', body)
        self.assertIn("with 1 image(s)", out.getvalue())

    def test_an_image_needs_no_text(self):
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG))}
        with _env(routes) as (_out, _err, _calls, forms):
            specs_cli.add_bug_comment("proj", "1", "", images=[self.png])
        self.assertIn(b'name="body"\r\n\r\n\r\n', forms[0][3])

    def test_no_image_still_needs_text_and_uses_the_old_endpoint(self):
        with _env({}) as (_out, err, _calls, _forms):
            with self.assertRaises(SystemExit):
                specs_cli.add_bug_comment("proj", "1", "")
        self.assertIn("comment body is required", err.getvalue())
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG)),
                  ("POST", "/bugs/b1/comments"): (201, json.dumps({"id": "c1"}))}
        with _env(routes) as (_out, _err, calls, forms):
            specs_cli.add_bug_comment("proj", "1", "Plain text")
        self.assertEqual(forms, [])
        self.assertEqual(calls[-1][:2], ("POST", f"{API}/bugs/b1/comments"))

    def test_a_file_that_is_not_an_image_is_refused_before_anything_is_sent(self):
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG))}
        with _env(routes) as (_out, err, _calls, forms):
            with self.assertRaises(SystemExit):
                specs_cli.add_bug_comment("proj", "1", "text", images=[self.pdf])
        self.assertEqual(forms, [])
        self.assertIn("images only", err.getvalue())

    def test_edit_adds_images_with_a_patch(self):
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG))}
        with _env(routes, multipart=(200, json.dumps({"id": "c1", "attachments": [IMAGE]}))) as (out, _err, _calls, forms):
            specs_cli.edit_bug_comment("proj", "1", "c1", "Now with a picture", images=[self.png])
        self.assertEqual(forms[0][:2], ("PATCH", f"{API}/items/b1/comments/c1"))
        self.assertIn("1 image(s) added", out.getvalue())

    def test_a_service_that_drops_the_images_is_reported(self):
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG))}
        with _env(routes, multipart=(200, json.dumps({"id": "c1"}))) as (_out, err, _calls, _forms):
            with self.assertRaises(SystemExit):
                specs_cli.edit_bug_comment("proj", "1", "c1", "text", images=[self.png])
        self.assertIn("did not keep the images", err.getvalue())

    def test_the_list_shows_each_comments_images(self):
        comment = {"id": "c1", "author": "Ada", "authorType": "internal", "body": "Look", "createdAt": "2026-12-16T10:00:00Z"}
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG)),
                  ("GET", "/bugs/b1"): (200, json.dumps({**BUG, "comments": [comment]})),
                  ("GET", "/items/b1/comments?limit=50&offset=0"): (200, json.dumps({"comments": [{**comment, "attachments": [IMAGE]}], "total": 1}))}
        with _env(routes) as (out, _err, _calls, _forms):
            specs_cli.list_bug_comments("proj", "1")
        self.assertIn("image: shot.png  [attachment: a1]", out.getvalue())

    def test_the_list_still_prints_against_a_service_without_comment_images(self):
        comment = {"id": "c1", "author": "Ada", "authorType": "internal", "body": "Look", "createdAt": "2026-12-16T10:00:00Z"}
        routes = {("GET", "/projects/proj/bugs/by-number/1"): (200, json.dumps(BUG)),
                  ("GET", "/bugs/b1"): (200, json.dumps({**BUG, "comments": [comment]})),
                  ("GET", "/items/b1/comments?limit=50&offset=0"): (404, "<!DOCTYPE html>")}
        with _env(routes) as (out, _err, _calls, _forms):
            specs_cli.list_bug_comments("proj", "1")
        self.assertIn("Look", out.getvalue())
        self.assertNotIn("image:", out.getvalue())


if __name__ == "__main__":
    unittest.main()
