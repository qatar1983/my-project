@echo off
REM MarkItDown Converter - Windows Batch Wrapper
REM Usage: markitdown_convert.bat [files...] [-o output_dir]

python "%~dp0markitdown_converter.py" %*
