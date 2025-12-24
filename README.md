# 2D縦スクロール・ジャンピングゲーム（pygame）

`PLANS.md` にゲーム仕様とマイルストーンがあります。

## セットアップ（uv + venv）

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
python -m game
```

## 日本語フォントが□になる場合

環境によってはpygameのデフォルトフォントが日本語に対応していません。以下のいずれかで対応できます。

- OSの日本語フォントが入っている場合は自動検出します（Noto/IPA/Hiragino/Yu Gothic/Meiryoなど）。
- 一部の漢字が欠ける場合は、より網羅的な日本語フォント（例: Noto Sans CJK JP）を指定してください。
- 任意のフォントを指定する場合は `GAME_FONT_PATH`（単一）または `GAME_FONT_PATHS`（複数）を設定してください（複数は `:` 区切り、Windowsは `;` 区切り）。

```bash
export GAME_FONT_PATH="/path/to/NotoSansJP-Regular.otf"
python -m game
```

## 効果音（SE）

効果音は `pygame.mixer` を使って再生します。環境によって音が出せない場合でも、ゲームは無音で動作します。

- 任意の効果音に差し替える場合は `assets/sfx/*.wav` を置いてください（例: `assets/sfx/jump.wav`）。

## ハイスコア/ランキング

- `save/highscore.json` にハイスコア（最高到達階層）を保存します。
- `save/runs.json` にプレイ結果を保存し、ゲームオーバー時にTOP10ランキングを表示します。

## キャラクタ生成（ローディング）

番人の入力後、ローディングバー表示中にキャラクタを生成します（デフォルトはローカルの決定論的生成）。

- 外部コマンドで生成したい場合は `GAME_CHARACTER_GENERATE_CMD` を設定します。
  - `{prompt}` と `{out}` が置換されます（`{out}` は `save/generated_character.json` を想定）。
  - 例: `export GAME_CHARACTER_GENERATE_CMD='python scripts/gen.py --prompt \"{prompt}\" --out \"{out}\"'`

## 操作

- ← / →: 移動
- Space（または Z）: ジャンプ（長押しで貯め、離して発射）
