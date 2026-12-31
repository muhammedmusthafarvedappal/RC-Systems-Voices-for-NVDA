#!/usr/bin/env python3
"""Build the RC Systems NVDA add-on at version 0.1, firmware included.

Starts from the nvda/ directory of github.com/RetroBunn/librc8650 (GPL-3.0-or-later,
RetroBunn) and changes five things:

  * the two DLLs built from the same source tree are placed in
    synthDrivers/rc8650/, where the driver loads them;
  * the RC8660 v3.44 firmware image, converted from RC Systems' own RCStudio
    files by tools/rcstudio2srec.py, is placed in synthDrivers/rc8650/, where
    the driver looks beside itself for an image. Without an image the driver
    reports itself unavailable and never appears in NVDA's synthesizer list;
  * the manifest carries version 0.1, this build's author and URL, and says the
    firmware is included;
  * the help page's "the firmware is not distributed" paragraph is replaced
    with one that says where this build's image came from, and a Developer
    block is added;
  * the GPL-3.0 text is included as LICENSE.txt.

The driver, the global plugins and the library are otherwise untouched.
"""

import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "/tmp/rcbuild/librc8650/nvda"
LIBS = "/tmp/rcbuild/librc8650"
FW = "/tmp/rcbuild/firmware/rc8660-v3.44-m1.srec"
LICENSE = "/tmp/rcbuild/librc8650/LICENSE"
ADDON = os.path.join(HERE, "addon")
OUT = os.path.join(HERE, "rc8650-0.1.nvda-addon")

MANIFEST = '''name = rc8650
summary = "RC Systems"
description = """Speech synthesizer driver for an emulated RC Systems RC8650 or RC8660: the chip's own firmware running on an emulated Renesas M16C, producing the PCM its D/A converter would have produced. This is the chip inside the DoubleTalk PC (RC8650) and the TripleTalk USB (RC8660). The RC8660 v3.44 firmware is included, so it speaks as soon as it is installed; further images can be added in NVDA's settings. Rate, pitch, inflection and volume follow the chip's own commands. This build is RetroBunn's librc8650 add-on repackaged at version 0.1 with the firmware and the compiled DLLs, and it has not been run inside NVDA by its packager."""
author = Muhammed Musthafa R V Edappal
url = https://github.com/muhammedmusthafarvedappal
version = 0.1
docFileName = readme.html
minimumNVDAVersion = 2023.1.0
lastTestedNVDAVersion = 2026.3.0
'''

FW_OLD = '''<p>The firmware image is RC Systems' copyrighted code and is not distributed
with this add-on. Until you supply one, the synthesizer will not appear in
NVDA's list.</p>'''

FW_NEW = '''<p>This build carries one: the RC8660 v3.44 image, which is the TripleTalk
USB's chip, with eleven voices. It is included because without an image the
synthesizer does not appear in NVDA's list at all. Where it came from: RC
Systems' own RCStudio, the free development software on rcsys.com, ships the
firmware containers for both chipsets; <code>tools/rcstudio2srec.py</code> in
the librc8650 source turns each pair into a loadable image. The RC8660 image in
this package is the one that converter makes from RCStudio's
<code>m$1a6c3f</code> and <code>m$12a73d</code>, and it reports itself as
firmware 3.44, BIOS 2.27.

These images are RC Systems' code. RC Systems publishes them inside RCStudio
and has not licensed them for redistribution, so treat this package as a
personal build, not something to hand on. The other five images RCStudio
carries, four more RC8650 v2.60 builds and the RC8650 reference build, are in
the <code>firmware-images</code> folder of the zip this add-on came in; add any
of them with <strong>Add image</strong> in the RC8650 firmware settings.</p>'''

DEV = '''<h2>Developer</h2>
<p>Muhammed Musthafa R V Edappal</p>
<ul>
<li>GitHub: <a href="https://github.com/muhammedmusthafarvedappal">https://github.com/muhammedmusthafarvedappal</a></li>
<li>Telegram: <a href="https://t.me/nvda11blindsexp11">https://t.me/nvda11blindsexp11</a></li>
<li>Email: <a href="mailto:muhammedmuthu888@gmail.com">muhammedmuthu888@gmail.com</a></li>
</ul>
<p>The emulator, the driver and this add-on are librc8650 by RetroBunn, published at <a href="https://github.com/RetroBunn/librc8650">github.com/RetroBunn/librc8650</a> under the GPL, version 3 or later. This build repackages it at version 0.1 with the firmware and the compiled DLLs.</p>

'''


def main():
    for path in (SRC, LIBS, FW, LICENSE):
        if not os.path.exists(path):
            sys.exit("missing %s" % path)

    if os.path.isdir(ADDON):
        shutil.rmtree(ADDON)
    shutil.copytree(SRC, ADDON,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.srec",
                                                  "*.srec.gz", "*.nvda-addon", "tests",
                                                  "README.md", "build_addon.sh"))

    driver = os.path.join(ADDON, "synthDrivers", "rc8650")
    for name in ("rc8650_64.dll", "rc8650_32.dll"):
        shutil.copy2(os.path.join(LIBS, name), os.path.join(driver, name))
    shutil.copy2(FW, os.path.join(driver, os.path.basename(FW)))

    with open(os.path.join(ADDON, "manifest.ini"), "w", encoding="utf-8") as f:
        f.write(MANIFEST)

    doc = os.path.join(ADDON, "doc", "en", "readme.html")
    with open(doc, encoding="utf-8") as f:
        html = f.read()
    if FW_OLD not in html:
        sys.exit("the paragraph this build replaces is not in the help page")
    html = html.replace(FW_OLD, FW_NEW, 1)
    html = html.replace("</body>", DEV + "</body>", 1)
    with open(doc, "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy2(LICENSE, os.path.join(ADDON, "LICENSE.txt"))

    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(ADDON):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in sorted(files):
                if name.endswith((".pyc", ".pyo")):
                    continue
                full = os.path.join(root, name)
                rel = os.path.relpath(full, ADDON)
                z.write(full, rel.replace(os.sep, "/"))
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
