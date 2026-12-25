#!/usr/bin/env python
"""Setup script for the Publication Parser and Obsidian Knowledge Base Generator."""

from setuptools import setup, find_packages
import os

# Read the contents of the README file
with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

# Read the requirements from requirements.txt
def read_requirements(filename):
    requirements = []
    with open(filename, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and not line.startswith("-r"):
                requirements.append(line)
    return requirements

requirements = read_requirements("requirements.txt")
dev_requirements = read_requirements("requirements-dev.txt")

# Get version from src/__init__.py
with open(os.path.join("src", "__init__.py"), encoding="utf-8") as f:
    for line in f:
        if line.startswith("__version__"):
            version = line.split("=")[1].strip().strip('"').strip("'")
            break

setup(
    name="publication-parser",
    version=version,
    description="Parse publications and generate an Obsidian knowledge base",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Publication Parser Team",
    url="https://github.com/docxology/obsidian-construction-from-text",
    packages=find_packages(),
    install_requires=requirements,
    extras_require={"dev": dev_requirements},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.11",
    entry_points={
        "console_scripts": [
            "publication-parser=src.cli:main",
        ],
    },
) 