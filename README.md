# Codex Lake

Codex Lakeは、要件定義から設計・実装・検証を進めるCodexプラグインです。GPT-6 Astraを主力に使う **A1** と、Sol等を司令塔にしてAstraを重要判断へ集中させる **A2** を選べます。Codex Proを主力、Claude Proを限定利用する構成を想定しています。

[Fable Ocean](https://github.com/botarhythm/fable-ocean)のモデル選択、文書ハンドオフ、AC、2敗ルール、状態管理、F1/F2の考え方をCodex向けに適応しています。

## エントリポイント

| スキル | 用途 |
|---|---|
| `$lake` | 要件・設計・実装・検証・監査を進める |
| `$lake-review` | 独立したAstraレビュー2回と指摘の裁定 |
| `$lake-loop` | probe・case ledger・learningsによる継続検証 |

`/lake`等を文章として渡した場合もスキルへの依頼として解釈します。

## A1／A2

| 役割 | A1：通常運転 | A2：節約運転 |
|---|---|---|
| 司令塔 | GPT-6 Astra | GPT-5.6 Sol／明示選択したTerra |
| 要件・AC・重要な設計判断 | Astra | 新規コンテキストのAstraへ限定依頼 |
| 機械検証で閉じる実装 | 適切なCodex worker | Sol／Terra、小規模ならLuna |
| 失敗診断・必須監査 | Astra | Astra |
| 要件レビュー | 独立したAstraで2回 | 同じ2回を維持 |
| Claude | 必要時の別視点 | 同じ。大量の代替処理には使わない |

```text
$lake A1で、CSVレポート出力機能を追加して。
$lake A2で、承認済みの要件に沿って実装して。Astraは重要判断に集中させて。
```

ユーザー宣言を優先し、未指定はA1。残量20%以下でA2、40%以上でA1への復帰を提案しますが、これらは調整可能な運用仮値です。自動で親モデルを変更しません。Astra親から軽量workerへ委譲するだけではA2への移行完了と扱わず、申し送りと実モデル確認が必要です。

運用の詳細は[capacity-policy.md](plugins/codex-lake/skills/lake/references/capacity-policy.md)、モデルとCLIの境界は[model-contract.md](plugins/codex-lake/skills/lake/references/model-contract.md)を参照してください。

## 品質ゲート

要件v0 → Astraレビュー1 → 検証・v1 → 新規のAstraレビュー2 → 検証・v2 → 設計 → 実装 → AC・監査。

- 2回目へ1回目の指摘・disposition・会話を渡さない。
- 要件のP0/P1が未解決なら設計・実装に進まない。
- 自己修正は2回まで。AC異議・範囲外の必要性は証拠付きで返す。
- セキュリティ、不可逆操作、executor初回成果、機械ACなし、自己修正後は全件監査。
- 要件レビューは要件セット単位。通常の実装タスクごとに繰り返さない。
- 既存の操作承認を尊重し、追加課金・新しい公開等の未承認操作だけ確認する。

## 必要条件とインストール

GPT-6 Astraを利用できるCodex環境と、独立レビューを実行できるサブエージェントまたは新規Codex CLIセッションが必要です。A2には利用可能なSol/Terraを使います。Claude／Antigravityは任意です。契約名だけで無制限利用や追加APIクレジットを仮定しません。

```powershell
codex plugin marketplace add botarhythm/codex-lake
codex plugin add codex-lake@personal
```

インストール後、利用するモデルを選んだ新しいCodexタスクで開始してください。

## オフラインの補助ツール

```powershell
python plugins/codex-lake/skills/lake/scripts/capacity_policy.py request.json
python plugins/codex-lake/skills/lake/scripts/scope_size.py path/to/source
python -B -m unittest discover -s tests -v
```

残量判定ツールは明示された適用枠だけを読み、推奨をJSONで返します。モデル呼出し・設定変更・課金変更は行いません。規模計測は入力サイズの概算で、請求トークンや残枠には換算しません。入力例と結果の扱いはcapacity-policy.mdにあります。

任意のClaude呼出しは各スキルの`invoke-lake-agent.ps1`を使い、`-DryRun`で事前確認できます。`opus`／`sonnet`は世代固定ではなく利用環境のエイリアスです。

## ライセンスと出自

[MIT License](LICENSE)。Oceanから採用した手法とCodexで変更した点は[provenance.md](plugins/codex-lake/skills/lake/references/provenance.md)に記録しています。
