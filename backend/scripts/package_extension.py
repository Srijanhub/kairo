"""
Package the Kairo Chrome Extension into a clean zip distribution file.
Excludes git files, OS artifacts, and development debris.
"""

import os
import sys
import zipfile
from pathlib import Path

def package_extension():
    project_root = Path(__file__).resolve().parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    extension_dir = project_root / "extension"
    output_zips = [
        project_root / "kairo-extension.zip",
        project_root / "extension.zip",
    ]
    
    if not extension_dir.exists():
        raise FileNotFoundError(f"Extension directory not found at {extension_dir}")

    # Exclusions
    exclude_patterns = {
        ".DS_Store",
        "Thumbs.db",
        "__pycache__",
        "node_modules",
        ".git",
        ".gitignore",
    }
    
    for output_zip in output_zips:
        print(f"Packaging {extension_dir} -> {output_zip} ...")
        with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
            file_count = 0
            for root, dirs, files in os.walk(extension_dir):
                dirs[:] = [d for d in dirs if d not in exclude_patterns]
                for file in files:
                    if file in exclude_patterns or file.endswith(".tmp") or file.startswith("."):
                        continue
                    file_path = Path(root) / file
                    archive_name = file_path.relative_to(extension_dir)
                    zipf.write(file_path, arcname=archive_name)
                    file_count += 1
                    
        zip_size_kb = output_zip.stat().st_size / 1024
        print(f"Successfully packaged {file_count} files into {output_zip} ({zip_size_kb:.2f} KB).")

    # Update web landing page with latest extension archive
    try:
        from backend.scripts.build_webpage import generate_index_html
        generate_index_html()
    except Exception as e:
        print(f"Note: Could not refresh index.html: {e}")

if __name__ == "__main__":
    package_extension()
