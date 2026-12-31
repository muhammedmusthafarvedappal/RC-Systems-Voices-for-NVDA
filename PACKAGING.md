# How this build was assembled

**Name.** The add-on is called RC Systems: that is what NVDA shows in the
synthesizer list, what the .nvda-addon file is called and what this source
folder is called. The driver's own module is still `synthDrivers/rc8650`,
because NVDA imports a synthesizer driver by its folder name and the emulator's
settings keys (`rc8650`) are the library's, not this build's. Renaming those
would change where the firmware and dictionaries are looked for.

This is the `nvda/` add-on from `github.com/RetroBunn/librc8650` at commit
`67a672d12f7d6eb3273fb03710ed325809455963` (0.4.0, 17 Nov 2026), GPL-3.0-or-later.
The driver, the two global plugins, the emulator and the dictionary layer are
upstream and unmodified. Five things were added or changed:

1. **The DLLs.** Upstream ships no binaries; `synthDrivers/rc8650/rc8650_64.dll`
   and `rc8650_32.dll` here are compiled from the same tree. Their only imports
   are KERNEL32.dll and msvcrt.dll, both of which every supported Windows
   carries, so there is no runtime for the user to install. (Upstream's own
   mingw builds link against the UCRT instead; either is a system DLL.)
2. **A firmware image.** `synthDrivers/rc8650/rc8660-v3.44-m1.srec`, converted
   from RC Systems' own RCStudio files (see below). Upstream's `build_addon.sh`
   leaves images out by default, because the firmware is RC Systems' code; it
   has a `--with-firmware` mode for exactly this kind of personal build.
3. **The manifest.** Version 0.1, this build's author and URL, and a
   description that says the firmware is included.
4. **The help page.** The paragraph saying no firmware is distributed is
   replaced by one saying where this build's image came from, and a Developer
   block is added.
5. **The licence.** The GPL-3.0 text is included as `LICENSE.txt`, beside
   upstream's `synthDrivers/rc8650/NOTICE.txt`.

`build.py` in this directory performs 2, 3, 4 and 5 on a copy of the upstream
`nvda/` directory; the DLLs in step 1 are placed by hand because they are build
output.

## Reproducing it

```
# the emulator core: stock GDB 14.2, patched
curl -LO https://ftp.gnu.org/gnu/gdb/gdb-14.2.tar.xz
tar xf gdb-14.2.tar.xz
(cd gdb-14.2 && patch -p1 < librc8650/sim/rc865x-sim.patch)

# the library and the command-line renderer, for a Linux check
make -C librc8650

# the Windows DLLs, with mingw-w64 cross compilers
make -C librc8650 win64 win32

# the firmware images, from RC Systems' RCStudio installer
python3 librc8650/tools/rcstudio2srec.py --all <RCStudio>/Bin -o firmware/
```

The cross compilers used were the musl.cc static toolchains
(`x86_64-w64-mingw32-cross` and `i686-w64-mingw32-cross`), which provide the
`x86_64-w64-mingw32-gcc` and `i686-w64-mingw32-gcc` names the Makefile expects.

## The firmware, and where it comes from

RC Systems publishes RCStudio, its free development software for the RC8650 and
RC8660 chipsets, at <https://rcsys.com/dnlds.htm>. The installer is Inno Setup
5.5.6 and carries twelve firmware containers in `RCStudio/Bin`, six pairs. The
repository's own converter turns each pair into a loadable S-record:

```
python3 tools/rcstudio2srec.py --all <RCStudio>/Bin -o firmware/
```

which produces:

    rc8650-v2.60-m1.srec   rc8650-v2.60-m2.srec   rc8650-v2.60-m4.srec
    rc8650-v2.60-m7.srec   rc8650-v2.60-m8.srec   rc8660-v3.44-m1.srec

The image bundled in the add-on is the last one, made from RCStudio's
`m$1a6c3f` and `m$12a73d`. `rc8650say --chip-id` reads back
`37 0e 01 05 27 02 44 03`: flash id `37 0e`, model 1, family 5, BIOS 2.27,
firmware 3.44. The other five are in the `firmware-images` folder of the zip
this build was delivered in.

These images are RC Systems' code, published inside RCStudio and not licensed
for redistribution. Treat this package as a personal build.

## What was checked

* `make` builds cleanly on Linux; `make win64 win32` produces a PE32+ x86-64
  DLL and a PE32 i386 DLL.
* Upstream's own test suite, `nvda/tests/run.sh`, with
  `FIRMWARE_DIR` pointing at all six images: 0 failures. That covers the
  driver's import under NVDA's API stubs, the dictionary layer, and for every
  image the chip identity, the voice list, the formant and rate ranges, index
  reporting, and that all voices sound different.
* `rc8650say` on the bundled image renders 11.5 seconds of speech
  (`rc8660-sample.wav` in the delivery zip).
* The packaged driver, staged with the host library as its DLL and an **empty**
  NVDA config directory, finds the bundled image (`catalog` lists
  "RC8660 firmware 3.44, model 1"), chooses it, and loads. That is the case
  that decides whether the synthesizer appears in NVDA's list at all: with no
  image it does not, which is upstream's documented behaviour and the reason
  the image is bundled.

Not checked: anything inside NVDA on Windows. The DLLs were never loaded by a
Windows process here, and the settings panels were not opened.
