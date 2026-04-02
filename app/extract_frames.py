#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

import cv2


DEFAULT_EXTENSIONS = (
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".wmv",
    ".flv",
    ".webm",
    ".m4v",
    ".mpg",
    ".mpeg",
)


@dataclass(frozen=True)
class Settings:
    input_dir: Path
    output_dir: Path
    frame_interval: int
    video_extensions: tuple[str, ...]


def load_settings() -> Settings:
    input_dir = Path(os.getenv("INPUT_DIR", "/data/input")).expanduser()
    output_dir = Path(os.getenv("OUTPUT_DIR", "/data/output")).expanduser()
    frame_interval_raw = os.getenv("FRAME_INTERVAL", "300").strip()
    video_extensions = parse_extensions(os.getenv("VIDEO_EXTENSIONS", ""))

    try:
        frame_interval = int(frame_interval_raw)
    except ValueError as exc:
        raise ValueError("FRAME_INTERVAL は整数で指定してください。") from exc

    if frame_interval <= 0:
        raise ValueError("FRAME_INTERVAL は 1 以上の整数で指定してください。")

    return Settings(
        input_dir=input_dir,
        output_dir=output_dir,
        frame_interval=frame_interval,
        video_extensions=video_extensions,
    )


def parse_extensions(raw_value: str) -> tuple[str, ...]:
    if not raw_value.strip():
        return DEFAULT_EXTENSIONS

    normalized = []
    for item in raw_value.split(","):
        extension = item.strip().lower()
        if not extension:
            continue
        if not extension.startswith("."):
            extension = f".{extension}"
        normalized.append(extension)

    if not normalized:
        return DEFAULT_EXTENSIONS

    return tuple(dict.fromkeys(normalized))


def find_video_files(input_dir: Path, video_extensions: tuple[str, ...]) -> list[Path]:
    files = [
        path
        for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in video_extensions
    ]
    return sorted(files)


def build_output_dir(video_path: Path, input_dir: Path, output_dir: Path) -> Path:
    relative_parent = video_path.parent.relative_to(input_dir)
    return output_dir / relative_parent / video_path.stem


def extract_frames_from_video(
    video_path: Path,
    input_dir: Path,
    output_dir: Path,
    frame_interval: int,
) -> int:
    target_dir = build_output_dir(video_path, input_dir, output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise RuntimeError(f"動画を開けませんでした: {video_path}")

    saved_count = 0
    frame_index = 0

    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            if frame_index % frame_interval == 0:
                output_name = f"{video_path.stem}_frame_{frame_index:08d}.jpg"
                output_path = target_dir / output_name
                if not cv2.imwrite(str(output_path), frame):
                    raise RuntimeError(f"画像を書き出せませんでした: {output_path}")
                saved_count += 1

            frame_index += 1
    finally:
        capture.release()

    return saved_count


def main() -> int:
    try:
        settings = load_settings()
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not settings.input_dir.exists():
        print(
            f"[ERROR] 入力ディレクトリが存在しません: {settings.input_dir}",
            file=sys.stderr,
        )
        return 1

    settings.output_dir.mkdir(parents=True, exist_ok=True)

    video_files = find_video_files(settings.input_dir, settings.video_extensions)
    if not video_files:
        print(f"[INFO] 動画ファイルが見つかりませんでした: {settings.input_dir}")
        return 0

    print(f"[INFO] 検出した動画ファイル数: {len(video_files)}")
    print(f"[INFO] フレーム抽出間隔: {settings.frame_interval}")

    total_images = 0
    failed_videos = 0

    for video_path in video_files:
        print(f"[INFO] 処理開始: {video_path}")
        try:
            saved_count = extract_frames_from_video(
                video_path=video_path,
                input_dir=settings.input_dir,
                output_dir=settings.output_dir,
                frame_interval=settings.frame_interval,
            )
            total_images += saved_count
            print(f"[INFO] 書き出し完了: {video_path} -> {saved_count} 枚")
        except Exception as exc:  # noqa: BLE001
            failed_videos += 1
            print(f"[ERROR] 処理失敗: {video_path} ({exc})", file=sys.stderr)

    print(f"[INFO] 合計書き出し枚数: {total_images}")
    if failed_videos:
        print(f"[WARN] 失敗した動画数: {failed_videos}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
