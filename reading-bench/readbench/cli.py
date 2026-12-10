"""Command-line entry point; commands are registered as they are implemented."""

import argparse
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readbench",
        description="Reading Bench: a local drone-image reading benchmark.",
    )
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("doctor", help="Check enabled CLI services, login and OSTN15")
    build = commands.add_parser("build-items", help="Generate paired images and answer keys")
    build.add_argument("--set", required=True, dest="set_id")
    examples = commands.add_parser("build-examples", help="Build fixed disjoint worked examples")
    examples.add_argument("--set", required=True, dest="set_id")
    smoke = commands.add_parser("cnn-smoke", help="Check a pretrained backbone on a development tile")
    smoke.add_argument("--set", default="v1", dest="set_id")
    smoke.add_argument("--reader", default="cnn_convnext")
    qa = commands.add_parser("qa", help="Measure registration and draw polygon overlays")
    qa.add_argument("--set", required=True, dest="set_id")
    run = commands.add_parser("run", help="Run isolated readers on dev or locked scored items")
    run.add_argument("--set", required=True, dest="set_id")
    run.add_argument("--reader", required=True)
    run.add_argument("--repeats", type=int)
    run.add_argument("--retry-error", metavar="RUN_ID", help="Retry only this recorded service error; retain its history")
    mode = run.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dev", action="store_true")
    mode.add_argument("--scored", action="store_true")
    manual = commands.add_parser("manual", help="Export image/prompt pairs or import pasted replies")
    manual_commands = manual.add_subparsers(dest="manual_command", required=True)
    manual_export = manual_commands.add_parser("export")
    manual_export.add_argument("--reader", required=True)
    manual_export.add_argument("--set", required=True, dest="set_id")
    manual_export.add_argument("--repeat", type=int, default=1)
    manual_export.add_argument("--out", required=True)
    manual_import = manual_commands.add_parser("import")
    manual_import.add_argument("--reader", required=True)
    manual_import.add_argument("--file", required=True)
    manual_import.add_argument("--interface", required=True)
    gridcheck = commands.add_parser("gridcheck", help="Check synthetic grid reading before locking")
    gridcheck.add_argument("--reader", default="all")
    lock = commands.add_parser("lock", help="Freeze protocol after grid checks and dev calls pass")
    lock.add_argument("--set", default="v1", dest="set_id")
    score = commands.add_parser("score", help="Score locked run logs and export reports")
    score.add_argument("--set", required=True, dest="set_id")
    serve = commands.add_parser("serve", help="Open the local comparison and coding UI")
    serve.add_argument("--port", type=int, default=8765)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "build-examples":
        from .examples import build_examples

        print(build_examples(args.set_id)["counts"])
        return 0
    if args.command == "cnn-smoke":
        from .config import set_readers
        from .readers.cnn import smoke_cnn

        spec = next((s for s in set_readers(args.set_id) if s.id == args.reader and s.route == "cnn_prototype"), None)
        if spec is None:
            parser.error("CNN reader is not part of the set")
        result = smoke_cnn(spec, args.set_id)
        print(result)
        return 0 if result["ok"] else 1
    if args.command == "serve":
        import uvicorn
        from .server import create_app

        uvicorn.run(create_app(), host="127.0.0.1", port=args.port)
        return 0
    if args.command == "score":
        from .scoring.report import score_set

        try:
            card = score_set(args.set_id)
        except (ValueError, OSError) as exc:
            print(f"Scoring refused: {exc}")
            return 1
        print(f"Saved results/{args.set_id}/scorecard.json ({'complete' if card['complete'] else 'partial'})")
        return 0
    if args.command == "lock":
        from .lock import create_lock

        try:
            path = create_lock(args.set_id)
        except (ValueError, OSError) as exc:
            print(f"Lock refused: {exc}")
            return 1
        print(path.read_text(), end="")
        return 0
    if args.command == "gridcheck":
        from .gridcheck import run_gridcheck

        try:
            run_gridcheck(args.reader)
        except (ValueError, RuntimeError, OSError) as exc:
            print(f"Grid check stopped: {exc}")
            return 1
        return 0
    if args.command == "manual":
        from .readers.manual import export_manual, import_manual

        if args.manual_command == "export":
            print(export_manual(args.reader, args.set_id, args.repeat, args.out))
        else:
            print(f"Imported {len(import_manual(args.reader, args.file, args.interface))} records")
        return 0
    if args.command == "run":
        from .runner import run_items

        try:
            records = run_items(args.set_id, args.reader, args.repeats, args.scored, args.dev,
                                retry_error=args.retry_error)
        except (ValueError, RuntimeError, OSError) as exc:
            print(f"Run stopped: {exc}")
            return 1
        print(f"Saved {len(records)} new records")
        return 0
    if args.command == "doctor":
        from .doctor import run_doctor

        return run_doctor()
    if args.command == "qa":
        from .geo.qa import run_qa

        path, rows = run_qa(args.set_id)
        print(f"Registration: {path}")
        for row in rows:
            print(f"{row['layer_id']} / {row['window_id']}: dx={row['dx_m']:.3f} m, dy={row['dy_m']:.3f} m, error={row['error']:.6f}")
        return 0
    if args.command == "build-items":
        from .items import build_set

        try:
            result = build_set(args.set_id)
        except (ValueError, OSError, RuntimeError) as exc:
            print(f"Build failed: {exc}")
            return 1
        print("Items: " + ", ".join(f"{kind}={count}" for kind, count in result.counts.items()))
        for skipped in result.skipped:
            print(f"Skipped feature {skipped['feature']} / {skipped['layer']}: {skipped['reason']}")
        print(f"Manifest: {result.manifest}")
        return 0
    parser.print_help()
    return 0
