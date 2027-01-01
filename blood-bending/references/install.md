# Installing Blood

Official source: https://github.com/anomalyco/blood (MIT). Read the installer before running it.

## macOS 15+ (Apple Silicon) and Linux (glibc 2.27+)

```sh
curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.sh -o install.sh
less install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH" && blood --version
```

Needs Clang 16+ (18+ on Linux arm64). WebAssembly also needs `wasm-ld` (`lld` package).

## Windows 10/11 x86-64 (experimental)

```powershell
iwr https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1 -OutFile install.ps1
# read it, then:
powershell -ExecutionPolicy Bypass -File install.ps1 -Version latest
```

It needs no administrator, verifies SHA-256, installs to `%LOCALAPPDATA%\Programs\Blood` and adds
`bin` to the user PATH. It also needs Visual Studio Build Tools (C++) with a Windows SDK, and LLVM.

LLVM: `winget install LLVM.LLVM` asks for administrator. In an unattended session that prompt waits
forever and blocks every other Windows Installer job. Without administrator:

1. Download `clang+llvm-<ver>-x86_64-pc-windows-msvc.tar.zst` from the llvm/llvm-project release and
   compare its SHA-256 with the digest GitHub shows.
2. Extract `bin/clang.exe`, `bin/lld-link.exe`, `bin/wasm-ld.exe`, `bin/LLVM-C.dll` and `lib/clang`
   to a user folder. Windows `tar.exe` refuses the archive ("requires too much memory"); Node can
   decompress it with `zlib.createZstdDecompress({ params: { [ZSTD_d_windowLogMax]: 31 } })` piped
   into `tar -xf -`.
3. Set the user variables `BLOOD_CC` (clang.exe) and `BLOOD_WASM_LD` (wasm-ld.exe).

Open a new terminal afterwards: a running session keeps the old PATH.
