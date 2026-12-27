
import io
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


MAX_ZIP_SIZE = 20 * 1024 * 1024
MAX_FILES = 100
MAX_FILE_SIZE = 2 * 1024 * 1024
MAX_TOTAL_SIZE = 10 * 1024 * 1024


def process_zip(uploaded_file):

    # 1. Check ZIP size
    if uploaded_file.size > MAX_ZIP_SIZE:
        raise ValueError("ZIP file exceeds the 20 MB limit.")

    # 2. Read uploaded ZIP into memory
    zip_data = uploaded_file.getvalue()

    try:
        zip_file = zipfile.ZipFile(io.BytesIO(zip_data))
    except (zipfile.BadZipFile, OSError):
        raise ValueError("Invalid ZIP file.")

    # 3. Create temporary storage
    temp_dir = tempfile.TemporaryDirectory()
    extract_path = Path(temp_dir.name)

    python_files = []
    seen_paths = set()
    total_size = 0

    try:
        # 4. Inspect every ZIP entry
        for item in zip_file.infolist():

            raw_name = item.filename
            normalized_name = raw_name.replace("\\", "/")

            # Reject unsafe paths
            if (
                not normalized_name
                or normalized_name.startswith("/")
                or ":" in normalized_name
            ):
                raise ValueError("Unsafe file path detected.")

            file_path = PurePosixPath(normalized_name)

            if ".." in file_path.parts:
                raise ValueError("Path traversal detected in ZIP.")

            # Reject symbolic links
            mode = item.external_attr >> 16

            if stat.S_ISLNK(mode):
                raise ValueError("Symbolic links are not allowed.")

            if item.is_dir():
                continue

            # Ignore non-Python files
            if file_path.suffix.lower() != ".py":
                continue

            # Reject duplicate Python paths
            if normalized_name in seen_paths:
                raise ValueError("Duplicate Python file path detected.")

            seen_paths.add(normalized_name)

            # Check individual file size
            if item.file_size > MAX_FILE_SIZE:
                raise ValueError("A Python file exceeds 2 MB.")

            # Check number of Python files
            if len(python_files) >= MAX_FILES:
                raise ValueError("Too many Python files in ZIP.")

            # Check total uncompressed size
            total_size += item.file_size

            if total_size > MAX_TOTAL_SIZE:
                raise ValueError("Total Python file size exceeds 10 MB.")

            if item.flag_bits & 1:
                raise ValueError("Encrypted ZIP entries are not supported.")

            # 5. Extract using bounded reading
            destination = extract_path.joinpath(*file_path.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)

            actual_size = 0

            with zip_file.open(item) as source:
                with open(destination, "wb") as target:

                    while True:
                        chunk = source.read(64 * 1024)

                        if not chunk:
                            break

                        actual_size += len(chunk)

                        if actual_size > MAX_FILE_SIZE:
                            raise ValueError("Extracted file exceeds 2 MB.")

                        if actual_size > item.file_size:
                            raise ValueError("ZIP file size information is invalid.")

                        target.write(chunk)

            if actual_size != item.file_size:
                raise ValueError("ZIP file size information is invalid.")

            python_files.append(destination)

        return temp_dir, python_files

    except Exception:
        temp_dir.cleanup()
        raise

    finally:
        zip_file.close()
