#!/usr/bin/env python3
"""
htmlxify Compiler - Command Line Interface
Usage: htmlxify input.htmlxify [output-dir]
       htmlxify src-dir/ out-dir/        (project mode: compiles every .htmlxify/.htmlx)
"""

import sys
import argparse
from pathlib import Path

from htmlxify.parser.ast_builder import ASTBuilder
from htmlxify.parser.indent_processor import IndentationProcessor
from htmlxify.parser.escape_preprocessor import EscapeBlockPreprocessor
from htmlxify.validator.semantic import SemanticValidator
from htmlxify.generators.html_gen import HTMLGenerator
from htmlxify.generators.css_gen import CSSGenerator
from htmlxify.generators.js_gen import JSGenerator
from htmlxify.utils.directives import resolve_uses, collect_vars, strip_directives
from htmlxify.utils.server_logic import ServerLogicPreprocessor

# Directories that hold partials/components rather than compilable pages
_PARTIAL_DIR_NAMES = {'partials', '_partials', 'components', 'node_modules', '.git'}


def _compile_file(input_path: Path, output_dir: Path, quiet: bool, verbose: bool) -> bool:
    """Compile a single .htmlxify/.htmlx file. Returns True on success."""
    def log(msg):
        if not quiet:
            print(msg)

    if input_path.suffix not in ['.htmlx', '.htmlxify']:
        print(f"⚠️  Warning: File extension should be .htmlx or .htmlxify")

    try:
        source = input_path.read_text(encoding='utf-8')
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

    log(f"\n🔨 Compiling {input_path.name}...\n")

    try:
        # Step 0: Preprocess escape/raw blocks, then compile-time @if/@each
        escape_preprocessor = EscapeBlockPreprocessor()
        processed_source = escape_preprocessor.preprocess(source)
        processed_source = ServerLogicPreprocessor().preprocess(processed_source)

        # Step 1: Parse
        if verbose:
            print("Step 1/7: Parsing...")

        ast_builder = ASTBuilder(processed_source, input_path.name)
        ast = ast_builder.parse()
        log("✓ Parsing complete")

        # Step 1.5: Restore escape/raw block content
        ast = escape_preprocessor.restore_escape_content(ast)

        # Step 2: Process indentation
        if verbose:
            print("Step 2/7: Processing indentation...")

        indent_processor = IndentationProcessor()
        ast = indent_processor.process(ast)
        log("✓ Indentation processed")

        # Step 2.5: Directives - resolve use() partials, collect set() vars, strip both
        ast = resolve_uses(ast, input_path.parent)
        ast['vars'] = collect_vars(ast)
        ast = strip_directives(ast)

        # Step 3: Validate
        if verbose:
            print("Step 3/7: Validating...")

        validator = SemanticValidator(ast, input_path.name)
        if not validator.validate():
            return False
        log("✓ Validation complete")

        # Step 4: Create output directory
        output_dir.mkdir(exist_ok=True, parents=True)

        # Step 5: Generate HTML
        if verbose:
            print("Step 5/7: Generating HTML...")

        html_gen = HTMLGenerator(ast, input_path.name)
        html, source_map = html_gen.generate()

        out_stem = input_path.stem  # strips .htmlx or .htmlxify correctly

        html_path = output_dir / f'{out_stem}.html'
        html_path.write_text(html, encoding='utf-8')

        # Write source map
        source_map_path = output_dir / f'{out_stem}.html.map'
        source_map_path.write_text(source_map, encoding='utf-8')

        log(f"✓ Generated {html_path}")

        # Step 6: Generate CSS
        if verbose:
            print("Step 6/7: Generating CSS...")

        css_gen = CSSGenerator(ast)
        css = css_gen.generate()

        css_path = output_dir / f'{out_stem}.css'
        css_path.write_text(css, encoding='utf-8')
        log(f"✓ Generated {css_path}")

        # Step 7: Generate JavaScript
        if verbose:
            print("Step 7/7: Generating JavaScript...")

        js_gen = JSGenerator(ast)
        js = js_gen.generate()

        js_path = output_dir / f'{out_stem}.js'
        js_path.write_text(js, encoding='utf-8')
        log(f"✓ Generated {js_path}")

        log("\n✅ Compilation successful!\n")
        return True

    except KeyboardInterrupt:
        print("\n\n⚠️  Compilation cancelled by user")
        return False

    except Exception as e:
        print(f"\n❌ Compilation failed: {e}")
        if verbose:
            import traceback
            traceback.print_exc()
        return False


def _iter_project_files(root: Path):
    """Yield compilable files under a project directory, skipping partial dirs."""
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.suffix not in ('.htmlx', '.htmlxify'):
            continue
        if path.name.startswith('_'):
            continue
        if any(part in _PARTIAL_DIR_NAMES for part in path.relative_to(root).parts[:-1]):
            continue
        yield path


def main():
    """Main entry point"""
    # Ensure emoji/symbols in output don't crash on non-UTF-8 consoles (e.g. Windows cp1252)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        description='htmlxify Compiler',
        epilog='Example: htmlxify index.htmlxify dist/  |  htmlxify src/ dist/ (project mode)'
    )

    parser.add_argument(
        'input',
        help='Input .htmlxify/.htmlx file or project directory'
    )

    parser.add_argument(
        'output',
        nargs='?',
        default='dist',
        help='Output directory (default: dist)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='htmlxify Compiler 1.4.0'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose output'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress progress output (errors are still shown)'
    )

    args = parser.parse_args()
    quiet, verbose = args.quiet, args.verbose

    input_path = Path(args.input)
    output_dir = Path(args.output)

    if not input_path.exists():
        print(f"❌ Error: '{args.input}' not found")
        sys.exit(1)

    # Project mode: compile every page in a directory
    if input_path.is_dir():
        files = list(_iter_project_files(input_path))
        if not files:
            print(f"❌ No .htmlxify/.htmlx files found in '{args.input}'")
            sys.exit(1)
        if not quiet:
            print(f"\n📁 Project mode: {len(files)} file(s) in {input_path}")
        failures = 0
        for f in files:
            if not _compile_file(f, output_dir, quiet, verbose):
                failures += 1
        if failures:
            print(f"\n❌ {failures}/{len(files)} file(s) failed")
            sys.exit(1)
        if not quiet:
            print(f"\n✅ Project build complete: {len(files)} file(s) -> {output_dir}")
        return

    if not _compile_file(input_path, output_dir, quiet, verbose):
        sys.exit(1)


if __name__ == '__main__':
    main()
