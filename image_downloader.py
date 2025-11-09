#!/usr/bin/env python3
"""
画像ダウンローダー
Pixabay APIを使用して画像を検索・ダウンロードするモジュール
"""

import os
import time
import hashlib
import requests
from typing import List, Dict, Optional
from PIL import Image
from io import BytesIO


class ImageDownloader:
    """画像検索・ダウンロードを行うクラス"""

    def __init__(self, api_key: str, images_dir: str = "data/images",
                 thumbnails_dir: str = "data/thumbnails",
                 thumbnail_size: int = 300):
        """
        初期化

        Args:
            api_key: Pixabay APIキー
            images_dir: 画像保存ディレクトリ
            thumbnails_dir: サムネイル保存ディレクトリ
            thumbnail_size: サムネイルのサイズ（ピクセル）
        """
        self.api_key = api_key
        self.images_dir = images_dir
        self.thumbnails_dir = thumbnails_dir
        self.thumbnail_size = thumbnail_size

        # ディレクトリを作成
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.thumbnails_dir, exist_ok=True)

        # Pixabay API エンドポイント
        self.api_url = "https://pixabay.com/api/"

    def search_images(self, keyword: str, count: int = 20,
                     lang: str = "ja") -> List[Dict]:
        """
        Pixabay APIで画像を検索

        Args:
            keyword: 検索キーワード
            count: 取得する画像数
            lang: 検索言語（ja, en等）

        Returns:
            画像情報のリスト
        """
        # 1ページあたり最大200件
        per_page = min(count, 200)

        params = {
            "key": self.api_key,
            "q": keyword,
            "lang": lang,
            "image_type": "photo",
            "per_page": per_page,
            "safesearch": "true"  # 安全な画像のみ
        }

        try:
            response = requests.get(self.api_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            images = data.get("hits", [])

            # 必要な情報のみ抽出
            results = []
            for img in images[:count]:
                results.append({
                    "id": img.get("id"),
                    "url": img.get("largeImageURL"),
                    "preview_url": img.get("previewURL"),
                    "width": img.get("imageWidth"),
                    "height": img.get("imageHeight"),
                    "tags": img.get("tags", "").split(", "),
                    "user": img.get("user"),
                    "page_url": img.get("pageURL")
                })

            return results

        except requests.RequestException as e:
            print(f"API リクエストエラー: {e}")
            return []

    def download_image(self, image_info: Dict, search_keyword: str = "") -> Optional[Dict]:
        """
        画像をダウンロードして保存

        Args:
            image_info: 画像情報の辞書
            search_keyword: 検索に使用したキーワード

        Returns:
            保存した画像の情報、失敗時はNone
        """
        url = image_info.get("url")
        if not url:
            print("画像URLが見つかりません")
            return None

        try:
            # 画像をダウンロード
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # 画像を開く
            img = Image.open(BytesIO(response.content))

            # RGBに変換（JPEG保存のため）
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')

            # ファイル名を生成（URLのハッシュ値を使用）
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            filename = f"{search_keyword}_{url_hash}.jpg".replace(" ", "_")
            filepath = os.path.join(self.images_dir, filename)

            # 既に存在する場合はスキップ
            if os.path.exists(filepath):
                print(f"既に存在します: {filename}")
                return None

            # 画像を保存
            img.save(filepath, "JPEG", quality=90)

            # サムネイルを作成
            thumbnail_path = os.path.join(self.thumbnails_dir, filename)
            self._create_thumbnail(img, thumbnail_path)

            return {
                "filename": filename,
                "filepath": filepath,
                "thumbnail_path": thumbnail_path,
                "size": img.size,
                "source_url": url,
                "page_url": image_info.get("page_url", "")
            }

        except Exception as e:
            print(f"画像のダウンロードに失敗: {url}, エラー: {e}")
            return None

    def _create_thumbnail(self, img: Image.Image, thumbnail_path: str):
        """
        サムネイルを作成

        Args:
            img: PIL Image オブジェクト
            thumbnail_path: サムネイルの保存パス
        """
        # アスペクト比を維持してリサイズ
        img_copy = img.copy()
        img_copy.thumbnail((self.thumbnail_size, self.thumbnail_size), Image.Resampling.LANCZOS)
        img_copy.save(thumbnail_path, "JPEG", quality=85)

    def batch_download(self, keyword: str, count: int = 20,
                      tags: List[str] = None, lang: str = "ja") -> List[Dict]:
        """
        キーワードで画像を一括ダウンロード

        Args:
            keyword: 検索キーワード
            count: ダウンロード数
            tags: 付与するタグのリスト
            lang: 検索言語

        Returns:
            ダウンロードした画像の情報リスト
        """
        print(f"'{keyword}' で画像を検索中...")

        # 画像を検索
        images = self.search_images(keyword, count, lang)

        if not images:
            print("画像が見つかりませんでした")
            return []

        print(f"{len(images)} 件の画像が見つかりました")

        # 画像をダウンロード
        downloaded = []
        for i, img_info in enumerate(images, 1):
            print(f"ダウンロード中 ({i}/{len(images)})...")

            result = self.download_image(img_info, keyword)
            if result:
                # タグ情報を追加
                result["tags"] = tags if tags else []
                result["search_keyword"] = keyword
                downloaded.append(result)

            # API制限を考慮して少し待機
            if i < len(images):
                time.sleep(0.5)

        print(f"\n{len(downloaded)} 件の画像をダウンロードしました")
        return downloaded

    def download_from_url(self, url: str, tags: List[str] = None,
                         keyword: str = "") -> Optional[Dict]:
        """
        URLから直接画像をダウンロード

        Args:
            url: 画像のURL
            tags: 付与するタグのリスト
            keyword: 検索キーワード（メタデータ用）

        Returns:
            保存した画像の情報、失敗時はNone
        """
        image_info = {
            "url": url,
            "page_url": url
        }

        result = self.download_image(image_info, keyword or "direct")
        if result:
            result["tags"] = tags if tags else []
            result["search_keyword"] = keyword

        return result


if __name__ == "__main__":
    # テスト用コード
    import sys

    if len(sys.argv) < 3:
        print("使用方法: python image_downloader.py <API_KEY> <検索キーワード> [枚数]")
        sys.exit(1)

    api_key = sys.argv[1]
    keyword = sys.argv[2]
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 10

    downloader = ImageDownloader(api_key)
    results = downloader.batch_download(keyword, count, tags=["テスト"])

    print(f"\n合計 {len(results)} 件の画像をダウンロードしました")
