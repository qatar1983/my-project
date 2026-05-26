#!/usr/bin/env python3
"""Batch file-to-markdown converter using markitdown."""

import argparse
import os
import sys
import glob
from pathlib import Path
from markitdown import MarkItDown

SUPPORTED_EXTENSIONS = {
    ".pdf", ".docx", ".xlsx", ".xls", ".pptx", ".ppt",
    ".html", ".htm", ".txt", ".csv", ".json", ".xml",
    ".yaml", ".yml", ".md", ".rst", ".epub", ".zip",
    ".wav", ".mp3", ".png", ".jpg", ".jpeg", ".gif",
    ".bmp", ".tiff", ".svg", ".ipynb",
}

def convert_file(input_path: str, output_dir: str | None, keep_data_uris: bool) -> str:
    """Convert a single file to markdown."""
    md = MarkItDown(keep_data_uris=keep_data_uris)
    result = md.convert(input_path)
    
    out_path = Path(output_dir) if output_dir else Path(input_path).parent
    out_path.mkdir(parents=True, exist_ok=True)
    
    output_file = out_path / f"{Path(input_path).stem}.md"
    output_file.write_text(result.text_content, encoding="utf-8")
    return str(output_file)

def main():
    parser = argparse.ArgumentParser(
        description="Convert files to markdown using markitdown",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python markitdown_converter.py document.pdf
  python markitdown_converter.py *.docx
  python markitdown_converter.py folder/ -o output/
  python markitdown_converter.py "C:\\path\\to\\file.xlsx" --keep-data-uris
        """
    )
    parser.add_argument("files", nargs="+", help="Input file(s) or glob patterns")
    parser.add_argument("-o", "--output-dir", help="Output directory (default: same as input)")
    parser.add_argument("--keep-data-uris", action="store_true", help="Keep base64 images in output")
    
    args = parser.parse_args()
    
    # Expand glob patterns
    input_files = []
    for pattern in args.files:
        matched = glob.glob(pattern)
        if matched:
            input_files.extend(matched)
        elif os.path.isfile(pattern):
            input_files.append(pattern)
        else:
            print(f"Warning: No files found matching '{pattern}'", file=sys.stderr)
    
    if not input_files:
        print("Error: No input files found.", file=sys.stderr)
        sys.exit(1)
    
    # Filter supported files
    valid_files = []
    for f in input_files:
        ext = Path(f).suffix.lower()
        if ext in SUPPORTED_EXTENSIONS:
            valid_files.append(f)
        else:
            print(f"Skipping unsupported format: {f} ({ext})", file=sys.stderr)
    
    if not valid_files:
        print("Error: No supported files to convert.", file=sys.stderr)
        sys.exit(1)
    
    print(f"Converting {len(valid_files)} file(s)...")
    
    success = 0
    failed = 0
    for filepath in valid_files:
        try:
            output_file = convert_file(filepath, args.output_dir, args.keep_data_uris)
            print(f"  ✓ {filepath} -> {output_file}")
            success += 1
        except Exception as e:
            print(f"  ✗ {filepath}: {e}", file=sys.stderr)
            failed += 1
    
    print(f"\nDone: {success} succeeded, {failed} failed")

if __name__ == "__main__":
    main()
