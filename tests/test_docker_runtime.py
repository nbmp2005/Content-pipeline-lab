"""Opt-in Docker acceptance with synthetic credentials and no runtime network."""

import json
import os
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(os.getenv("RUN_DOCKER_TESTS") != "1", reason="requires a Linux Docker daemon")
ROOT = Path(__file__).resolve().parents[1]
SENTINEL = "synthetic-container-secret-marker"


def docker(*args, cwd=ROOT, check=True, input_text=None):
    return subprocess.run(
        ["docker", *args], cwd=cwd, check=check, text=True, input=input_text,
        capture_output=True, encoding="utf-8", errors="replace", timeout=300,
    )


def test_build_inputs_exist():
    assert (ROOT / "Dockerfile").is_file(), "The one-shot runtime requires a root Dockerfile."
    assert (ROOT / ".dockerignore").is_file(), "The build context must exclude local files and secrets."


@pytest.fixture(scope="module")
def image(tmp_path_factory):
    if not all((ROOT / item).is_file() for item in ("Dockerfile", ".dockerignore")):
        pytest.skip("runtime packaging is not implemented yet")
    context = tmp_path_factory.mktemp("docker-context")
    for name in ("Dockerfile", ".dockerignore", "main.py", "requirements.txt"):
        shutil.copyfile(ROOT / name, context / name)
    shutil.copytree(ROOT / "src", context / "src", ignore=shutil.ignore_patterns("__pycache__"))
    for name in (".env", "local.pem", ".venv/secret", "tests/secret", ".pytest_cache/secret", "src/.env"):
        path = context / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(SENTINEL, encoding="utf-8")
    tag = f"content-pipeline-fixture:{uuid4().hex}"
    docker("build", "-t", tag, ".", cwd=context)
    try:
        yield tag, context
    finally:
        docker("image", "rm", tag)


@pytest.mark.parametrize(
    ("override", "wanted", "status"),
    [
        ([], ["--sync", "--deployment", "--state-dir", "/data/state", "--output-dir", "/data/articles"], 0),
        (["--index"], ["--index"], 7),
        (["--article-limit", "3"], ["--article-limit", "3"], 0),
    ],
)
def test_image_executes_once_and_propagates_status(image, tmp_path, override, wanted, status):
    stub = tmp_path / "main.py"
    stub.write_text(
        "import json, os, sys\nprint(json.dumps([os.getpid(), sys.argv[1:]]))\n"
        f"raise SystemExit({status})\n",
        encoding="utf-8",
    )
    tag, _ = image
    run = docker(
        "run", "--rm", "--network", "none", "-e", f"API_KEY={SENTINEL}",
        "--mount", f"type=bind,source={stub},target=/app/main.py,readonly", tag, *override, check=False,
    )
    assert run.returncode == status, run.stderr
    assert SENTINEL not in run.stdout + run.stderr
    assert json.loads(run.stdout) == [1, wanted]


def test_image_and_build_context_exclude_dummy_secret_files(image):
    tag, context = image
    assert SENTINEL not in docker("image", "inspect", tag).stdout
    assert SENTINEL not in docker("history", "--no-trunc", tag).stdout
    context_tag = f"content-pipeline-context:{uuid4().hex}"
    docker(
        "build", "-t", context_tag, "-f", "-", ".", cwd=context,
        input_text=f"FROM {tag}\nCOPY . /context\n",
    )
    try:
        for inspected_tag, directory in ((tag, "/app"), (context_tag, "/context")):
            listing = docker(
                "run", "--rm", "--network", "none", "--entrypoint", "find", inspected_tag, directory,
            ).stdout.splitlines()
            assert f"{directory}/main.py" in listing
            assert not any(
                name in Path(path).parts
                for path in listing
                for name in (".env", "local.pem", ".venv", "tests", ".pytest_cache", "__pycache__")
            )
    finally:
        docker("image", "rm", context_tag)


@pytest.fixture
def run_pipeline(image, tmp_path):
    tag, _ = image
    fixtures = ROOT / "tests" / "fixtures"
    shutil.copyfile(fixtures / "docker_sitecustomize.py", tmp_path / "sitecustomize.py")
    shutil.copyfile(fixtures / "zendesk-pages.json", tmp_path / "zendesk-pages.json")

    def run(*args, volume=None):
        mount = [] if volume is None else [
            "--mount", f"type=volume,source={volume},target=/data",
            "-e", "FIXTURE_DOCUMENTS=/data/fixture-documents.json",
        ]
        result = docker(
            "run", "--rm", "--network", "none", "-e", "PYTHONPATH=/fixtures:/app",
            "-e", f"API_KEY={SENTINEL}", "-e", "GEMINI_FILE_SEARCH_STORE=fileSearchStores/fixture-store",
            "--mount", f"type=bind,source={tmp_path},target=/fixtures,readonly", *mount, tag, *args, check=False,
        )
        assert SENTINEL not in result.stdout + result.stderr
        return result

    return run


def test_default_sync_persists_manifest_and_makes_zero_writes_on_second_run(image, run_pipeline):
    tag, _ = image
    volume = docker("volume", "create", f"content-pipeline-fixture-{uuid4().hex}").stdout.strip()
    try:
        first = run_pipeline(volume=volume)
        assert first.returncode == 0, first.stderr
        assert "Discovery: complete | Pages: 1 | Discovered: 1 | Saved: 1" in first.stdout
        assert "Added: 1 | Updated: 0 | Skipped: 0 | Failed: 0 | Unresolved: 0 | Not attempted: 0 | Indexed: 1" in first.stdout
        start = re.search(r"^Run: [0-9a-f]{32} \| Started: (\S+)$", first.stdout, re.MULTILINE)
        finish = re.search(r"^Finished: (\S+)$", first.stdout, re.MULTILINE)
        assert start and finish
        started_at, finished_at = (datetime.fromisoformat(match[1]) for match in (start, finish))
        assert started_at.tzinfo == finished_at.tzinfo == UTC
        assert started_at <= finished_at
        assert "Exit: 0" in first.stdout
        assert "Fixture uploads: 1 | Fixture retirements: 0" in first.stdout

        second = run_pipeline(volume=volume)
        assert second.returncode == 0, second.stderr
        assert "Added: 0 | Updated: 0 | Skipped: 1 | Failed: 0 | Unresolved: 0 | Not attempted: 0 | Indexed: 0" in second.stdout
        assert "Fixture uploads: 0 | Fixture retirements: 0" in second.stdout

        mount = ["--mount", f"type=volume,source={volume},target=/data,readonly"]
        read = ["run", "--rm", "--network", "none", *mount, "--entrypoint", "cat", tag]
        state = json.loads(docker(*read, "/data/state/sync-fixture-store.json").stdout)
        assert state["store"] == "fileSearchStores/fixture-store"
        assert state["pending"] == {}
        assert state["confirmed"]["en-us/101"]["document_name"] == "fileSearchStores/fixture-store/documents/article-101"
        assert "Article URL:" in docker(*read, "/data/articles/en-us-101.md").stdout
    finally:
        docker("volume", "rm", volume)


def test_default_sync_rejects_missing_volume_with_nonzero_status(run_pipeline):
    result = run_pipeline()
    assert result.returncode == 1, result.stderr
    assert "Deployment storage failure" in result.stderr
    assert "Discovery: incomplete" in result.stdout and "Exit: 1" in result.stdout
    assert "Fixture uploads: 0 | Fixture retirements: 0" in result.stdout


@pytest.mark.parametrize("mode", [[], ["--index"]])
def test_explicit_non_sync_modes_use_real_entrypoint(run_pipeline, mode):
    result = run_pipeline("--article-limit", "1", *mode)
    assert result.returncode == 0, result.stderr
    assert "Selected: 1 | Saved: 1 | Failed: 0" in result.stdout
    assert ("Indexed: 1" in result.stdout) == bool(mode)
    assert f"Fixture uploads: {int(bool(mode))} | Fixture retirements: 0" in result.stdout
