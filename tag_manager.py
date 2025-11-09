#!/usr/bin/env python3
"""
タグマネージャー
画像のメタデータとタグを管理するモジュール
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Set, Optional


class TagManager:
    """タグとメタデータを管理するクラス"""

    def __init__(self, metadata_file: str = "data/metadata.json"):
        """
        初期化

        Args:
            metadata_file: メタデータを保存するJSONファイルのパス
        """
        self.metadata_file = metadata_file
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> Dict:
        """
        メタデータファイルを読み込む

        Returns:
            メタデータの辞書
        """
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"警告: {self.metadata_file} の読み込みに失敗しました。新規作成します。")
                return {"images": {}, "tags": set()}
        return {"images": {}, "tags": set()}

    def _save_metadata(self):
        """メタデータをファイルに保存"""
        # ディレクトリが存在しない場合は作成
        os.makedirs(os.path.dirname(self.metadata_file), exist_ok=True)

        # setをlistに変換してJSON保存
        save_data = {
            "images": self.metadata["images"],
            "tags": list(self.metadata.get("tags", set()))
        }

        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)

    def add_image(self, filename: str, tags: List[str],
                  search_keyword: str = "", image_size: tuple = None,
                  source_url: str = "") -> bool:
        """
        画像をメタデータに追加

        Args:
            filename: 画像ファイル名
            tags: タグのリスト
            search_keyword: 検索キーワード
            image_size: 画像サイズ (width, height)
            source_url: 画像の元URL

        Returns:
            成功した場合True
        """
        # タグセットを更新
        if isinstance(self.metadata.get("tags"), list):
            self.metadata["tags"] = set(self.metadata["tags"])
        elif not isinstance(self.metadata.get("tags"), set):
            self.metadata["tags"] = set()

        self.metadata["tags"].update(tags)

        # 画像メタデータを追加
        self.metadata["images"][filename] = {
            "tags": tags,
            "search_keyword": search_keyword,
            "added_date": datetime.now().isoformat(),
            "image_size": image_size if image_size else None,
            "source_url": source_url
        }

        self._save_metadata()
        return True

    def remove_image(self, filename: str) -> bool:
        """
        画像をメタデータから削除

        Args:
            filename: 画像ファイル名

        Returns:
            成功した場合True
        """
        if filename in self.metadata["images"]:
            del self.metadata["images"][filename]
            self._save_metadata()
            return True
        return False

    def add_tags_to_image(self, filename: str, tags: List[str]) -> bool:
        """
        既存の画像にタグを追加

        Args:
            filename: 画像ファイル名
            tags: 追加するタグのリスト

        Returns:
            成功した場合True
        """
        if filename not in self.metadata["images"]:
            return False

        # タグセットを確保
        if isinstance(self.metadata.get("tags"), list):
            self.metadata["tags"] = set(self.metadata["tags"])

        # 既存のタグに追加
        existing_tags = self.metadata["images"][filename].get("tags", [])
        new_tags = list(set(existing_tags + tags))
        self.metadata["images"][filename]["tags"] = new_tags

        # グローバルタグセットを更新
        self.metadata["tags"].update(tags)

        self._save_metadata()
        return True

    def remove_tags_from_image(self, filename: str, tags: List[str]) -> bool:
        """
        画像からタグを削除

        Args:
            filename: 画像ファイル名
            tags: 削除するタグのリスト

        Returns:
            成功した場合True
        """
        if filename not in self.metadata["images"]:
            return False

        existing_tags = self.metadata["images"][filename].get("tags", [])
        new_tags = [t for t in existing_tags if t not in tags]
        self.metadata["images"][filename]["tags"] = new_tags

        self._save_metadata()
        return True

    def search_by_tags(self, tags: List[str], mode: str = "AND") -> List[Dict]:
        """
        タグで画像を検索

        Args:
            tags: 検索するタグのリスト
            mode: "AND" または "OR" 検索モード

        Returns:
            マッチした画像のメタデータリスト
        """
        results = []

        for filename, metadata in self.metadata["images"].items():
            image_tags = set(metadata.get("tags", []))
            search_tags = set(tags)

            if mode.upper() == "AND":
                # すべてのタグが含まれる
                if search_tags.issubset(image_tags):
                    results.append({"filename": filename, **metadata})
            elif mode.upper() == "OR":
                # いずれかのタグが含まれる
                if search_tags.intersection(image_tags):
                    results.append({"filename": filename, **metadata})

        return results

    def search_by_keyword(self, keyword: str) -> List[Dict]:
        """
        キーワードで画像を検索

        Args:
            keyword: 検索キーワード

        Returns:
            マッチした画像のメタデータリスト
        """
        results = []
        keyword_lower = keyword.lower()

        for filename, metadata in self.metadata["images"].items():
            # ファイル名、検索キーワード、タグから検索
            if (keyword_lower in filename.lower() or
                keyword_lower in metadata.get("search_keyword", "").lower() or
                any(keyword_lower in tag.lower() for tag in metadata.get("tags", []))):
                results.append({"filename": filename, **metadata})

        return results

    def get_all_tags(self) -> List[str]:
        """
        すべてのタグを取得

        Returns:
            タグのリスト
        """
        tags = self.metadata.get("tags", set())
        if isinstance(tags, list):
            return sorted(tags)
        return sorted(list(tags))

    def get_all_images(self) -> List[Dict]:
        """
        すべての画像のメタデータを取得

        Returns:
            画像メタデータのリスト
        """
        results = []
        for filename, metadata in self.metadata["images"].items():
            results.append({"filename": filename, **metadata})
        return results

    def get_image_metadata(self, filename: str) -> Optional[Dict]:
        """
        特定の画像のメタデータを取得

        Args:
            filename: 画像ファイル名

        Returns:
            メタデータの辞書、存在しない場合はNone
        """
        if filename in self.metadata["images"]:
            return {"filename": filename, **self.metadata["images"][filename]}
        return None

    def get_statistics(self) -> Dict:
        """
        統計情報を取得

        Returns:
            統計情報の辞書
        """
        tags = self.metadata.get("tags", set())
        if isinstance(tags, list):
            tags = set(tags)

        tag_counts = {}
        for metadata in self.metadata["images"].values():
            for tag in metadata.get("tags", []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        return {
            "total_images": len(self.metadata["images"]),
            "total_tags": len(tags),
            "tag_counts": tag_counts
        }


if __name__ == "__main__":
    # テスト用コード
    manager = TagManager()

    # テスト画像を追加
    manager.add_image(
        "test_image.jpg",
        ["キャラ", "戦士"],
        search_keyword="サムライ",
        image_size=(1920, 1080)
    )

    # 統計情報を表示
    stats = manager.get_statistics()
    print(f"総画像数: {stats['total_images']}")
    print(f"総タグ数: {stats['total_tags']}")
    print(f"タグ別画像数: {stats['tag_counts']}")
