"""Download the public, pinned local model; verify bytes before making it usable."""

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path


def sha256(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--config", type=Path, default=Path("configs/v09/study.json"))
    parser.add_argument("--directory", type=Path, default=Path("models"))
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    name = config["quantized_file"]
    if Path(name).name != name:
        raise ValueError("Invalid model filename")
    args.directory.mkdir(parents=True, exist_ok=True)
    target = args.directory / name
    if target.exists():
        if sha256(target) != config["model_sha256"]:
            raise ValueError("Existing model differs from pinned bytes")
        print(json.dumps({"model": str(target), "verified": True}))
        return
    partial = target.with_suffix(target.suffix + ".partial")
    url = (f"https://huggingface.co/{config['quantized_repository']}/resolve/"
           f"{config['quantized_revision']}/{name}")
    with urllib.request.urlopen(url, timeout=60) as response, partial.open("wb") as stream:
        for block in iter(lambda: response.read(8 * 1024 * 1024), b""):
            stream.write(block)
    if sha256(partial) != config["model_sha256"]:
        raise ValueError("Downloaded model hash mismatch; partial file retained")
    partial.replace(target)
    print(json.dumps({"model": str(target), "verified": True}))


if __name__ == "__main__":
    main()
