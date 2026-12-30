# AT-0015 (DEC-0040) generated module, edition F1DOE (IO-ADAPTER); not DLR code.
"""Pure-Python (lxml) stand-in for the subset of the TiXI 2.2.4 C library that AeroTESS's ctypes wrapper
aerotess/core/Lib/TIXI/tixi.py calls on the export path. An instance replaces the loaded DLL in `tixi.libs['TIXI']`, so
the wrapper functions (openTIXI, checkElement, buildTree, addText, setText, saveXML, closeXML) run with their own
logic and only the C calls are emulated.

Emulated calls and their TiXI 2.2.4 semantics (tixi.h of TIXI 2.2.4 in the originals, SHA-256 3ba70390...f7b, [VS];
return codes from the ReturnCode enum of the same header):
  tixiOpenDocument(xmlFilename, handle*)            parse the file; SUCCESS 0, NOT_WELL_FORMED 3, OPEN_FAILED 13.
                                                    Blank text nodes are dropped (libxml2 keepBlanks off), which
                                                    is what makes the save re-indent the file [INF from the
                                                    archived toolOutput.xml: 2-space indentation after a 4-space
                                                    generateDS export].
  tixiCheckElement(handle, elementPath)             SUCCESS if the XPath selects an element; ELEMENT_NOT_FOUND 8
                                                    if it selects nothing; INVALID_XPATH 7; INVALID_HANDLE 6.
                                                    More than one node: ELEMENT_PATH_NOT_UNIQUE 18; a non-element
                                                    node: NOT_AN_ELEMENT 11 (not listed in the header for this
                                                    call [UV]; never reached by the archived cases).
  tixiCreateElement(handle, parentPath, name)       append an empty child to the unique parent element;
                                                    INVALID_XML_NAME 2, ELEMENT_NOT_FOUND 8, ELEMENT_PATH_NOT_UNIQUE
                                                    18, ALREADY_SAVED 17. AeroTESS's buildTree passes a fourth
                                                    argument (0), which the C cdecl call ignores; so does this one.
  tixiAddTextElement(handle, parentPath, name, text) as tixiCreateElement, with text content (None: empty).
  tixiUpdateTextElement(handle, elementPath, text)  replace the text of the unique element; FAILED 1 if it has
                                                    element children.
  tixiSaveDocument(handle, xmlFilename)             write '<?xml version="1.0" encoding="utf-8"?>' and the tree,
                                                    indented by two spaces per level, LF line ends (libxml2
                                                    xmlSaveFormatFileEnc(..., "utf-8", 1) [INF from the archived
                                                    files]); marks the document saved (later additions return
                                                    ALREADY_SAVED, per the header).
  tixiCloseDocument(handle)                         forget the document; INVALID_HANDLE 6 if unknown.
Handles are ctypes c_int objects passed by reference (byref) or by value, as in the wrapper. Paths and texts may be
str, bytes or c_char_p. Untrusted-XML rule: a document with DOCTYPE or ENTITY is refused (OPEN_FAILED).
"""
import ctypes

from lxml import etree

SUCCESS, FAILED, INVALID_XML_NAME, NOT_WELL_FORMED = 0, 1, 2, 3
INVALID_HANDLE, INVALID_XPATH, ELEMENT_NOT_FOUND = 6, 7, 8
NOT_AN_ELEMENT, OPEN_FAILED, ALREADY_SAVED, ELEMENT_PATH_NOT_UNIQUE = 11, 13, 17, 18
DECLARATION = b'<?xml version="1.0" encoding="utf-8"?>\n'


def _text(x):
    if isinstance(x, ctypes.c_char_p):
        x = x.value
    if isinstance(x, bytes):
        return x.decode("utf-8")
    return x


def _handle(h):
    if isinstance(h, ctypes.c_int):
        return h.value
    return int(h)


class TixiLibrary(object):
    """The emulated TiXI 2.2.4 library object (one per process, like the loaded DLL)."""

    def __init__(self):
        self._docs = {}
        self._saved = set()
        self._last = 0

    # -- documents -------------------------------------------------------------------------------------------
    def tixiOpenDocument(self, xmlFilename, handle):
        path = _text(xmlFilename)
        try:
            with open(path, "rb") as f:
                data = f.read()
        except (IOError, OSError):
            return OPEN_FAILED
        if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
            return OPEN_FAILED
        parser = etree.XMLParser(remove_blank_text=True, resolve_entities=False, no_network=True, load_dtd=False,
                                 huge_tree=False)
        try:
            doc = etree.fromstring(data, parser).getroottree()
        except etree.XMLSyntaxError:
            return NOT_WELL_FORMED
        self._last += 1
        self._docs[self._last] = doc
        target = handle._obj if hasattr(handle, "_obj") else handle
        target.value = self._last
        return SUCCESS

    def tixiSaveDocument(self, handle, xmlFilename):
        doc = self._docs.get(_handle(handle))
        if doc is None:
            return INVALID_HANDLE
        try:
            with open(_text(xmlFilename), "wb") as f:
                f.write(DECLARATION + etree.tostring(doc.getroot(), encoding="utf-8", xml_declaration=False,
                                                     pretty_print=True))
        except (IOError, OSError):
            return FAILED
        self._saved.add(_handle(handle))
        return SUCCESS

    def tixiCloseDocument(self, handle):
        h = _handle(handle)
        if h not in self._docs:
            return INVALID_HANDLE
        del self._docs[h]
        self._saved.discard(h)
        return SUCCESS

    # -- elements --------------------------------------------------------------------------------------------
    def _select(self, handle, path):
        doc = self._docs.get(_handle(handle))
        if doc is None:
            return INVALID_HANDLE, None
        try:
            nodes = doc.xpath(_text(path))
        except (etree.XPathError, TypeError, ValueError):
            return INVALID_XPATH, None
        if not isinstance(nodes, list) or not nodes:
            return ELEMENT_NOT_FOUND, None
        if len(nodes) > 1:
            return ELEMENT_PATH_NOT_UNIQUE, None
        if not isinstance(nodes[0], etree._Element) or not isinstance(nodes[0].tag, str):
            return NOT_AN_ELEMENT, None
        return SUCCESS, nodes[0]

    def tixiCheckElement(self, handle, elementPath):
        return self._select(handle, elementPath)[0]

    def _add(self, handle, parentPath, elementName, text, with_text):
        name = _text(elementName)
        code, parent = self._select(handle, parentPath)
        if code != SUCCESS:
            return code
        if _handle(handle) in self._saved:
            return ALREADY_SAVED
        try:
            child = etree.SubElement(parent, name)
        except (ValueError, TypeError):
            return INVALID_XML_NAME
        if with_text and text is not None:
            child.text = _text(text)
        return SUCCESS

    def tixiCreateElement(self, handle, parentPath, elementName, *ignored):
        return self._add(handle, parentPath, elementName, None, False)

    def tixiAddTextElement(self, handle, parentPath, elementName, text):
        return self._add(handle, parentPath, elementName, text, True)

    def tixiUpdateTextElement(self, handle, elementPath, text):
        code, el = self._select(handle, elementPath)
        if code != SUCCESS:
            return code
        if len(el):
            return FAILED
        el.text = _text(text)
        return SUCCESS
