# Third-party components

Teresa Ristow's project contributions in this cleaned source edition are licensed under MIT. The third-party components listed here retain their own licenses. This index records their notices for the current source-only project; the source is shared as a public research demo and the app runs locally.

This source-only candidate imports or separately downloads these components; it does not bundle their Python packages, PDFium/runtime binaries, model weights or font files. Exact license copies are included here as references. If those components are redistributed, preserve their applicable notices and review the exact distributed build. This index is not a blanket clearance for an executable/installer/container distribution.

| Component | Reviewed version | Role | Terms and credit source |
| --- | --- | --- | --- |
| pypdf | 6.21.4 | Runtime PDF parsing | BSD-3-Clause; [copyright, conditions and disclaimer](third_party_licenses/pypdf-LICENSE.txt); [upstream](https://github.com/py-pdf/pypdf/blob/6.21.4/LICENSE) |
| ReportLab | 4.4.9 | Build-only synthetic PDF creation | BSD-style three-clause terms; [full installed notice](third_party_licenses/reportlab-LICENSE.txt); [publisher release](https://pypi.org/project/reportlab/4.4.9/) |
| pypdfium2 | 5.13.0 | Build-only PDF page rendering | Apache-2.0 OR BSD-3-Clause for the Python package; [attribution](third_party_licenses/pypdfium2/ATTRIBUTION.txt), [Apache terms](third_party_licenses/pypdfium2/Apache-2.0.txt), [BSD terms](third_party_licenses/pypdfium2/BSD-3-Clause.txt); [publisher guidance](https://pypdfium2.readthedocs.io/en/stable/readme.html#licensing) |
| Pillow | 13.0.0 observed | ReportLab transitive and image saving for previews | MIT-CMU plus bundled wheel component notices; preserve the [complete installed license](third_party_licenses/Pillow-LICENSE.txt), not only its first paragraph; [upstream](https://github.com/python-pillow/Pillow/blob/13.0.0/LICENSE) |
| charset-normalizer | 3.5.2 observed | ReportLab transitive | MIT; [notice](third_party_licenses/charset-normalizer-LICENSE.txt); [upstream](https://github.com/jawah/charset_normalizer/blob/3.5.2/LICENSE) |
| llama.cpp | b12375 Windows CPU release | Separately downloaded local inference runtime | MIT for llama.cpp; [notice](third_party_licenses/llama.cpp-LICENSE.txt); [upstream](https://github.com/ggml-org/llama.cpp/blob/b12375/LICENSE) |
| LLVM OpenMP | Version bundled with b12375 | Separately downloaded runtime's libomp.dll | Apache-2.0 WITH LLVM-exception and the additional notices in the [bundled license](third_party_licenses/LLVM-OpenMP-LICENSE.txt). This is one identified binary component, not a full runtime binary SBOM. |
| Qwen2.5-1.5B-Instruct-GGUF | revision 91cad51170dc346986eccefdc2dd33a9da36ead9, Q4_K_M | Separately downloaded model weights | Apache-2.0; [pinned license copy](third_party_licenses/Qwen2.5-1.5B-GGUF-LICENSE.txt); [pinned model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/91cad51170dc346986eccefdc2dd33a9da36ead9/README.md) |

## PDFium build notices

The reviewed pypdfium2 Windows x64 wheel includes PDFium plus additional component notices. The exact installed copies are retained below for review. Their coverage is specific to that installed wheel, not all platforms or future versions. If PDFium binaries are redistributed, ship the relevant complete notices with them.

- [abseil.txt](third_party_licenses/pypdfium2/abseil.txt)
- [agg23.txt](third_party_licenses/pypdfium2/agg23.txt)
- [fast_float.txt](third_party_licenses/pypdfium2/fast_float.txt)
- [freetype.txt](third_party_licenses/pypdfium2/freetype.txt)
- [icu.txt](third_party_licenses/pypdfium2/icu.txt)
- [lcms.txt](third_party_licenses/pypdfium2/lcms.txt)
- [libjpeg_turbo.ijg](third_party_licenses/pypdfium2/libjpeg_turbo.ijg)
- [libjpeg_turbo.md](third_party_licenses/pypdfium2/libjpeg_turbo.md)
- [libopenjpeg.txt](third_party_licenses/pypdfium2/libopenjpeg.txt)
- [libpng.txt](third_party_licenses/pypdfium2/libpng.txt)
- [libtiff.txt](third_party_licenses/pypdfium2/libtiff.txt)
- [llvm-libc.txt](third_party_licenses/pypdfium2/llvm-libc.txt)
- [pdfium-binaries.txt](third_party_licenses/pypdfium2/pdfium-binaries.txt)
- [pdfium.txt](third_party_licenses/pypdfium2/pdfium.txt)
- [simdutf.txt](third_party_licenses/pypdfium2/simdutf.txt)
- [zlib.txt](third_party_licenses/pypdfium2/zlib.txt)

The pypdfium2 publisher licenses its documentation/examples separately under CC-BY-4.0. No publisher documentation or example files were identified as vendored in this candidate. Do not copy those materials into the project and label them MIT without their applicable attribution.

## Fonts and generated assets

The reviewed synthetic PDFs use the standard Helvetica/Helvetica-Bold and Times-Roman/Times-Bold PDF font names and contain no embedded font files. The candidate includes no TTF/OTF font binaries. The ReportLab installation includes other font notices, including DarkGarden, but those fonts are not used or distributed by this candidate. Those installation-only notices remain in the separate local review evidence.

Pillow and charset-normalizer are observed installed transitive versions; they are not new pins added to the project requirements. Recheck if dependency resolutions or binary builds change. Python itself is separately installed, not redistributed by this source-only candidate.
