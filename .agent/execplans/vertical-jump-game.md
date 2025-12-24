# 縦スクロール・ジャンピングゲーム（pygame）をMVPとして実装する

この ExecPlan は living document（実装の進捗と発見で更新する）です。ルールは `.agent/PLANS.md` に従います。仕様の最上位は `PLANS.md` です。

## Purpose / Big Picture

プレイヤが左右移動と長押しジャンプだけで上へ登り続け、「階層スコア」を伸ばす縦スクロールゲームを、pygameだけでローカル実行できる状態にします。ゲーム開始時には“番人”との対話（3択×5問+自由記述）で雰囲気を決め、見た目（色・形・名称）が変わるようにします。水位が迫る時間制限、HPとダメージ、アイテム、複数の敵、撃破演出（シェイク等）までをMVPとして揃えます。

## Progress

- [x] (2025-12-24) プロジェクト土台（uv/venv・起動エントリ）を追加する。
- [x] (2025-12-24) シーン管理（タイトル→番人対話→プレイ→ゲームオーバー）を実装する。
- [x] (2025-12-24) プレイヤ移動 + 長押しジャンプ + カメラ + 階層スコアを実装する。
- [x] (2025-12-24) 足場生成 + 水位（タイムプレッシャー） + HP を実装する。
- [x] (2025-12-24) アイテム5種（速度/ジャンプ/すり抜け/無敵/HP）を実装する。
- [x] (2025-12-24) 敵5種 + 撃破演出（シェイク/ヒットストップ/パーティクル）を実装する。
- [x] (2025-12-24) 起動手順と操作説明を README にまとめ、ローカルで動作確認する。

## Surprises & Discoveries

- （実装中に更新）

## Decision Log

- Decision: 外部API無しでテーマ生成を行う（回答→seed→パレット/形状）。
  Rationale: オフラインでも必ず動き、再現性も担保しやすい。
  Date/Author: 2025-12-24 / GPT-5.2

## Context and Orientation

現時点ではゲームコードが未実装のため、`game/` パッケージを新規作成し、`python -m game`（または `game` コマンド）で起動できるようにします。pygameの描画はアセット無しで図形ベース（rect/circle/polygon）から開始します。

## Plan of Work

1) `game/__main__.py` をエントリにし、pygame初期化とメインループを持つ `game/app.py` を呼ぶ。
2) シーン管理（Title / GuardianDialog / Play / GameOver）を `game/scenes/` に作る。
3) `game/theme.py` に、回答からテーマ（色パレット、形状、名前）を生成するロジックを追加する。
4) `game/entities/` に Player / Platform / Item / Enemy を追加し、Playシーンで更新・描画する。
5) `game/effects.py` に screen shake / hit stop / particles を追加し、敵撃破時に発火する。

## Validation and Acceptance

- `uv venv` → `source .venv/bin/activate` → `uv pip install -r requirements.txt`
- `python -m game` で起動し、以下が確認できること:
  - タイトル→番人対話（3択+自由記述×5）→ゲーム開始に遷移する。
  - ←/→で移動でき、ジャンプは長押しで高さが変わる。
  - 右上に階層スコアとHPが表示される。
  - 水位が迫り、遅いとゲームオーバーになる。
  - アイテムで一時強化が起こる。
  - 敵に触れるとダメージ、踏みつけで倒せる敵がいて、倒すとシェイク等の演出が出る。
