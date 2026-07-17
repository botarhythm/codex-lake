# Codex Lake

Codex Lake は、**GPT-5.6 Terraを指令塔**にして、要件定義からレビュー、設計、実装、検証までを文書ベースで進めるCodex向けオーケストレーション・プラグインです。

[Fable Ocean](https://github.com/botarhythm/fable-ocean) のモデル選択、1ファイル・ハンドオフ、受け入れ条件、2敗ルール、ADR／状態管理をCodex向けに再構成しています。

## 2つのエントリポイント

| 名前 | Codexでの呼び出し | 役割 |
|---|---|---|
| Lake | `$lake` | 要件作成から設計、実装、検証、監査までの全体オーケストレーション |
| Lake Review | `$lake-review` | 要件定義をOpusで2巡レビューし、各巡の間にTerraが検証・改修するメソッド |

> Codexの正式なスキル呼び出しは `$lake` と `$lake-review`、または `/skills` からの選択です。任意のトップレベル・スラッシュコマンド `/lake` はCodexの現行仕様では作成できません。

## ワークフロー

```text
ユーザーの構想
    ↓
Terra: 要件定義 v0
    ↓
Lake Review: Opusレビュー 1巡目（読み取り専用・新規CLIセッション）
    ↓
Terra: 指摘を検証し、採用／修正／却下を記録 → 要件 v1
    ↓
Lake Review: Opusレビュー 2巡目（1巡目を読まない独立CLIセッション）
    ↓
Terra: 再検証・改修 → 要件 v2 / requirements-approved
    ↓
Terra: ADR・設計・タスク分解
    ↓
Opus 4.8 / Sonnet 5: CLI経由で実装
    ↓
AC検証 → 監査 → 完了
```

P0/P1のレビュー指摘が未解決の間は、設計・実装へ進みません。

## モデル構成

| レイヤー | モデル | 主な責務 |
|---|---|---|
| 指令塔 | Codex GPT-5.6 Terra | 要件所有、レビュー裁定、設計、タスク発行、統合、監査 |
| レビュー | Opus 4.8 | 要件の完全性・実現性・敵対的シナリオを2巡で確認 |
| 判断を残す実装 | Opus 4.8 | 複数ファイル、既存設計への適合、小さな仕様穴埋め |
| 機械的に閉じる実装 | Sonnet 5 | コマンド＋期待結果で完結する限定タスク |

OpusとSonnetはCodexの外部モデルプロバイダーとして接続せず、`claude` CLIを新規・非永続プロセスとして呼び出します。

## 必要条件

- Codex CLI／Codexデスクトップアプリ
- GPT-5.6 Terraを利用できるCodex環境
- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code/cli-usage) がインストール・認証済みであること
- 利用環境で有効なOpus 4.8／Sonnet 5のCLIモデルID

確認例:

```powershell
claude --version
claude auth status
```

`opus`／`sonnet` エイリアスは「利用環境の最新モデル」を指します。厳密にOpus 4.8／Sonnet 5へ固定する場合は、その環境が提供する完全なモデルIDを指定してください。

## インストール

### GitHubから

```powershell
codex plugin marketplace add botarhythm/codex-lake
codex plugin add codex-lake@personal
```

インストール後、新しいCodexタスクを開始してください。

### ローカルで開発する場合

```powershell
git clone https://github.com/botarhythm/codex-lake.git
cd codex-lake
codex plugin marketplace add .
codex plugin add codex-lake@personal
```

## 使い方

### プロジェクト全体をLakeで進める

```text
$lake 認証済みユーザー向けにCSVレポート出力を追加して。
```

Lakeは要件v0を作成し、`$lake-review` の2巡レビューを通過してから設計・実装へ進みます。

### 既存の要件定義だけをレビューする

```text
$lake-review docs/requirements/report-export.md を2巡レビューして。
```

Lake Reviewは次の成果物を残します。

```text
docs/requirements/<slug>.md
docs/reviews/<slug>-opus-r1.md
docs/reviews/<slug>-opus-r2.md
tasks/runs/<slug>-opus-r1.json
tasks/runs/<slug>-opus-r2.json
```

### CLI呼び出しを事前確認する

外部モデルを実行せず、生成されるコマンドだけを確認できます。

```powershell
./plugins/codex-lake/skills/lake-review/scripts/invoke-lake-agent.ps1 `
  -Mode review `
  -Model '<OPUS_4_8_MODEL_ID>' `
  -ProjectRoot 'C:\path\to\project' `
  -PromptFile 'C:\path\to\project\tasks\runs\feature-opus-r1.prompt.md' `
  -OutputFile 'C:\path\to\project\tasks\runs\feature-opus-r1.json' `
  -DryRun
```

## 品質ゲート

- ACは原則として「実行コマンド／手順 → 期待結果」で記述
- 同一モデルの自己修正は最大2回
- ACが不正なら `returned(ac-dispute)`
- スコープ外変更が必要なら `returned(blocked)`
- セキュリティ、不可逆操作、初回成果、目視AC、自己修正ありは全件監査
- 破壊操作、公開、デプロイ、本番データ、追加課金はユーザー承認で停止

## リポジトリ構成

```text
.
├── .agents/plugins/marketplace.json
├── plugins/codex-lake/
│   ├── .codex-plugin/plugin.json
│   └── skills/
│       ├── lake/
│       └── lake-review/
├── LICENSE
└── README.md
```

## ライセンス

[MIT License](LICENSE)

## 謝辞

Codex Lakeは [botarhythm/fable-ocean](https://github.com/botarhythm/fable-ocean) の方法論を基にしたCodex版です。移植基準コミットは `807445df5054bcf0db8723e9b035a512627e7230` です。
