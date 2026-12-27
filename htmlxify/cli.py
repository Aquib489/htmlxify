#!/usr/bin/env python3
"""
htmlxify Compiler - Command Line Interface
Usage: htmlxify input.htmlxify [output-dir]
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
        epilog='Example: htmlxify index.htmlxify dist/'
    )
    
    parser.add_argument(
        'input',
        help='Input .htmlxify file to compile'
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
        version='htmlxify Compiler 1.0.8'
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
    
    def log(msg):
        if not args.quiet:
            print(msg)
    
    # Validate input file
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"❌ Error: File '{args.input}' not found")
        sys.exit(1)
    
    if input_path.suffix not in ['.htmlx', '.htmlxify']:
        print(f"⚠️  Warning: File extension should be .htmlx or .htmlxify")
    
    # Read source
    try:
        source = input_path.read_text(encoding='utf-8')
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)
    
    log(f"\n🔨 Compiling {input_path.name}...\n")
    
    try:
        # Step 0: Preprocess escape blocks
        escape_preprocessor = EscapeBlockPreprocessor()
        processed_source = escape_preprocessor.preprocess(source)
        
        # Step 1: Parse
        if args.verbose:
            print("Step 1/7: Parsing...")
        
        ast_builder = ASTBuilder(processed_source, input_path.name)
        ast = ast_builder.parse()
        log("✓ Parsing complete")
        
        # Step 1.5: Restore escape block content
        ast = escape_preprocessor.restore_escape_content(ast)
        
        # Step 2: Process indentation
        if args.verbose:
            print("Step 2/7: Processing indentation...")
        
        indent_processor = IndentationProcessor()
        ast = indent_processor.process(ast)
        log("✓ Indentation processed")
        
        # Step 3: Validate
        if args.verbose:
            print("Step 3/7: Validating...")
        
        validator = SemanticValidator(ast, input_path.name)
        if not validator.validate():
            sys.exit(1)
        log("✓ Validation complete")
        
        # Step 4: Create output directory
        output_dir = Path(args.output)
        output_dir.mkdir(exist_ok=True, parents=True)
        
        # Step 5: Generate HTML
        if args.verbose:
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
        if args.verbose:
            print("Step 6/7: Generating CSS...")
        
        css_gen = CSSGenerator(ast)
        css = css_gen.generate()
        
        css_path = output_dir / f'{out_stem}.css'
        css_path.write_text(css, encoding='utf-8')
        log(f"✓ Generated {css_path}")
        
        # Step 7: Generate JavaScript
        if args.verbose:
            print("Step 7/7: Generating JavaScript...")
        
        js_gen = JSGenerator(ast)
        js = js_gen.generate()
        
        js_path = output_dir / f'{out_stem}.js'
        js_path.write_text(js, encoding='utf-8')
        log(f"✓ Generated {js_path}")
        
        log("\n✅ Compilation successful!\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Compilation cancelled by user")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ Compilation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
