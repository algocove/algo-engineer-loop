[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [Français](README.fr.md)

# Algorithm Engineer Loop

**実際の課題を、検証可能なアルゴリズムの解決策へ。あなたの汎用アルゴリズムエンジニアリング・アシスタント。**

## 何をするプロジェクトか

要件の整理、既存実装の調査、データ診断、実験、検証をホストAI Agentが進めるためのSkillとツール集です。独立したチャットモデルや、学習基盤そのものではありません。21種類のタスク定義と実行可能な分析・判定ツールを提供します。学習器、合成エンジン、デプロイ処理は利用するプロジェクトに接続してください。

## 対応するタスク

| 領域 | タスク |
|---|---|
| 画像 | 検出、分類、セグメンテーション、追跡、姿勢推定、OCR |
| 数値と時系列 | ヘルスバー回帰、回帰、予測、時系列イベント |
| 検索と意思決定 | 検索、異常検知、推薦・ランキング |
| 言語と音声 | NLP、RAG、音声イベント、音声認識 |
| 複合・運用 | マルチモーダル、モデル圧縮、データ合成、デプロイ |

タスク定義があることと、21種類の学習器が同梱されていることは別です。

## 制御された研究ループ

autoresearch、Google Research RRSI、AI Scientistを参考にしています。評価器とデータ分割を固定し、同じ予算で候補を比較します。変更数の上限は段階的に減らし、複数seedの変動、検証グループの退行、コストを調べてkeep/discardを記録します。外部レビュアーのcritic記録も必要です。

`research_gate.py`は実験証拠を判定します。学習実行、タイムアウト、LLMレビュー、コードの復元は自動実行しません。ノイズ判定はヒューリスティックであり、統計的有意性の保証ではありません。

## 全件カバレッジ

実データの一意な開発サンプル数を拡張ラウンドごとに倍増し、宣言した全データを処理します。合成画像や重複で件数を水増しできません。未処理・不明サンプルは未完了のままです。候補の採用は最終合格ではなく、全件レビュー、固定テスト、品質・性能・デプロイの検証が必要です。

## 利用方法

```bash
git clone https://github.com/algocove/algo-engineer-loop.git
cd algo-engineer-loop
python -m unittest discover -s tests -v
python scripts/demo_optimization.py --output-dir work/optimization-demo
python scripts/demo_research.py --output-dir work/research-demo
```

デモは構築したテストデータです。実モデルの性能ではありません。出力を上書きしないため、再実行時は別のディレクトリを指定します。AgentにSKILL.mdを読ませ、課題、データ、既存コード、品質・遅延・予算の制約を渡してください。Skillとして設置する場合はリポジトリ全体をコピーします。GPUやAPIキーは基本ツールに不要です。

## 実行できる分析

全件カバレッジ、グループ均衡サンプル選択、単一要因の比較、実データと合成データの差、拒否閾値選択、多目的判定、グループ別退行、実験の採用判定、進行状態の保存を提供します。ファイルやハッシュの確認だけで正解ラベルの真正性は保証できません。

[SKILL.md](SKILL.md) · [Research](docs/research-foundations.md) · [Contracts](contracts/research.md) · [Tasks](workflows/task-catalog.md)

![Illustrative analysis; constructed fixtures](assets/optimization-reports.png)

詳細文書は英語・中国語が混在します。英語READMEが概要の基準です。本プロジェクトは [Apache License 2.0](LICENSE) を採用しています。利用条件はライセンスを参照してください。認証情報、実データ、重みをコミットしないでください。
