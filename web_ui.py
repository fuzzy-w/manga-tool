#!/usr/bin/env python3
"""
Web UI
Flask を使用した Web インターフェース
"""

import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from tag_manager import TagManager
from image_downloader import ImageDownloader


class WebUI:
    """Web UIクラス"""

    def __init__(self, api_key: str, images_dir: str = "data/images",
                 thumbnails_dir: str = "data/thumbnails",
                 metadata_file: str = "data/metadata.json",
                 thumbnail_size: int = 300):
        """
        初期化

        Args:
            api_key: Pixabay APIキー
            images_dir: 画像保存ディレクトリ
            thumbnails_dir: サムネイル保存ディレクトリ
            metadata_file: メタデータファイル
            thumbnail_size: サムネイルサイズ
        """
        self.app = Flask(__name__)
        self.tag_manager = TagManager(metadata_file)
        self.downloader = ImageDownloader(
            api_key, images_dir, thumbnails_dir, thumbnail_size
        )
        self.images_dir = images_dir
        self.thumbnails_dir = thumbnails_dir

        self._setup_routes()

    def _setup_routes(self):
        """ルートを設定"""

        @self.app.route('/')
        def index():
            """メインページ"""
            return render_template('index.html')

        @self.app.route('/api/images')
        def get_images():
            """画像一覧を取得"""
            # クエリパラメータを取得
            tags = request.args.get('tags', '')
            keyword = request.args.get('keyword', '')
            mode = request.args.get('mode', 'AND')

            # 検索
            if tags:
                tag_list = [t.strip() for t in tags.split(',') if t.strip()]
                images = self.tag_manager.search_by_tags(tag_list, mode)
            elif keyword:
                images = self.tag_manager.search_by_keyword(keyword)
            else:
                images = self.tag_manager.get_all_images()

            # 日付でソート（新しい順）
            images.sort(key=lambda x: x.get('added_date', ''), reverse=True)

            return jsonify(images)

        @self.app.route('/api/tags')
        def get_tags():
            """すべてのタグを取得"""
            tags = self.tag_manager.get_all_tags()
            return jsonify(tags)

        @self.app.route('/api/stats')
        def get_stats():
            """統計情報を取得"""
            stats = self.tag_manager.get_statistics()
            return jsonify(stats)

        @self.app.route('/api/download', methods=['POST'])
        def download_images():
            """画像をダウンロード"""
            data = request.json

            keyword = data.get('keyword', '')
            count = data.get('count', 20)
            tags = data.get('tags', [])
            lang = data.get('lang', 'ja')

            if not keyword:
                return jsonify({"error": "キーワードが必要です"}), 400

            # 画像をダウンロード
            results = self.downloader.batch_download(keyword, count, tags, lang)

            # メタデータに追加
            for result in results:
                self.tag_manager.add_image(
                    result['filename'],
                    result.get('tags', []),
                    result.get('search_keyword', ''),
                    result.get('size'),
                    result.get('source_url', '')
                )

            return jsonify({
                "success": True,
                "count": len(results),
                "images": results
            })

        @self.app.route('/api/image/<filename>/tags', methods=['POST'])
        def update_image_tags(filename):
            """画像のタグを更新"""
            data = request.json
            tags = data.get('tags', [])
            action = data.get('action', 'set')  # set, add, remove

            if action == 'add':
                success = self.tag_manager.add_tags_to_image(filename, tags)
            elif action == 'remove':
                success = self.tag_manager.remove_tags_from_image(filename, tags)
            else:  # set
                # 既存のタグを削除してから追加
                metadata = self.tag_manager.get_image_metadata(filename)
                if metadata:
                    old_tags = metadata.get('tags', [])
                    self.tag_manager.remove_tags_from_image(filename, old_tags)
                    success = self.tag_manager.add_tags_to_image(filename, tags)
                else:
                    success = False

            return jsonify({"success": success})

        @self.app.route('/api/image/<filename>', methods=['DELETE'])
        def delete_image(filename):
            """画像を削除"""
            # ファイルを削除
            image_path = os.path.join(self.images_dir, filename)
            thumbnail_path = os.path.join(self.thumbnails_dir, filename)

            try:
                if os.path.exists(image_path):
                    os.remove(image_path)
                if os.path.exists(thumbnail_path):
                    os.remove(thumbnail_path)

                # メタデータから削除
                self.tag_manager.remove_image(filename)

                return jsonify({"success": True})
            except Exception as e:
                return jsonify({"error": str(e)}), 500

        @self.app.route('/images/<filename>')
        def serve_image(filename):
            """画像ファイルを配信"""
            return send_from_directory(self.images_dir, filename)

        @self.app.route('/thumbnails/<filename>')
        def serve_thumbnail(filename):
            """サムネイル画像を配信"""
            return send_from_directory(self.thumbnails_dir, filename)

    def run(self, host: str = '127.0.0.1', port: int = 5000, debug: bool = False):
        """
        サーバーを起動

        Args:
            host: ホスト
            port: ポート番号
            debug: デバッグモード
        """
        print(f"\n漫画参考資料管理ツール Web UI")
        print(f"アクセス: http://{host}:{port}")
        print(f"終了: Ctrl+C\n")

        self.app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv

    # 環境変数を読み込み
    load_dotenv()

    api_key = os.getenv('PIXABAY_API_KEY')
    if not api_key:
        print("エラー: PIXABAY_API_KEY 環境変数が設定されていません")
        print("設定方法: export PIXABAY_API_KEY='your_api_key'")
        sys.exit(1)

    # Web UIを起動
    web_ui = WebUI(api_key)
    web_ui.run(debug=True)
