# Third-party licences

heicreader is MIT (LICENSE in the repository root). The helper program it ships is built
from the code below, and its licence texts are in this folder. Every one of them is a
permissive licence: none is the GPL or the LGPL.

| Component | Licence | Text |
| --- | --- | --- |
| ebitengine/purego, which calls the libraries of macOS and Linux from Go | Apache-2.0 | purego-LICENSE.txt |
| The Go runtime and standard library, compiled into the helper | BSD-3-Clause | go-LICENSE.txt |

The helper has no HEVC decoder in it. It asks the operating system: ImageIO on macOS, the
Windows Imaging Component on Windows, and on Linux the libheif the computer has installed.
None of those are shipped here.
