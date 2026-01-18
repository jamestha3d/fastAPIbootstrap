#!/bin/bash
# clean_cursor_setup.sh
# Resets Python and VSCode Cursor environment for a fresh start

echo "==> Step 1: Uninstall problematic extensions"
code --uninstall-extension anysphere.anysphere || echo "No anysphere extension found"

echo "==> Step 2: Clear VSCode Python caches"
# Python Language Server cache
rm -rf ~/.vscode/extensions/ms-python.python-*/languageServer.*
rm -rf ~/.cache/pip
rm -rf ~/.cache/pylance

echo "==> Step 3: Remove __pycache__ folders from current project"
find . -type d -name "__pycache__" -exec rm -rf {} +

echo "==> Step 4: Ensure correct Python is active"
if command -v pyenv >/dev/null 2>&1; then
    echo "Using pyenv Python"
    pyenv rehash
    pyenv global $(pyenv version-name)
fi

echo "==> Step 5: Reinstall Python dependencies (optional)"
if [ -f requirements.txt ]; then
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
fi

echo "==> Step 6: Trigger Python Language Server rebuild"
# Open VSCode in the folder (optional)
# code .

echo "Done! Restart VSCode and the Python language server should be ready."
