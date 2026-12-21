"""Save public Help Center articles as Markdown and optionally index them in Gemini."""

import argparse
import sys
from collections.abc import Sequence
from contextlib import ExitStack
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryFile
from uuid import uuid4

import httpx
import httpx2
from google import genai

from src import incremental_sync as sync
from src import knowledge_indexing as indexing
from src.article_normalization import NormalizationError, normalize_article, save_markdown
from src.source_ingestion import IngestionResult, SourceArticle, ingest_articles

_DEPLOYMENT_ROOT = Path("/data")
_MOUNT_INFO = Path("/proc/self/mountinfo")


def _positive_limit(value: str) -> int:
    try:
        limit = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("article limit must be a positive integer") from exc
    if limit < 1:
        raise argparse.ArgumentTypeError("article limit must be a positive integer")
    return limit


def _check_writable_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    with TemporaryFile(dir=path):
        pass


def _deployment_paths(state_dir: Path, output_dir: Path) -> tuple[Path, Path]:
    try:
        mounts = {fields[4] for line in _MOUNT_INFO.read_text(encoding="utf-8").splitlines()
                  if len(fields := line.split()) > 4}
    except OSError:
        raise sync.SyncError("Could not verify a Linux volume mounted at /data.") from None
    if _DEPLOYMENT_ROOT.as_posix() not in mounts:
        raise sync.SyncError("Mount a persistent volume at /data.")

    try:
        paths = state_dir.resolve(), output_dir.resolve()
        if any(_DEPLOYMENT_ROOT.resolve() not in path.parents for path in paths):
            raise sync.SyncError("State and article directories must resolve inside /data.")
        for path in paths:
            _check_writable_directory(path)
    except (OSError, RuntimeError):
        raise sync.SyncError("State and article directories on /data must be writable.") from None
    return paths


def _report(
    result: IngestionResult, *, saved: int, processing_failures: int,
    index_results: list[indexing.IndexingResult] | None = None,
    sync_results: list[sync.SyncOutcome] | None = None,
) -> int:
    for failure in result.article_failures:
        print(f"Validation failure: {failure}", file=sys.stderr)
    if result.source_error is not None:
        print(f"Source failure: {result.source_error}", file=sys.stderr)

    failed = len(result.article_failures) + processing_failures
    source_errors = int(result.source_error is not None)
    exit_status = int(result.status == "incomplete" or failed > 0)
    indexing_summary = ""
    if sync_results is not None:
        added = sum(item.outcome == "added" for item in sync_results)
        updated = sum(item.outcome == "updated" for item in sync_results)
        skipped = sum(item.outcome == "skipped" for item in sync_results)
        failed += sum(item.outcome == "failed" for item in sync_results)
        unresolved = sum(item.outcome == "unresolved" for item in sync_results)
        not_attempted = saved - len(sync_results)
        counts = [item.upload.chunk_count for item in sync_results if item.upload and item.upload.outcome == "indexed"]
        known_counts = [count for count in counts if count is not None]
        chunks = str(sum(known_counts)) if counts and len(counts) == len(known_counts) else "unavailable"
        exit_status = int(bool(exit_status or failed or unresolved or not_attempted))
        print(
            f"Discovery: {result.status} | Pages: {result.pages_read} | Discovered: {result.selected} | "
            f"Saved: {saved} | Added: {added} | Updated: {updated} | Skipped: {skipped} | Failed: {failed} | "
            f"Unresolved: {unresolved} | Not attempted: {not_attempted} | Indexed: {len(counts)} | "
            f"Source errors: {source_errors} | Provider chunks: {chunks} | Exit: {exit_status}"
        )
        return exit_status
    if index_results is not None:
        indexed = [item for item in index_results if item.outcome == "indexed"]
        index_failed = sum(item.outcome == "failed" for item in index_results)
        unresolved = sum(item.outcome == "unresolved" for item in index_results)
        not_attempted = saved - len(index_results)
        counts = [item.chunk_count for item in indexed]
        known_counts = [count for count in counts if count is not None]
        chunks = str(sum(known_counts)) if counts and len(counts) == len(known_counts) else "unavailable"
        indexing_summary = (
            f"Indexed: {len(indexed)} | Indexing failed: {index_failed} | Unresolved: {unresolved} | "
            f"Not attempted: {not_attempted} | Provider chunks: {chunks} | "
        )
        if index_failed or unresolved or not_attempted:
            exit_status = 1
    print(
        f"Discovery: {result.status} | Pages: {result.pages_read} | "
        f"Selected: {result.selected} | Saved: {saved} | Failed: {failed} | "
        f"Source errors: {source_errors} | {indexing_summary}Exit: {exit_status}"
    )
    return exit_status


def main(argv: Sequence[str] | None = None, *, transport: httpx.BaseTransport | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--article-limit",
        type=_positive_limit,
        help="maximum distinct valid articles to select (default: full corpus)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/articles"),
        help="Markdown output directory (default: %(default)s)",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--index", action="store_true", help="upload this run's Markdown to Gemini")
    mode.add_argument("--sync", action="store_true", help="sync only new and changed articles to an existing store")
    parser.add_argument("--state-dir", type=Path, default=Path("state"), help="directory for the persistent sync manifest")
    parser.add_argument("--deployment", action="store_true", help="require a mounted /data volume and a paired store")
    parser.add_argument("--allow-replacement", action="store_true", help="allow sync to retire verified old versions")
    args = parser.parse_args(argv)
    if args.deployment and not args.sync:
        parser.error("--deployment requires --sync")
    if args.allow_replacement and not args.sync:
        parser.error("--allow-replacement requires --sync")
    with ExitStack() as resources:
        if args.sync:
            print(f"Run: {uuid4().hex} | Started: {datetime.now(UTC).isoformat()}")
            resources.callback(lambda: print(f"Finished: {datetime.now(UTC).isoformat()}"))
        if args.deployment:
            try:
                args.state_dir, args.output_dir = _deployment_paths(args.state_dir, args.output_dir)
            except sync.SyncError as exc:
                print(f"Deployment storage failure: {exc}", file=sys.stderr)
                return _report(IngestionResult(status="incomplete"), saved=0, processing_failures=0, sync_results=[])
        else:
            try:
                _check_writable_directory(args.output_dir)
            except (FileExistsError, NotADirectoryError):
                parser.error("--output-dir must be a directory or a path that can become one")
            except OSError as exc:
                print(f"Output directory failure: {exc.strerror or exc}", file=sys.stderr)
                return _report(
                    IngestionResult(status="incomplete"), saved=0, processing_failures=0,
                    index_results=[] if args.index else None,
                    sync_results=[] if args.sync else None,
                )
        return _run_batch(args, transport, resources)


def _run_batch(
    args: argparse.Namespace, transport: httpx.BaseTransport | None, resources: ExitStack,
) -> int:
    gemini = config = store = None
    manifest = None
    inventory = None
    index_results = [] if args.index else None
    if args.index or args.sync:
        try:
            config = indexing.load_gemini_config()
            if args.sync:
                if not config.store_name:
                    raise sync.SyncError("Set GEMINI_FILE_SEARCH_STORE to the existing store for --sync.")
                manifest = resources.enter_context(sync.open_manifest(args.state_dir, config.store_name))
            gemini = resources.enter_context(indexing.open_gemini_client(config))
            if config.store_name:
                store = indexing.resolve_store(gemini, config)
            if args.deployment:
                inventory = sync.load_deployment_inventory(gemini, manifest)
        except (sync.SyncError, indexing.GeminiSetupError, OSError, httpx.TransportError, httpx2.TransportError) as exc:
            _report_setup_error(exc)
            return _report(
                IngestionResult(status="incomplete"), saved=0, processing_failures=0,
                index_results=index_results,
                sync_results=[] if args.sync else None,
            )

    saved = 0
    saved_articles: list[tuple[SourceArticle, Path]] = []
    processing_failures = 0

    def process_article(article: SourceArticle) -> None:
        nonlocal saved, processing_failures
        key = f"{article.locale}/{article.article_id}"
        try:
            markdown = normalize_article(article)
        except NormalizationError as exc:
            processing_failures += 1
            print(f"Normalization failure for {key}: {exc}", file=sys.stderr)
            return

        try:
            path = save_markdown(article, markdown, args.output_dir)
        except OSError as exc:
            processing_failures += 1
            print(f"Write failure for {key}: {exc.strerror or exc}", file=sys.stderr)
            return

        saved += 1
        if args.index or args.sync:
            saved_articles.append((article, path))

    with httpx.Client(transport=transport, trust_env=False) as client:
        result = ingest_articles(client, process_article, limit=args.article_limit)
    if manifest is not None:
        sync_results = _sync_saved(gemini, manifest, saved_articles, args.allow_replacement, inventory=inventory)
        return _report(result, saved=saved, processing_failures=processing_failures, sync_results=sync_results)
    if gemini is not None and config is not None and saved_articles:
        assert index_results is not None
        try:
            store = store or indexing.resolve_store(gemini, config)
        except (indexing.GeminiSetupError, httpx.TransportError, httpx2.TransportError) as exc:
            _report_setup_error(exc)
        else:
            print(f"Store: {store}")
            for article, path in saved_articles:
                item = indexing.upload_document(gemini, store, article, path)
                index_results.append(item)
                _report_document(item)
                if item.status_code in indexing.BATCH_STOP_CODES:
                    break
    return _report(
        result, saved=saved, processing_failures=processing_failures, index_results=index_results,
    )


def _report_setup_error(error: Exception) -> None:
    detail = (
        str(error) if isinstance(error, (indexing.GeminiSetupError, sync.SyncError))
        else "could not read configuration or reach Gemini"
    )
    print(f"Indexing setup failure: {detail}", file=sys.stderr)


def _sync_saved(
    client: genai.Client, manifest: sync.SyncManifest, saved: list[tuple[SourceArticle, Path]],
    allow_replacement: bool, *, inventory: dict[str, list[genai.types.Document]] | None = None,
) -> list[sync.SyncOutcome]:
    outcomes = []
    if not saved:
        return outcomes
    if inventory is None:
        try:
            inventory = sync.load_inventory(client, manifest.store)
        except sync.SyncError as exc:
            _report_setup_error(exc)
            return outcomes
    print(f"Store: {manifest.store}")
    for article, path in saved:
        key = f"{article.locale}/{article.article_id}"
        try:
            outcome = sync.sync_article(client, manifest, inventory, article, path, allow_replacement=allow_replacement)
        except sync.SyncError as exc:
            outcome = sync.SyncOutcome("failed", str(exc), exc.status_code, stop=True)
        outcomes.append(outcome)
        if outcome.upload:
            _report_document(outcome.upload)
        if outcome.reason:
            details = [f"Sync {key}: {outcome.outcome}", outcome.reason]
            if outcome.status_code is not None:
                details.append(f"HTTP {outcome.status_code}")
            pending = manifest.state["pending"].get(key, {})
            for field in ("phase", "attempt_id", "operation_name", "prior_document_name", "replacement_document_name"):
                if field in pending:
                    details.append(f"{field}={pending[field]}")
            print(" | ".join(details), file=sys.stderr)
        if outcome.stop or outcome.status_code in indexing.BATCH_STOP_CODES:
            break
    return outcomes


def _report_document(item: indexing.IndexingResult) -> None:
    fields = [f"Indexing {item.locale}/{item.article_id}: {item.outcome}", f"attempt={item.upload_attempt_id}"]
    if item.operation_name:
        fields.append(f"operation={item.operation_name}")
    if item.document_name:
        fields.append(f"document={item.document_name}")
    if item.stage:
        fields.append(f"stage={item.stage}")
    if item.status_code is not None:
        fields.append(f"HTTP {item.status_code}")
    if item.reason:
        fields.append(item.reason)
    print(" | ".join(fields), file=sys.stdout if item.outcome == "indexed" else sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
