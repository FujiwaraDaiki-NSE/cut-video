from pathlib import Path

from app.extract_frames import (
    DEFAULT_EXTENSIONS,
    build_output_dir,
    find_video_files,
    parse_extensions,
)


def test_parse_extensions_uses_default_for_empty_string() -> None:
    assert parse_extensions("") == DEFAULT_EXTENSIONS


def test_parse_extensions_normalizes_and_deduplicates() -> None:
    assert parse_extensions("mp4, .MOV,mp4") == (".mp4", ".mov")


def test_find_video_files_detects_files_recursively(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    nested_dir = input_dir / "nested"
    nested_dir.mkdir(parents=True)

    (input_dir / "movie.mp4").write_bytes(b"video")
    (nested_dir / "clip.MOV").write_bytes(b"video")
    (nested_dir / "note.txt").write_text("skip", encoding="utf-8")

    detected = find_video_files(input_dir, (".mp4", ".mov"))

    assert detected == [
        input_dir / "movie.mp4",
        nested_dir / "clip.MOV",
    ]


def test_build_output_dir_preserves_relative_path(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    video_path = input_dir / "a" / "b" / "sample.mp4"

    target_dir = build_output_dir(video_path, input_dir, output_dir)

    assert target_dir == output_dir / "a" / "b" / "sample"
