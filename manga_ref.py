#!/usr/bin/env python3
"""
漫画参考資料管理ツール - メインスクリプト
CLI および Web UI の起動を行う
"""

import os
import sys
import argparse
import configparser
from dotenv import load_dotenv
from tag_manager import TagManager
from image_downloader import ImageDownloader
from web_ui import WebUI


def load_config():
    """設定を読み込む"""
    # 環境変数を読み込み
    load_dotenv()

    # config.ini を読み込み
    config = configparser.ConfigParser()
    if os.path.exists('config.ini'):
        config.read('config.ini', encoding='utf-8')

    # APIキーを取得（環境変数を優先）
    api_key = os.getenv('PIXABAY_API_KEY')
    if not api_key and config.has_option('API', 'PIXABAY_API_KEY'):
        api_key = config.get('API', 'PIXABAY_API_KEY')

    # 設定値を取得（デフォルト値を設定）
    settings = {
        'api_key': api_key,
        'images_dir': config.get('SETTINGS', 'IMAGES_DIR', fallback='data/images'),
        'thumbnails_dir': config.get('SETTINGS', 'THUMBNAILS_DIR', fallback='data/thumbnails'),
        'metadata_file': config.get('SETTINGS', 'METADATA_FILE', fallback='data/metadata.json'),
        'thumbnail_size': config.getint('SETTINGS', 'THUMBNAIL_SIZE', fallback=300),
        'flask_host': config.get('SETTINGS', 'FLASK_HOST', fallback='127.0.0.1'),
        'flask_port': config.getint('SETTINGS', 'FLASK_PORT', fallback=5000),
    }

    return settings


def cmd_download(args, settings):
    """画像ダウンロードコマンド"""
    if not settings['api_key']:
        print("エラー: PIXABAY_API_KEY が設定されていません")
        print("環境変数または config.ini で設定してください")
        return 1

    # ダウンローダーを初期化
    downloader = ImageDownloader(
        settings['api_key'],
        settings['images_dir'],
        settings['thumbnails_dir'],
        settings['thumbnail_size']
    )

    # タグマネージャーを初期化
    tag_manager = TagManager(settings['metadata_file'])

    # タグをリストに変換
    tags = []
    if args.tags:
        tags = [t.strip() for t in args.tags.split(',')]

    # 画像をダウンロード
    results = downloader.batch_download(
        args.keyword,
        args.count,
        tags,
        args.lang
    )

    # メタデータに追加
    for result in results:
        tag_manager.add_image(
            result['filename'],
            result.get('tags', []),
            result.get('search_keyword', ''),
            result.get('size'),
            result.get('source_url', '')
        )

    print(f"\n完了: {len(results)} 件の画像をダウンロードしました")
    return 0


def cmd_search(args, settings):
    """画像検索コマンド"""
    tag_manager = TagManager(settings['metadata_file'])

    if args.tags:
        # タグで検索
        tag_list = [t.strip() for t in args.tags.split(',')]
        results = tag_manager.search_by_tags(tag_list, args.mode)
        print(f"\nタグ検索: {', '.join(tag_list)} (モード: {args.mode})")
    elif args.keyword:
        # キーワードで検索
        results = tag_manager.search_by_keyword(args.keyword)
        print(f"\nキーワード検索: {args.keyword}")
    else:
        # すべての画像
        results = tag_manager.get_all_images()
        print("\nすべての画像:")

    print(f"検索結果: {len(results)} 件\n")

    for img in results:
        print(f"ファイル: {img['filename']}")
        print(f"  タグ: {', '.join(img.get('tags', []))}")
        print(f"  検索ワード: {img.get('search_keyword', 'N/A')}")
        print(f"  追加日時: {img.get('added_date', 'N/A')}")
        print(f"  サイズ: {img.get('image_size', 'N/A')}")
        print()

    return 0


def cmd_list_tags(args, settings):
    """タグ一覧コマンド"""
    tag_manager = TagManager(settings['metadata_file'])
    tags = tag_manager.get_all_tags()

    print(f"\n登録されているタグ ({len(tags)} 件):")
    for tag in tags:
        print(f"  - {tag}")

    return 0


def cmd_stats(args, settings):
    """統計情報コマンド"""
    tag_manager = TagManager(settings['metadata_file'])
    stats = tag_manager.get_statistics()

    print("\n=== 統計情報 ===")
    print(f"総画像数: {stats['total_images']}")
    print(f"総タグ数: {stats['total_tags']}")
    print("\nタグ別画像数:")

    # タグ別の画像数をソート
    sorted_tags = sorted(
        stats['tag_counts'].items(),
        key=lambda x: x[1],
        reverse=True
    )

    for tag, count in sorted_tags:
        print(f"  {tag}: {count} 件")

    return 0


def cmd_webui(args, settings):
    """Web UI起動コマンド"""
    if not settings['api_key']:
        print("エラー: PIXABAY_API_KEY が設定されていません")
        print("環境変数または config.ini で設定してください")
        return 1

    # Web UIを起動
    web_ui = WebUI(
        settings['api_key'],
        settings['images_dir'],
        settings['thumbnails_dir'],
        settings['metadata_file'],
        settings['thumbnail_size']
    )

    web_ui.run(
        host=settings['flask_host'],
        port=settings['flask_port'],
        debug=args.debug
    )

    return 0


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='漫画参考資料管理ツール',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用例:
  # Web UIを起動
  python manga_ref.py

  # 画像をダウンロード
  python manga_ref.py download "サムライ" --tags キャラ,戦士 --count 20

  # タグで検索
  python manga_ref.py search --tags キャラ,風景 --mode AND

  # キーワードで検索
  python manga_ref.py search --keyword サムライ

  # タグ一覧
  python manga_ref.py tags

  # 統計情報
  python manga_ref.py stats
        '''
    )

    subparsers = parser.add_subparsers(dest='command', help='コマンド')

    # Web UI コマンド（デフォルト）
    parser_webui = subparsers.add_parser('webui', help='Web UIを起動')
    parser_webui.add_argument('--debug', action='store_true', help='デバッグモード')

    # ダウンロードコマンド
    parser_download = subparsers.add_parser('download', help='画像をダウンロード')
    parser_download.add_argument('keyword', help='検索キーワード')
    parser_download.add_argument('--tags', help='タグ（カンマ区切り）')
    parser_download.add_argument('--count', type=int, default=20, help='ダウンロード数（デフォルト: 20）')
    parser_download.add_argument('--lang', default='ja', help='検索言語（デフォルト: ja）')

    # 検索コマンド
    parser_search = subparsers.add_parser('search', help='画像を検索')
    parser_search.add_argument('--tags', help='タグで検索（カンマ区切り）')
    parser_search.add_argument('--keyword', help='キーワードで検索')
    parser_search.add_argument('--mode', choices=['AND', 'OR'], default='AND', help='検索モード（デフォルト: AND）')

    # タグ一覧コマンド
    parser_tags = subparsers.add_parser('tags', help='タグ一覧を表示')

    # 統計情報コマンド
    parser_stats = subparsers.add_parser('stats', help='統計情報を表示')

    args = parser.parse_args()

    # 設定を読み込み
    settings = load_config()

    # コマンドを実行
    if args.command == 'download':
        return cmd_download(args, settings)
    elif args.command == 'search':
        return cmd_search(args, settings)
    elif args.command == 'tags':
        return cmd_list_tags(args, settings)
    elif args.command == 'stats':
        return cmd_stats(args, settings)
    elif args.command == 'webui':
        return cmd_webui(args, settings)
    else:
        # デフォルトはWeb UI起動
        args.debug = False
        return cmd_webui(args, settings)


if __name__ == "__main__":
    sys.exit(main())
