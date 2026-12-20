"""Run one batch from the public Help Center to local Markdown files."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryFile

import httpx

from src.article_normalization import NormalizationError, normalize_article, save_markdown
from src.source_ingestion import IngestionResult, SourceArticle, ingest_articles


def _positive_limit(value: str) -> int:
    try:
        limit = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("article limit must be a positive integer") from exc
    if limit < 1:
        raise argparse.ArgumentTypeError("article limit must be a positive integer")
    return limit


def _report(result: IngestionResult, *, saved: int, processing_failures: int) -> int:
    for failure in result.article_failures:
        print(f"Validation failure: {failure}", file=sys.stderr)
    if result.source_error is not None:
        print(f"Source failure: {result.source_error}", file=sys.stderr)

    failed = len(result.article_failures) + processing_failures
    source_errors = int(result.source_error is not None)
    exit_status = int(result.status == "incomplete" or failed > 0)
    print(
        f"Discovery: {result.status} | Pages: {result.pages_read} | "
        f"Selected: {result.selected} | Saved: {saved} | Failed: {failed} | "
        f"Source errors: {source_errors} | Exit: {exit_status}"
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
    args = parser.parse_args(argv)
    output_dir = args.output_dir
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        # Check that this run can create files before requesting the first page.
        with TemporaryFile(dir=output_dir):
            pass
    except (FileExistsError, NotADirectoryError):
        parser.error("--output-dir must be a directory or a path that can become one")
    except OSError as exc:
        print(f"Output directory failure: {exc.strerror or exc}", file=sys.stderr)
        return _report(IngestionResult(status="incomplete"), saved=0, processing_failures=0)

    saved = 0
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
            save_markdown(article, markdown, output_dir)
        except OSError as exc:
            processing_failures += 1
            print(f"Write failure for {key}: {exc.strerror or exc}", file=sys.stderr)
            return

        saved += 1

    with httpx.Client(transport=transport, trust_env=False) as client:
        result = ingest_articles(client, process_article, limit=args.article_limit)
    return _report(result, saved=saved, processing_failures=processing_failures)


if __name__ == "__main__":
    raise SystemExit(main())
