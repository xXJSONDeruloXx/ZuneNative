# Zune native execution probe

This is an ARM32 ABI test for Android. It runs four original functions from each of two Zune Windows CE core libraries. No CPU emulator, firmware patches or kernel boot are involved. It does not implement a player or launch Gemstone.

Use the Zune 30 3.30 (39) Keel nk.bin and the HD 4.5 (114) Pavo NK.bin. The Python tool checks the exact firmware and extracted code hashes. Keep the generated contents of out/ private. Only use the verified sections with the test executable.

```powershell
python extract.py path/to/Keel/nk.bin path/to/Pavo/NK.bin
& "$env:ANDROID_HOME/ndk/27.3.13750724/toolchains/llvm/prebuilt/windows-x86_64/bin/armv7a-linux-androideabi28-clang.cmd" -O2 -marm -fPIE -pie probe.c -o out/probe
```

Copy out/probe, out/classic.text and out/hd.text into a fresh test directory on a device with ARM32 support. Run from that directory under adb shell.

## Device results

Retroid Pocket Nova, Android ARM32 execution on an AArch64 kernel. Both suites passed abs, strlen, wcslen and wcscmp across 240 iterations per firmware. The test maps read-only executable code sections and calls the original export addresses. Tests cover pure functions only. They run as the Android shell user, outside an APK.

The Zune 30 player imports COREDLL, OLE32, XUI, ZAM, ZMedia, ZNet, XmlLite and WMDRM. HD imports ACSAPI, XUI, ZD3D, XmlLite, COREDLL, OLE32, WinInet, WMDRM and FATUTIL. A complete native port needs a CE module loader, import binding, compatible OS services and graphics. Those dependencies are unresolved. The separate ZuneDroid release uses QEMU.
