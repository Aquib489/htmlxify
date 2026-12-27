"""
Setup script for htmlxify - Token-Efficient Markup Language Compiler
Allows installation via: pip install .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme = Path('README.md')
long_description = readme.read_text(encoding='utf-8') if readme.exists() else ''

# Read LICENSE
license_file = Path('LICENSE')
license_text = license_file.read_text(encoding='utf-8') if license_file.exists() else ''

setup(
    name='htmlxify',
    version='1.0.9',
    description='htmlxify - Token-efficient markup language that compiles to HTML, CSS, and JavaScript. Less code, faster builds.',
    long_description=long_description,
    long_description_content_type='text/markdown',
    
    author='Aquib489',
    author_email='aquib.gaming9@gmail.com',
    url='https://pypi.org/project/htmlxify/',
    project_urls={
        'Homepage': 'https://pypi.org/project/htmlxify/',
        'Repository': 'https://github.com/Aquib489/htmlxify',
        'Issues': 'https://github.com/Aquib489/htmlxify/issues',
    },
    
    # Package discovery
    packages=find_packages(exclude=['tests', 'tests.*']),
    
    # Include non-Python files
    package_data={
        'htmlxify.parser': ['grammar.lark'],
    },
    
    # Include license and readme
    license_files=('LICENSE',),
    
    # Dependencies
    install_requires=[
        'lark>=1.1.9,<2',
        'tinycss2>=1.2.1,<2',
        'cssbeautifier>=1.15.4,<2',
    ],
    extras_require={
        'lsp': ['pygls==1.3.0', 'lsprotocol==2023.0.1'],
        'dev': ['pytest>=7.4', 'pytest-cov>=4.1', 'black', 'mypy'],
    },
    
    # Command-line scripts
    entry_points={
        'console_scripts': [
            'htmlxify=htmlxify.cli:main',
            'htmlxify-lsp=language_server.server:start_server',
        ],
    },
    
    # Metadata
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Compilers',
        'License :: OSI Approved :: GNU General Public License v3 (GPLv3)',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    
    keywords='html compiler web markup transpiler htmlxify token-efficient ai llm dsl',
    
    python_requires='>=3.8',
    
)
