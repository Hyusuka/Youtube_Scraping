"""
YouTube Comment Scraper - Core scraping engine.
Uses YouTube Data API v3 to fetch all comments from a video.
"""

import time
from typing import Callable, Optional
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class VideoInfo:
    """Stores video metadata."""

    def __init__(self, video_id: str, title: str, channel: str,
                 published_at: str, view_count: int, like_count: int,
                 comment_count: int, description: str, thumbnail_url: str):
        self.video_id = video_id
        self.title = title
        self.channel = channel
        self.published_at = published_at
        self.view_count = view_count
        self.like_count = like_count
        self.comment_count = comment_count
        self.description = description
        self.thumbnail_url = thumbnail_url

    def to_dict(self) -> dict:
        return {
            "video_id": self.video_id,
            "title": self.title,
            "channel": self.channel,
            "published_at": self.published_at,
            "view_count": self.view_count,
            "like_count": self.like_count,
            "comment_count": self.comment_count,
            "description": self.description,
            "thumbnail_url": self.thumbnail_url,
        }


class Comment:
    """Stores a single comment's data."""

    def __init__(self, comment_id: str, author: str, text: str,
                 like_count: int, published_at: str, updated_at: str,
                 reply_count: int = 0, is_reply: bool = False,
                 parent_id: str = ""):
        self.comment_id = comment_id
        self.author = author
        self.text = text
        self.like_count = like_count
        self.published_at = published_at
        self.updated_at = updated_at
        self.reply_count = reply_count
        self.is_reply = is_reply
        self.parent_id = parent_id

    def to_dict(self) -> dict:
        return {
            "comment_id": self.comment_id,
            "author": self.author,
            "text": self.text,
            "like_count": self.like_count,
            "published_at": self.published_at,
            "updated_at": self.updated_at,
            "reply_count": self.reply_count,
            "is_reply": self.is_reply,
            "parent_id": self.parent_id,
        }


class ScrapingResult:
    """Stores the complete result of a scraping operation."""

    def __init__(self):
        self.video_info: Optional[VideoInfo] = None
        self.comments: list[Comment] = []
        self.replies: list[Comment] = []
        self.total_fetched: int = 0
        self.errors: list[str] = []
        self.cancelled: bool = False

    @property
    def all_comments(self) -> list[Comment]:
        """Returns all comments including replies."""
        return self.comments + self.replies

    @property
    def top_level_count(self) -> int:
        return len(self.comments)

    @property
    def reply_count(self) -> int:
        return len(self.replies)


class YouTubeScraper:
    """
    YouTube comment scraper using YouTube Data API v3.

    Usage:
        scraper = YouTubeScraper(api_key="YOUR_API_KEY")
        result = scraper.scrape_video("https://youtube.com/watch?v=VIDEO_ID")
    """

    def __init__(self, api_key: str = ""):
        self._api_key = api_key
        self._youtube = None
        self._cancel_flag = False

    def set_api_key(self, api_key: str):
        """Set or update the API key."""
        self._api_key = api_key
        self._youtube = None  # Reset service to use new key

    def _get_service(self):
        """Build and return the YouTube API service."""
        if not self._api_key:
            raise ValueError("API Key belum diatur. Silakan masukkan API Key di Settings.")
        if self._youtube is None:
            self._youtube = build('youtube', 'v3', developerKey=self._api_key)
        return self._youtube

    def test_api_key(self, api_key: str) -> tuple[bool, str]:
        """
        Test if an API key is valid.

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            service = build('youtube', 'v3', developerKey=api_key)
            # Try a minimal request
            request = service.videos().list(
                part='snippet',
                id='dQw4w9WgXcQ',  # Rick Astley - Never Gonna Give You Up
                maxResults=1
            )
            response = request.execute()
            if 'items' in response:
                return True, "✅ API Key valid! Koneksi berhasil."
            return False, "❌ API Key tidak valid atau tidak memiliki akses."
        except HttpError as e:
            if e.resp.status == 403:
                return False, "❌ API Key tidak memiliki akses ke YouTube Data API. Pastikan API sudah diaktifkan."
            elif e.resp.status == 400:
                return False, "❌ API Key tidak valid. Periksa kembali key Anda."
            return False, f"❌ Error: {str(e)}"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"

    def get_video_info(self, video_id: str) -> VideoInfo:
        """
        Fetch video metadata.

        Args:
            video_id: YouTube video ID

        Returns:
            VideoInfo object with video metadata

        Raises:
            ValueError: If video not found
            HttpError: If API request fails
        """
        service = self._get_service()

        request = service.videos().list(
            part='snippet,statistics',
            id=video_id
        )
        response = request.execute()

        if not response.get('items'):
            raise ValueError(f"Video dengan ID '{video_id}' tidak ditemukan.")

        item = response['items'][0]
        snippet = item['snippet']
        stats = item.get('statistics', {})

        return VideoInfo(
            video_id=video_id,
            title=snippet.get('title', 'Unknown'),
            channel=snippet.get('channelTitle', 'Unknown'),
            published_at=snippet.get('publishedAt', ''),
            view_count=int(stats.get('viewCount', 0)),
            like_count=int(stats.get('likeCount', 0)),
            comment_count=int(stats.get('commentCount', 0)),
            description=snippet.get('description', ''),
            thumbnail_url=snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
        )

    def fetch_all_comments(
        self,
        video_id: str,
        include_replies: bool = True,
        max_comments: int = 0,
        progress_callback: Optional[Callable] = None,
        status_callback: Optional[Callable] = None,
    ) -> ScrapingResult:
        """
        Fetch all comments from a YouTube video with pagination.

        Args:
            video_id: YouTube video ID
            include_replies: Whether to also fetch reply comments
            max_comments: Maximum number of top-level comments (0 = unlimited)
            progress_callback: Callback(current, total) for progress updates
            status_callback: Callback(status_text) for status text updates

        Returns:
            ScrapingResult containing all comments and metadata
        """
        self._cancel_flag = False
        result = ScrapingResult()

        try:
            # Get video info first
            if status_callback:
                status_callback("Mengambil informasi video...")
            result.video_info = self.get_video_info(video_id)
            total_expected = result.video_info.comment_count

            if status_callback:
                status_callback(f"Video: {result.video_info.title}")

            service = self._get_service()
            next_page_token = None
            fetched_count = 0

            while True:
                if self._cancel_flag:
                    result.cancelled = True
                    if status_callback:
                        status_callback("Scraping dibatalkan oleh user.")
                    break

                # Check max_comments limit
                if max_comments > 0 and fetched_count >= max_comments:
                    break

                try:
                    request = service.commentThreads().list(
                        part='snippet,replies',
                        videoId=video_id,
                        textFormat='plainText',
                        maxResults=100,
                        pageToken=next_page_token,
                        order='time'
                    )
                    response = request.execute()
                except HttpError as e:
                    if e.resp.status == 403:
                        result.errors.append("Komentar dinonaktifkan untuk video ini atau quota API habis.")
                        break
                    elif e.resp.status == 404:
                        result.errors.append("Video tidak ditemukan.")
                        break
                    else:
                        result.errors.append(f"API Error: {str(e)}")
                        break

                items = response.get('items', [])
                if not items:
                    break

                for item in items:
                    if self._cancel_flag:
                        result.cancelled = True
                        break

                    # Parse top-level comment
                    top_comment_data = item['snippet']['topLevelComment']['snippet']
                    reply_count = item['snippet'].get('totalReplyCount', 0)

                    comment = Comment(
                        comment_id=item['snippet']['topLevelComment']['id'],
                        author=top_comment_data.get('authorDisplayName', 'Unknown'),
                        text=top_comment_data.get('textDisplay', ''),
                        like_count=int(top_comment_data.get('likeCount', 0)),
                        published_at=top_comment_data.get('publishedAt', ''),
                        updated_at=top_comment_data.get('updatedAt', ''),
                        reply_count=reply_count,
                        is_reply=False,
                        parent_id="",
                    )
                    result.comments.append(comment)
                    fetched_count += 1

                    # Parse replies included in the response
                    if include_replies and 'replies' in item:
                        for reply_item in item['replies']['comments']:
                            reply_data = reply_item['snippet']
                            reply = Comment(
                                comment_id=reply_item['id'],
                                author=reply_data.get('authorDisplayName', 'Unknown'),
                                text=reply_data.get('textDisplay', ''),
                                like_count=int(reply_data.get('likeCount', 0)),
                                published_at=reply_data.get('publishedAt', ''),
                                updated_at=reply_data.get('updatedAt', ''),
                                reply_count=0,
                                is_reply=True,
                                parent_id=reply_data.get('parentId', ''),
                            )
                            result.replies.append(reply)

                    # Fetch remaining replies if more than 5
                    if include_replies and reply_count > 5:
                        self._fetch_remaining_replies(
                            service, item['id'], result, reply_count
                        )

                result.total_fetched = fetched_count
                total_with_replies = len(result.comments) + len(result.replies)

                if progress_callback:
                    progress_callback(fetched_count, total_expected)

                if status_callback:
                    status_callback(
                        f"Mengambil komentar... {fetched_count} komentar utama, "
                        f"{len(result.replies)} balasan"
                    )

                next_page_token = response.get('nextPageToken')
                if not next_page_token:
                    break

                # Small delay to be respectful to the API
                time.sleep(0.1)

        except ValueError as e:
            result.errors.append(str(e))
        except Exception as e:
            result.errors.append(f"Unexpected error: {str(e)}")

        result.total_fetched = len(result.comments)

        if status_callback and not result.cancelled:
            if result.errors:
                status_callback(f"Selesai dengan error: {result.errors[-1]}")
            else:
                status_callback(
                    f"Selesai! {len(result.comments)} komentar utama, "
                    f"{len(result.replies)} balasan ditemukan."
                )

        return result

    def _fetch_remaining_replies(self, service, parent_id: str,
                                  result: ScrapingResult, total_replies: int):
        """Fetch remaining replies for a comment thread that has more than 5 replies."""
        existing_reply_ids = {r.comment_id for r in result.replies if r.parent_id == parent_id}

        next_page_token = None
        while True:
            if self._cancel_flag:
                break

            try:
                request = service.comments().list(
                    part='snippet',
                    parentId=parent_id,
                    textFormat='plainText',
                    maxResults=100,
                    pageToken=next_page_token,
                )
                response = request.execute()
            except HttpError:
                break

            for item in response.get('items', []):
                if item['id'] not in existing_reply_ids:
                    reply_data = item['snippet']
                    reply = Comment(
                        comment_id=item['id'],
                        author=reply_data.get('authorDisplayName', 'Unknown'),
                        text=reply_data.get('textDisplay', ''),
                        like_count=int(reply_data.get('likeCount', 0)),
                        published_at=reply_data.get('publishedAt', ''),
                        updated_at=reply_data.get('updatedAt', ''),
                        reply_count=0,
                        is_reply=True,
                        parent_id=reply_data.get('parentId', ''),
                    )
                    result.replies.append(reply)

            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break

            time.sleep(0.05)

    def cancel(self):
        """Signal the scraper to stop fetching."""
        self._cancel_flag = True
