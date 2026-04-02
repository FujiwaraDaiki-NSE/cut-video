# cut-video

指定した入力ディレクトリ配下の動画を再帰的に検出し、指定フレーム間隔ごとに画像へ切り出すツールです。`docker compose` から実行できます。

## できること

- 入力ディレクトリ配下を再帰走査して複数動画を検出
- `FRAME_INTERVAL=300` のように指定したフレーム間隔で JPG を出力
- 出力先では入力ディレクトリからの相対パスを維持しつつ、動画ごとにサブディレクトリを作成

出力例:

```text
output_images/
└── nested/
    └── sample_video/
        ├── sample_video_frame_00000000.jpg
        ├── sample_video_frame_00000300.jpg
        └── sample_video_frame_00000600.jpg
```

## 使い方

1. `.env.sample` をコピーして `.env` を作成します。

```bash
cp .env.sample .env
```

2. `.env` を編集して入出力ディレクトリとフレーム間隔を設定します。

```env
HOST_INPUT_DIR=./input_videos
HOST_OUTPUT_DIR=./output_images
FRAME_INTERVAL=300
VIDEO_EXTENSIONS=.mp4,.mov,.avi,.mkv
```

3. 必要なら入力ディレクトリを作成して動画を置きます。

```bash
mkdir -p input_videos output_images
```

4. `docker compose` で実行します。

```bash
docker compose up --build
```

単発実行だけしたい場合:

```bash
docker compose run --rm frame_extractor
```

## ローカル実行

Docker を使わずにローカル実行したい場合は次の通りです。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export INPUT_DIR=./input_videos
export OUTPUT_DIR=./output_images
export FRAME_INTERVAL=300
python3 app/extract_frames.py
```

## テスト

```bash
python3 -m pytest
```
