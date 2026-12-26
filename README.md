# Ultra-Coins の Blog

[![deploy](https://github.com/ultra-coins/ultra-coins-blog/actions/workflows/deploy.yaml/badge.svg?branch=main)](https://github.com/ultra-coins/ultra-coins-blog/actions/workflows/deploy.yaml)
[![test](https://github.com/ultra-coins/ultra-coins-blog/actions/workflows/test.yaml/badge.svg?branch=main)](https://github.com/ultra-coins/ultra-coins-blog/actions/workflows/test.yaml)
[![Zola](https://img.shields.io/badge/Zola-000000?logo=zola&logoColor=white)](https://www.getzola.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![nginx](https://img.shields.io/badge/nginx-009639?logo=nginx&logoColor=white)](https://nginx.org/)
[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Nix](https://img.shields.io/badge/Nix-5277C3?logo=nixos&logoColor=white)](https://nixos.org/)

このレポジトリは、Ultra-Coins のブログとして機能します。

ブログは、[Zola](https://www.getzola.org/) という SSG(静的サイトジェネレータ)を使用しています。

デザインは Ultra-Coins のウェブサイト ([ultra-coins-website](https://github.com/ultra-coins/ultra-coins-website)) と統一しています。

## 記事を書くときのルール

1. 適当に作成するディレクトリ名で branch を切ってから、作業に取りかかってください。
2. 記事の追加方法は、以下の「記事の追加方法」を参照してください。

## 記事の追加方法

適当なディレクトリを`content`配下に作成し、その中に`index.md`を作成する。

`index.md`のテンプレート

```md
+++
title = "タイトル"
date = 2000-01-01
authors = ["執筆者"]
# 任意: 記事一覧や OGP / 検索エンジンに表示される説明文 (省略時は本文の最初の段落)
description = "記事の説明"
# 任意: 更新日 (記事ページに表示され、サイトマップ等にも反映されます)
updated = 2000-01-02
[taxonomies]
tags = ["Ultra-Coins", "network"]
# 任意: OGP 画像に入れるタイトル (タイトルが長くて画像で省略される場合に、短いものを指定)
[extra]
og_title = "短いタイトル"
+++
```

> [!WARNING]
> タグ名の表記揺れを防ぐために、`TAG_LIST.md`を確認して、存在しないタグを付けたい場合は、`TAG_LIST.md`にタグ名を追記してください。
>
> **※すでに存在しているタグの別名表記を追加するのは、やめてください。**
>
> [TAG_LIST.mdのリンク](TAG_LIST.md)

> [!WARNING]
> すでに存在するディレクトリ名は使用できません。

> [!NOTE]
> ディレクトリ名が記事の URI を識別する際の名前になります。

> [!NOTE]
> 画像などは作成したディレクトリに配置してください。

> [!NOTE]
> SNS で共有したときの OGP 画像は、`title`・`date`・`authors` から自動で生成されます (「[各記事の OGP 画像](#各記事の-ogp-画像)」を参照)。

> [!NOTE]
> 記事のタイトルが`<h1>`になるので、本文の見出しは`#`(h1) からでも`##`(h2) からでも構いません。
> 見出しは自動で目次 (PC 表示時に右側に表示) になります。

## Ultra-Coins の Blog 特有の記法

`{% <名前> %}...{% </名前> %}` や `{{ <名前 ... /> }}` は、`templates/components.html` に定義されている Tera の component です。

### Code Block

使用できる言語の一覧は以下を参照してください。

https://www.getzola.org/documentation/content/syntax-highlighting/

#### 例

````
```rs
fn main() {
    println!("Hello, world!");
}
```
````

![codeblock](assets/codeblock.png)

### 画像

```
{{ <image path="/content/<ディレクトリ名>/image.jpg" /> }}
```

`path` は、リポジトリのルートからのパス (`/content/...`) で書きます。

image は、以下のオプションを追加できます。(Blog の sample ページを参照)

| オプション        | 説明                                                                   |
| ----------------- | ---------------------------------------------------------------------- |
| `width={int}`     | 横幅 (px)。`height` も指定した場合は、その大きさに切り抜きます。       |
| `height={int}`    | 高さ (px)。                                                            |
| `caption="String"`| 画像の下にキャプションを表示します。`alt` を省略した場合は代替テキストにもなります。 |
| `alt="String"`    | 画像の代替テキスト (スクリーンリーダー等で読み上げられます)。          |

`width`も`height`も指定しない場合は、本文の横幅いっぱいに表示されます。

> [!NOTE]
> `width`や`height`に非常に大きな自然数を入れた場合でも、本文の横幅と画面の高さに収まるように縮小されます。
>
> (css のレイアウトを壊そうとしても、壊せないようにしているということです。)

#### `width`,`height`,`caption`を全て適用した例

```
{{ <image path="/content/sample/image.jpg" width={1000} height={200} caption="captionの例" /> }}
```

![image](assets/image.png)

> [!NOTE]
> 画像は自動で WebP に変換・縮小されるので、元の画像のサイズは気にしなくて良いです。

### PDF (スライドなどの資料)

PDF は、記事のディレクトリに置いて普通のリンクとして書くだけで構いません。

```md
- 資料: [発表タイトル](slide.pdf)
```

PDF へのリンクには、自動で次のものが付きます (`static/js/pdf-links.js`)。

- `PDF` の表示
- 「表示」ボタン: リンクの下にビューアを開きます (押すまで PDF は読み込まれません)
- 「別タブで開く」ボタン
- 「ダウンロード」ボタン

リンク自体は新しいタブで開きます。

> [!NOTE]
> スマートフォンなど、ページ内で PDF を表示できないブラウザ (Android の Chrome など) では、「表示」ボタンは出ません (「別タブで開く」「ダウンロード」は使えます)。
> スクリプトは、PDF へのリンクがある記事でのみ読み込まれます。

> [!WARNING]
> PDF のファイルサイズが大きいと、読む人の通信量が増えます。
> 写真を多く含むスライドなどは、公開前に圧縮してください (例: `gs -sDEVICE=pdfwrite -dPDFSETTINGS=/ebook -o out.pdf in.pdf`)。

### KaTeX (数式)

```
$$
#この中に数式を書く
$$
```

#### 例

```
$$
\frac{dy}{dx} + p(x) y^2 + q(x) y + r(x) = 0
$$
```

![katex](assets/katex.png)

インライン数式は `\\( ... \\)` と書きます (Markdown のエスケープで `\` が 1 つ消えるため、`\` を 2 つ重ねます)。

```
円の面積は \\( \pi r^2 \\) です。
```

> [!NOTE]
> KaTeX は、本文中に `$$`、`\(`、`\[` のいずれかを含む記事でのみ読み込まれます。

### mermaid (図)

```
{% <mermaid> %}
#この中に mermaid のコードを書く
{% </mermaid> %}
```

#### 例

```
{% <mermaid> %}
flowchart LR
rdb["PostgreSQL (RDB)"] <--> server["server (main)"]
graphdb["Neo4j (GraphDB)"] <--> server["server (main)"]
meilisearch["Meilisearch (検索エンジン)"] <--> server["server (main)"]
cloudflare["Cloudflare R2 (画像保存)"] <--> image-server["image-server (画像専用)"]
server["server (main)"] <--> client["client"]
image-server["image-server (画像専用)"] <--> client["client"]
{% </mermaid> %}
```

![mermaid](assets/mermaid.png)

> [!NOTE]
> mermaid は、mermaid の component を使用している記事で、図が画面に近づいたときにだけ読み込まれます (ページの表示を遅くしないため)。
> 図は縮小せずに本来の大きさで表示し、本文の幅に収まらない場合は横にスクロールできます (スマートフォンでも文字が読めるようにするため)。

### note / tip / important / warning / caution

```
{% <note> %}
ここに note の内容を書く (Markdown が使えます)
{% </note> %}
```

`note` の部分を `tip`、`important`、`warning`、`caution` に置き換えると、それぞれの表示になります。

#### 例

```
{% <note> %}
これは note です。
{% </note> %}
```

![note](assets/note.png)

![tip](assets/tip.png)

![important](assets/important.png)

![warning](assets/warning.png)

![caution](assets/caution.png)

## 使用した SSG

Zola 0.23 (`flake.nix` / `Dockerfile` でバージョンを管理しています)

## レスポンシブ対応

対応済み

## ディレクトリ構成

```
.
├── config.toml          # Zola の設定 (base_url やサイト共通の値は [extra] に置いています)
├── TAG_LIST.md          # 使用しているタグの一覧
├── content/             # 記事 (1 記事 = 1 ディレクトリ)
├── assets/              # README 用の画像
├── Dockerfile           # 本番用イメージ (OGP 画像の生成 → Zola でビルド → nginx で配信)
├── compose.yaml         # ローカルで Docker イメージを確認するための設定
├── lefthook.yml         # commit 前の自動チェックの設定
├── scripts/smoke-test.sh # 全ページの表示をブラウザで確認するスクリプト (CI でも実行されます)
├── release/             # 本番環境 (Traefik 配下) 用の compose ファイル
├── nginx/nginx.conf     # コンテナ内の nginx の設定 (/blog 配下での配信に対応)
├── og/
│   ├── generate.py      # 各記事の OGP 画像の生成スクリプト (出力先: static/og/, キャッシュ: og/.cache.json)
│   ├── requirements.txt # 生成スクリプトの依存 (Pillow)
│   ├── background.png   # OGP 画像の背景
│   └── fonts/           # OGP 画像用のフォント (OFL)
├── sass/base.scss       # スタイルシート (色などのデザイントークンは ultra-coins-website と共通)
├── static/              # favicon・アイコン・Web App Manifest・サイト共通の OGP 画像・処理済み画像のキャッシュ (processed_images)
│   └── js/
│       ├── pdf-links.js # PDF へのリンクにビューア・ダウンロードボタンを付けるスクリプト
│       └── mermaid.js   # mermaid の図を (画面に近づいたときに) 描画するスクリプト
└── templates/
    ├── base.html            # 全ページ共通の <head>・ヘッダー・フッター
    ├── index.html           # 記事一覧ページ (トップ)
    ├── page.html            # 記事ページ
    ├── taxonomy_list.html   # タグ一覧ページ
    ├── taxonomy_single.html # タグごとの記事一覧ページ
    ├── 404.html             # 404 ページ
    ├── partials.html        # テンプレート用の component (記事カード、タグ、目次など)
    ├── components.html      # 記事 (Markdown) 用の component (note, image, mermaid など)
    ├── rss.xml              # RSS (Zola 組み込みのものを上書き)
    └── sitemap.xml          # サイトマップ (Zola 組み込みのものを上書き)
```

### templates の構造

以下、疑似 html で表現している

```
<base.html>
  <index.html> / <page.html> / <taxonomy_list.html> / <taxonomy_single.html> / <404.html>
</base.html>
```

## components を置く場所

Zola 0.23 で shortcodes とマクロは廃止されたため、Tera の components を利用しています。
`{% component 名前(引数) %}...{% endcomponent 名前 %}`の形式で定義してください。

- 記事 (Markdown) から使うもの: `templates/components.html`
- テンプレートから使うもの: `templates/partials.html`

## 環境の Setup

### 非 Nix ユーザーの場合

以下を参考に zola をインストールしてください。

https://www.getzola.org/documentation/getting-started/installation/

各記事の OGP 画像をローカルで生成する場合は、Python 3.11 以上と Pillow (`pip install -r og/requirements.txt`) も必要です。

### Nix ユーザーの場合 (flake を利用できる場合)

```shell
nix develop -c $SHELL
```

zola、OGP 画像の生成に使う Python・Pillow、UI の確認に使える agent-browser、commit 前のチェックに使う lefthook などが使えるようになります。

## ローカルでの確認

```shell
# 開発サーバー (http://127.0.0.1:1111)
zola serve

# リンク切れ等のチェック (CI でも実行されます)
zola check

# 各記事の OGP 画像の生成 (OGP 画像を確認したいときだけ)
python3 og/generate.py
```

> [!NOTE]
> `config.toml` の `base_url` は本番の URL (`https://ultra.coins.tsukuba.ac.jp/blog`) になっています。
> `zola serve` はこれをローカルのアドレスに置き換えるので、そのまま確認できます。
> `docker compose up` でビルドしたものは本番の URL を向くため、リンクや CSS を確認したい場合は `zola serve` を使ってください。

## commit 前の自動チェック

[lefthook](https://lefthook.dev/) で、`git commit` のたびに以下を実行します (設定は [`lefthook.yml`](lefthook.yml))。
失敗すると commit は中止されるので、表示されたエラーを直してから、もう一度 commit してください。

| 名前 | 内容 | 対象 |
| ---- | ---- | ---- |
| `fmt` | `nixfmt` で整形 (整形結果は自動で commit に含まれます) | commit する `*.nix` |
| `shellcheck` | シェルスクリプトの確認 | commit する `*.sh` |
| `actionlint` | GitHub Actions の workflow の確認 | commit する `.github/workflows/*.yaml` |
| `build` | OGP 画像の生成、`zola check` (外部リンクは除く) と `zola build` | 毎回 |
| `gitleaks` | パスワードや API キーなどが含まれていないかの確認 | 毎回 |

### 準備

- Nix ユーザーの場合: `nix develop` (または direnv) で環境に入ると、自動で有効になります。commit も、その環境の中で行ってください (外で実行すると、`zola` などが見つからず失敗することがあります)。
- 非 Nix ユーザーの場合: 使わなくても構いません (記事のチェックは CI でも実行されます)。使う場合は、zola・Python・Pillow に加えて lefthook・gitleaks をインストールして `lefthook install` を実行してください。`*.nix`・`*.sh`・workflow を変更するときは、nixfmt・shellcheck・actionlint も必要です。

### 手動での実行・スキップ

```shell
# commit せずに実行 (git add した変更が対象)
lefthook run pre-commit

# チェックせずに commit (急ぎのときだけ)
git commit --no-verify
```

## OGP 画像・meta 情報

SNS などでリンクを共有したときに表示される画像 (OGP 画像) と、`<head>` の meta 情報についてです。

### 各記事の OGP 画像

記事ページの OGP 画像は、記事ごとにタイトル入りのものを自動で生成しています。
記事を書く人が画像を用意する必要はありません。

![各記事の OGP 画像の例](assets/og-image.png)

- 生成スクリプトは `og/generate.py` です。各記事の front matter から、次の内容を画像に入れます。
  - `title`
  - `date`
  - `authors`
- 背景は ultra-coins-website のファーストビュー (文字なし) の `og/background.png` です。
- フォントは `og/fonts/` の Sawarabi Gothic と Krona One で、どちらも SIL Open Font License です。
- 出力先は `static/og/<記事のパス>.png` (例: `content/sample/index.md` → `static/og/sample.png`) で、git 管理外です。
- サイズは 2400×1260 (1200×630 の 2 倍) です。
- タイトルの折り返しでは、日本語の禁則処理と行の長さの均等化をします。
  - 長いタイトルは、フォントを段階的に小さくして最大 3 行に収めます。
  - それでも収まらない場合は、末尾を「…」で省略します。
- `draft = true` の記事と `title` のない記事は生成しません。
- タイトルが長くて省略される場合は、front matter の `[extra] og_title` に画像用の短いタイトルを書けます。
  - ページの `<title>` や `og:title` は元のタイトルのままです。
- 生成された画像は、`templates/base.html` で `og:image` に使われます。
  - 画像が見つからない記事では、サイト共通の OGP 画像が使われます。
  - `og:image:width` / `og:image:height` / `og:image:type` は画像ファイルから自動で設定されます。

#### いつ生成されるか

| 場面                     | 生成方法                                                                 |
| ------------------------ | ------------------------------------------------------------------------ |
| Docker でのビルド (本番) | `Dockerfile` の `og` ステージ (Python + Pillow) で生成し、Zola のビルドに渡します |
| CI (Pull Request)        | `zola check` の前に生成します (スクリプトが壊れていないかの確認も兼ねます) |
| ローカル                 | 必要なときに手動で生成します (下記)                                      |

ローカルで確認する場合は、以下を実行してから `zola serve` してください。
Python 3.11 以上と Pillow が必要です (`nix develop` に含まれています。非 Nix ユーザーは `pip install -r og/requirements.txt`)。

```shell
python3 og/generate.py           # 新しい記事・変更された記事の分だけ生成
python3 og/generate.py --force   # 全記事を生成し直す
```

#### 記事が増えたとき

記事を追加・変更・削除しても、OGP 画像のために作業する必要はありません。
`og/generate.py` は、記事が増えても素早く・安全に動くようにしています。

- **差分だけ生成**
  - タイトル・日付・作成者が変わった記事だけを生成し直します。
  - スクリプト・背景・フォントを変えた場合は、全記事を生成し直します。
  - 判定に使う情報は `og/.cache.json` に保存されます (git 管理外)。
- **並列で生成**
  - CPU のコア数に応じて並列に生成します。
  - 100 記事を一から生成しても数秒です。
- **不要な画像を自動で削除**
  - 削除・改名・下書き (`draft = true`) にした記事の画像は、自動で削除されます。
- **入れ子のディレクトリにも対応**
  - `content/<セクション>/<記事>/index.md` のような入れ子にも対応しています。
  - front matter の `path` / `slug` にも対応しています。
- **エラーの報告**
  - front matter が壊れている記事や、URL が重複している記事があると、そのファイル名を表示します。
  - その場合も、ほかの記事の画像は生成されます。
  - 最後に終了コード 1 で終わるので、CI (Pull Request) で気付けます。

> [!WARNING]
> front matter は TOML (`+++`) で書いてください。YAML (`---`) はエラーになります。

> [!TIP]
> デザインを変える場合は、`og/generate.py` の先頭にある色やレイアウトの定数を編集してください。
> 背景を差し替える場合は、`og/background.png` を 2400×1260 の画像に置き換えてください。

### サイト共通の OGP 画像

トップページ・タグページなど、記事以外のページでは `static/og-image.png` を使います。
これは ultra-coins-website のファーストビューを 2400×1260 で撮影したものです。

### favicon・アイコン

ultra-coins-logo の `ultra-coins-square-black-background.svg` から作成しています。

| ファイル                           | 用途                                       |
| ---------------------------------- | ------------------------------------------ |
| `static/favicon.svg`               | ブラウザのタブ (対応ブラウザ)              |
| `static/favicon.ico`               | ブラウザのタブ (16 / 32 / 48 px)           |
| `static/apple-touch-icon.png`      | iOS のホーム画面 (180 px)                  |
| `static/icons/icon-192.png`, `static/icons/icon-512.png` | Web App Manifest 用 |
| `static/icons/icon-maskable-512.png` | Android 用 (切り抜かれても欠けないよう余白付き) |
| `static/site.webmanifest`          | Web App Manifest                           |

### meta 情報

`templates/base.html` で、ページの種類に応じて以下を出力しています。

- `title` / `description`
  - 記事ページでは、front matter の `description` を使います。
  - 省略した場合は、本文の最初の段落 (最大 120 文字) を使います。
- `canonical`
  - 404 ページだけは `noindex` にしています。
- OGP (`og:*`)
  - 記事ページでは、`article:published_time` / `article:modified_time` / `article:tag` も出力します。
- X (Twitter) カード
  - `summary_large_image` で表示します。
  - `twitter:creator` は `config.toml` の `[extra] twitter_creator` で設定します。
  - 公式アカウントがないため、`twitter:site` は出力していません。
- 構造化データ (JSON-LD)
  - トップページは `WebSite`、記事ページは `BlogPosting` です。
- `author`, `color-scheme`, `theme-color`, `format-detection`

## 依存関係の自動更新

依存関係は、Renovate と `flake-update` workflow が自動で更新します。
`test` workflow の `check` ジョブが成功した更新だけが `main` に入り、そのまま本番にデプロイされます。

仕組み・必要な GitHub の設定・手動の対応が必要な場合については、[WORKFLOW.md](.github/WORKFLOW.md) を参照してください。

## DeepWiki

> [!WARNING]
> 生成されたdeepwikiの内容の正確性は、検証していません。

https://deepwiki.com/ultra-coins/ultra-coins-blog/

## References

https://www.getzola.org/documentation/getting-started/overview/#content

https://swaits.com/adding-mermaid-js-to-zola/

https://sippo.work/blog/20231105-deploy-zola-with-cloudflare-pages/

https://zenn.dev/com4dc/scraps/c6c0f5fb87a1f9
