"""Whether two Office files (docx, pptx, xlsx) hold the same document.

SharePoint writes its own metadata into an Office file it stores: a content
type schema and property values under `customXml/`, `ContentTypeId` in
`docProps/custom.xml`, and leftovers under `[trash]/`. An attachment pulled into
a SharePoint-synced folder therefore never keeps the size the service has for
it. This compares every part of the two packages except that metadata and the
saved-at time.

False whenever anything is in doubt; the caller then treats the files as
different. Stdlib only, no import of `specs-cli.py`.
"""

import io
import os
import re
import zipfile

OFFICE_EXTS = {".docx", ".pptx", ".xlsx", ".docm", ".pptm", ".xlsm"}

# Refuse to unpack more than this from one file.
_MAX_UNPACKED = 300 * 1024 * 1024

# The patterns below stop at the next `<`, so a scan is linear in the part's size
# however the part is built.
_ITEM = re.compile(r"^customXml/item(\d+)\.xml$")
_ROOT = re.compile(rb"<(?![?!])[^<>]*>")
_SHAREPOINT_ROOTS = (
    (re.compile(rb"^<(?:\w+:)?contentTypeSchema\b"), b"http://schemas.microsoft.com/office/2006/metadata/contentType"),
    (re.compile(rb"^<(?:\w+:)?properties\b"), b"http://schemas.microsoft.com/office/2006/metadata/properties"),
    (re.compile(rb"^<FormTemplates\b"), b"http://schemas.microsoft.com/sharepoint/v3/contenttype/forms"),
)
_PROPERTY = re.compile(rb"<property\b[^<>]*>")
_SHAREPOINT_NAME = re.compile(rb'\bname="(?:ContentTypeId|MediaServiceImageTags)"')
_PROPERTY_END = b"</property>"
_MODIFIED = re.compile(rb"<dcterms:modified\b[^<>]*>[^<]*</dcterms:modified>")
_TYPE_ENTRY = re.compile(rb"<(?:Default|Override)\b[^<>]*>")
_PART_NAME = re.compile(rb'PartName="/([^"]*)"')
_REL_ENTRY = re.compile(rb"<Relationship\b[^<>]*>")
_REL_TARGET = re.compile(rb'Target="([^"]*)"')
_LEADING_DIRS = re.compile(rb"^(?:\.\./|/)+")


def is_office(filename):
    return os.path.splitext(filename)[1].lower() in OFFICE_EXTS


def same_content(a, b):
    """True when the two files (bytes) are the same document."""
    try:
        parts = _document_parts(a)
        return any(n.startswith(("word/", "ppt/", "xl/")) for n in parts) and parts == _document_parts(b)
    except Exception:  # any malformed or unusual package: not known to be the same
        return False


def _is_sharepoint_item(data):
    root = _ROOT.search(data)
    root = root.group(0) if root else b""
    return any(tag.match(root) and namespace in root for tag, namespace in _SHAREPOINT_ROOTS)


def _read(z, info, limit):
    """One entry, counted as it is unpacked: the sizes a zip states can be false."""
    if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        raise ValueError("unsupported compression")
    out = bytearray()
    with z.open(info) as f:
        while chunk := f.read(65536):
            out += chunk
            if len(out) > limit:
                raise ValueError("too large to compare")
    return bytes(out)


def _without_sharepoint_properties(data):
    *properties, rest = data.split(_PROPERTY_END)
    out = []
    for p in properties:
        tag = _PROPERTY.search(p)
        if tag and _SHAREPOINT_NAME.search(tag.group(0)) and b"<property" not in p[tag.end():]:
            out.append(p[:tag.start()])
        else:
            out.append(p + _PROPERTY_END)
    return b"".join(out) + rest


def _document_parts(content):
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        infos = [i for i in z.infolist() if not i.is_dir()]
        if len({i.filename for i in infos}) != len(infos):
            raise ValueError("duplicate zip entry")
        parts = {}
        left = _MAX_UNPACKED
        for i in infos:
            parts[i.filename] = _read(z, i, left)
            left -= len(parts[i.filename])

    dropped = {n for n in parts if n.startswith("[trash]/")}
    for name, data in parts.items():
        item = _ITEM.match(name)
        if item and _is_sharepoint_item(data):
            n = item.group(1)
            dropped |= {name, f"customXml/itemProps{n}.xml", f"customXml/_rels/item{n}.xml.rels"}
    if "docProps/custom.xml" in parts:
        kept = _without_sharepoint_properties(parts["docProps/custom.xml"])
        parts["docProps/custom.xml"] = kept
        if b"<property " not in kept:
            dropped.add("docProps/custom.xml")
    if "docProps/core.xml" in parts:
        parts["docProps/core.xml"] = _MODIFIED.sub(b"", parts["docProps/core.xml"])

    parts = {n: d for n, d in parts.items() if n not in dropped}

    # The package's own lists of parts name the metadata too.
    for name, data in parts.items():
        if name == "[Content_Types].xml":
            parts[name] = _entries(data, _TYPE_ENTRY, _PART_NAME, dropped)
        elif name.endswith(".rels"):
            parts[name] = _entries(data, _REL_ENTRY, _REL_TARGET, dropped)
    return parts


def _entries(data, entry, ref, dropped):
    out = []
    for e in entry.findall(data):
        m = ref.search(e)
        if not (m and _LEADING_DIRS.sub(b"", m.group(1)).decode("utf-8") in dropped):
            out.append(e)
    return b"\n".join(sorted(out))
