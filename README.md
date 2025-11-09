# 漫画参考資料管理ツール

漫画を描く際の参考資料（画像）を効率的に管理するためのツールです。Web UIとCLIの両方で操作でき、Pixabay APIを使用して画像を検索・ダウンロードし、タグで分類・検索できます。

## 機能

- **画像の自動ダウンロード**: キーワードで検索し、関連画像を一括ダウンロード（10〜30枚程度）
- **タグ管理**: カスタムタグで画像を分類（複数タグ対応）
- **検索機能**: タグ検索（AND/OR）、キーワード検索
- **Web UI**: ブラウザで画像を一覧表示・管理
- **CLI**: コマンドラインからの操作にも対応
- **メタデータ管理**: 画像サイズ、検索ワード、追加日時などを自動保存
- **サムネイル生成**: 高速表示のため自動でサムネイルを生成

## スクリーンショット

Web UIでは以下のことができます：
- 画像の検索・ダウンロード
- タグによる絞り込み
- 画像の詳細表示・タグ編集
- 画像の削除

## 必要要件

- Python 3.8 以上
- Pixabay API キー（無料）

## インストール

### 1. リポジトリのクローン

```bash
git clone <repository_url>
cd manga-tool
```

### 2. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 3. Pixabay API キーの取得

1. [Pixabay](https://pixabay.com/)でアカウントを作成
2. [API ドキュメント](https://pixabay.com/api/docs/)にアクセス
3. APIキーをコピー

**API制限**: 無料プランは1時間あたり500リクエストまで

### 4. 環境変数の設定

#### 方法1: 環境変数で設定（推奨）

```bash
export PIXABAY_API_KEY="your_api_key_here"
```

#### 方法2: .envファイルで設定

```bash
echo "PIXABAY_API_KEY=your_api_key_here" > .env
```

#### 方法3: config.iniファイルで設定

```bash
cp config.ini.example config.ini
# config.ini を編集してAPIキーを設定
```

## 使い方

### Web UIモード（推奨）

Web UIを起動：

```bash
python manga_ref.py
```

または：

```bash
python manga_ref.py webui
```

ブラウザで http://127.0.0.1:5000 にアクセスします。

### CLIモード

#### 画像をダウンロード

```bash
# 基本的な使い方
python manga_ref.py download "サムライ" --count 20

# タグを付けてダウンロード
python manga_ref.py download "風景" --tags 背景,自然 --count 30

# 英語で検索
python manga_ref.py download "warrior" --lang en --count 15
```

#### 画像を検索

```bash
# タグでAND検索
python manga_ref.py search --tags キャラ,戦士 --mode AND

# タグでOR検索
python manga_ref.py search --tags 風景,建物 --mode OR

# キーワードで検索
python manga_ref.py search --keyword サムライ
```

#### タグ一覧を表示

```bash
python manga_ref.py tags
```

#### 統計情報を表示

```bash
python manga_ref.py stats
```

## ディレクトリ構成

```
manga-tool/
├── manga_ref.py           # メインスクリプト
├── image_downloader.py    # 画像ダウンローダー
├── tag_manager.py         # タグマネージャー
├── web_ui.py              # Web UIサーバー
├── config.ini.example     # 設定ファイルのサンプル
├── requirements.txt       # 依存パッケージ
├── README.md              # このファイル
├── templates/             # HTMLテンプレート
│   └── index.html
├── static/                # 静的ファイル
│   └── style.css
└── data/                  # データディレクトリ
    ├── images/            # ダウンロードした画像
    ├── thumbnails/        # サムネイル画像
    └── metadata.json      # メタデータ
```

## 設定ファイル（config.ini）

`config.ini.example` をコピーして `config.ini` を作成し、必要に応じて設定を変更できます：

```ini
[API]
PIXABAY_API_KEY = your_api_key_here

[SETTINGS]
DATA_DIR = data
IMAGES_DIR = data/images
THUMBNAILS_DIR = data/thumbnails
METADATA_FILE = data/metadata.json
THUMBNAIL_SIZE = 300
DEFAULT_DOWNLOAD_COUNT = 20
FLASK_PORT = 5000
FLASK_HOST = 127.0.0.1
```

## トラブルシューティング

### APIキーエラー

```
エラー: PIXABAY_API_KEY が設定されていません
```

→ 環境変数、.env、またはconfig.iniでAPIキーを設定してください

### 画像が見つからない

```
画像が見つかりませんでした
```

→ 検索キーワードを変更するか、言語設定（--lang）を試してください

### API制限エラー

Pixabay無料プランは1時間500リクエストまでです。制限に達した場合は時間をおいて再度お試しください。

### ポートが使用中

```
Address already in use
```

→ ポート5000が既に使用されています。config.iniでFLASK_PORTを変更してください

## よくある質問

**Q: 他の画像検索APIは使えますか？**

A: 現在はPixabayのみ対応していますが、image_downloader.pyを拡張することで他のAPI（Unsplash、Pexelsなど）も追加可能です。

**Q: 画像の著作権は大丈夫ですか？**

A: Pixabayの画像は商用利用可能なフリー素材ですが、利用規約を確認してください。参考資料として個人利用する分には問題ありません。

**Q: ダウンロードした画像を別の場所に移動できますか？**

A: data/images/の画像ファイルを移動した場合、metadata.jsonも手動で更新する必要があります。

**Q: タグは日本語と英語どちらが良いですか？**

A: どちらでも問題ありません。自分が管理しやすい方を選んでください。

## ライセンス

MIT License

## 貢献

バグ報告や機能リクエストは Issue でお願いします。プルリクエストも歓迎します。

## 作者

漫画家の資料管理を効率化するために作成されました。

## 今後の追加予定機能

- [ ] 複数の画像検索API対応（Unsplash、Pexels）
- [ ] 画像の類似度検索
- [ ] コレクション機能（画像をプロジェクト別に分類）
- [ ] エクスポート機能（ZIPでまとめてダウンロード）
- [ ] 画像編集機能（トリミング、リサイズ）

## 変更履歴

### v1.0.0 (2024-11-09)
- 初回リリース
- Pixabay APIによる画像検索・ダウンロード
- タグ管理機能
- Web UI実装
- CLI実装
