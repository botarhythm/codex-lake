#!/usr/bin/env python3
"""Estimate source input size, not tokens billed or remaining subscription quota."""
import argparse
import json
import os
from pathlib import Path

SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', 'dist', 'build',
        '.next', 'coverage', '.idea', '.vscode'}
DOCS = {'.md', '.txt', '.rst'}
CODE = {'.py', '.ps1', '.sh', '.js', '.ts', '.tsx', '.jsx', '.go', '.rb', '.rs',
        '.java', '.c', '.h', '.cpp', '.sql', '.yaml', '.yml', '.json', '.toml', '.css', '.html'}


def linked(path):
    return path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction())


def measure(paths):
    seen, files, code_bytes, doc_bytes, skipped, errors = set(), 0, 0, 0, 0, []
    for raw in paths:
        path = Path(raw).absolute()
        if any(part in SKIP for part in path.parts) or any(linked(p) for p in (path, *path.parents)):
            skipped += 1
            continue
        if path.is_file():
            candidates = [path]
        elif path.is_dir():
            candidates = []
            for base, dirs, names in os.walk(path, followlinks=False, onerror=lambda e: errors.append(str(e))):
                dirs[:] = [d for d in dirs if d not in SKIP and not linked(Path(base) / d)]
                candidates.extend(Path(base) / name for name in names)
        else:
            errors.append(f'Not found: {path}')
            continue
        for candidate in candidates:
            if candidate.suffix.lower() not in DOCS | CODE or linked(candidate):
                skipped += 1
                continue
            try:
                stat = candidate.stat()
                identity = (stat.st_dev, stat.st_ino) if stat.st_ino else str(candidate.resolve()).casefold()
                if identity in seen:
                    continue
                seen.add(identity)
                if stat.st_size > 2_000_000:
                    skipped += 1
                    continue
                content = candidate.read_bytes()
                if b'\0' in content:
                    skipped += 1
                    continue
                files += 1
                if candidate.suffix.lower() in DOCS:
                    doc_bytes += len(content)
                else:
                    code_bytes += len(content)
            except OSError as error:
                errors.append(str(error))
    return {'files': files, 'code_bytes': code_bytes, 'document_bytes': doc_bytes,
            'estimated_input_tokens': code_bytes // 4 + doc_bytes // 3,
            'estimate_method': 'rough bytes/4 code + bytes/3 documents; not billing or quota',
            'skipped_files_or_roots': skipped, 'errors': errors}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', nargs='+')
    print(json.dumps(measure(parser.parse_args().paths), ensure_ascii=True, indent=2))
