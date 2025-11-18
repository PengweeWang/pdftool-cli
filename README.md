# pdftool-cli

pdftool-cli is a lightweight command-line PDF processing tool that supports common operations such as merging, splitting, extracting, image-to-PDF conversion (img2pdf), and vector graphics-to-PDF conversion (vec2pdf). Built on `PyPDF2` and `Pillow`, this tool is suitable for use in scripting and batch processing scenarios.

## Features



- **Merge**: Combine multiple PDFs into a single file.

- **Split**: Split a PDF into multiple files by pages or page ranges.

- **Extract**: Extract pages, text, or images from a PDF (depending on implementation).

- **Image to PDF**: Convert images (e.g., PNG/JPEG) to single-page or multi-page PDFs.

- **Vector to PDF**: Convert vector graphics (requires `inkscape` installation) to PDF.

## Installation

Install locally using pip (virtual environment recommended):



```
pip install .
```

Or install in editable mode for development:



```
pip install -e .
```

To use the vector graphics to PDF feature, install `inkscape` and add it to your system environment variables.

## Quick Start



* Merge multiple PDFs



```
pdftool merge -o merged.pdf input1.pdf input2.pdf
```



* Split a PDF (by pages or ranges)



```
pdftool split -o out\_dir input.pdf --pages 1-3,5
```



* Extract pages to a new PDF



```
pdftool extract -p 2-4 -o excerpt.pdf input.pdf
```



* Convert images to PDF



```
pdftool img2pdf -o pics.pdf img1.jpg img2.png
```

For detailed parameters and options, use `pdftool --help` or `pdftool <command> --help`.

## Contribution

Issues and pull requests are welcome. Please explain the purpose of changes in PRs and include necessary tests or use cases.

## License

MIT
