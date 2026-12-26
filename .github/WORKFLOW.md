# GitHub Actions と自動更新

## workflow の一覧

| workflow | 役割 | 起動する条件 |
| -------- | ---- | ------------ |
| [`test`](workflows/test.yaml) | 記事・ビルド・ブラウザでの表示・Docker イメージの確認 | `main` への PR と push、手動 |
| [`deploy`](workflows/deploy.yaml) | Docker イメージを GHCR に push し、`release` ブランチを更新 | `main` への push、手動、`flake-update` の最後 |
| [`flake-update`](workflows/flake-update.yaml) | `flake.lock` と `Dockerfile` の Zola を更新 | 毎週水曜 12:00 (JST)、手動 |

### test

- `check` (**必須チェック**)
  - OGP 画像の生成、`zola check --skip-external-links`、`zola build` を実行します。
  - [`scripts/smoke-test.sh`](../scripts/smoke-test.sh) で、サイトマップの全ページをブラウザ ([agent-browser](https://github.com/vercel-labs/agent-browser)) で開き、CSS・画像・数式 (KaTeX)・図 (mermaid)・PDF リンクのボタンが表示されるか確認します。存在しないページが 404 になることも確認します。
  - Docker イメージをビルドして起動し、ページと OGP 画像を取得できるか確認します (イメージは push しません)。
- `external-links` (必須ではない)
  - 外部リンクも含めて `zola check` を実行します。
  - 相手のサイトの障害でも失敗するので、必須にしていません。

> [!WARNING]
> `check` のジョブ名を変える場合は、ruleset `protect-main` と `flake-update.yaml` の 2 か所 (`job()` の中と `context=check`) も合わせて変更してください。

## 自動更新

どの更新も、`check` が成功した場合だけ `main` に入り、そのまま本番にデプロイされます。
`check` では、CSS や図が読み込まれないことは検知できますが、レイアウトの崩れまでは検知できません。
また、`docker/login-action` はデプロイでしか使わないので、不具合があっても merge 後のデプロイで初めてわかります (デプロイが失敗しても、本番は前の版のまま動き続けます)。

### Renovate

設定は [`renovate.json`](../renovate.json) にあります。毎日 0 時台 (JST) に更新を確認します。

| 更新の種類 | 扱い |
| ---------- | ---- |
| GitHub Actions、`Dockerfile` のイメージ、`og/requirements.txt` の major / minor / patch | 公開から 7 日後に自動 merge |
| GitHub Actions の SHA 固定 (`pinDigest`) | 自動 merge |
| 同じバージョンのまま SHA だけが変わる更新 (`digest`) | 手動で merge (タグが差し替えられた可能性があるため) |
| `s0/git-publish-subdir-action` | 手動で merge (バージョンではなく `develop` ブランチを参照しているので、更新は `digest` として届く) |
| `Dockerfile` の Zola | 対象外 (`flake-update` が更新) |

セキュリティ更新は、時間帯や 7 日の待機に関係なく届くことがあります。

### flake-update

CI (`flake.lock`) と本番 (`Dockerfile`) の Zola を、同じバージョンに揃えて更新します。

1. `flake.lock` を更新し、その nixpkgs にある Zola のバージョンを `Dockerfile` に書き込む
2. `flake-update` ブランチに push し、`test` を起動する
3. `check` が成功したら、結果を commit status として付ける
4. PR を作って `main` に merge する
5. `deploy` を起動する

更新がなければ、1 で終了します。

`GITHUB_TOKEN` による push や merge では、ほかの workflow の push トリガーが起動しません。そのため、`test` と `deploy` を明示的に起動しています。

## 表示の確認を手元で実行する

Chrome か Chromium が必要です。

```shell
nix develop --command scripts/smoke-test.sh
```

本番と同じ `/blog` 配下で配信して確認します。記事を増やすと、自動で確認の対象に入ります。
`/sample/` の記事に数式と図があることを前提にしているので、この記事を消したり URL を変えたりする場合は、`scripts/smoke-test.sh` も直してください。

## 必要な GitHub の設定

リポジトリのファイルには含まれない設定です。変えると自動更新が止まることがあります。

| 場所 | 設定 |
| ---- | ---- |
| 組織の Settings → Actions → General | 「Allow GitHub Actions to create and approve pull requests」をオン (オフだと、リポジトリ側でオンにできません) |
| リポジトリの Settings → Actions → General | 同じ項目をオン。既定の権限は「Read repository contents and packages permissions」 (書き込みが必要な workflow は、`permissions` で個別に指定) |
| リポジトリの Settings → General | 「Allow auto-merge」をオン |
| ruleset `protect-main` | `main` の削除と force push を禁止し、GitHub Actions の `check` を必須にする。リポジトリの管理者はバイパス可能 |
| ruleset `auto review with copilot` | `main` への変更に PR を必須にする (必要な承認は 0 件) |
| GitHub App | Renovate をインストール |

> [!WARNING]
> 承認を 1 件以上必須にすると、自動 merge が止まります。

## 困ったとき

| 状況 | 対応 |
| ---- | ---- |
| Renovate の PR が開いたまま | `check` が失敗していれば原因を直します。成功していれば、手動で merge する種類の更新か確認します |
| `check` の Smoke Test が失敗した | ログの `FAIL` の行と、その下に出る原因を確認します。KaTeX と mermaid は CDN (jsDelivr) から読み込むので、CDN の障害でも失敗します。その場合は、時間をおいて再実行してください |
| `flake-update` が失敗した | `main` は変わらず、翌週また実行されます。続く場合は、Actions のログを確認してください |
| `flake-update` の PR に、ジョブのない `test` の失敗が残っている | `flake-update` 自体が成功していれば、対応は不要です |
| `flake-update` が定期実行されない | 60 日間リポジトリに活動がないと、GitHub が定期実行を止めます。Actions の画面から再開してください |

`flake-update` を手動で実行する場合:

```shell
gh workflow run flake-update.yaml --ref main
```
