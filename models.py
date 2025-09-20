from datetime import datetime
from typing import List, Optional

class User:
    def __init__(self, user_id: str, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.created_at = datetime.now()
        self.video_urls = []
        self.bookmarked_players = []

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'video_urls': self.video_urls,
            'bookmarked_players': self.bookmarked_players
        }

class BaseballPlayer:
    def __init__(self, player_id: str, name: str, team: str, position: str):
        self.player_id = player_id
        self.name = name
        self.team = team
        self.position = position
        self.video_urls = []

    def to_dict(self):
        return {
            'player_id': self.player_id,
            'name': self.name,
            'team': self.team,
            'position': self.position,
            'video_urls': self.video_urls
        }

class Video:
    def __init__(self, video_id: str, title: str, url: str, video_type: str):
        self.video_id = video_id
        self.title = title
        self.url = url
        self.video_type = video_type  # 'user_upload' or 'youtube'
        self.uploaded_at = datetime.now()

    def to_dict(self):
        return {
            'video_id': self.video_id,
            'title': self.title,
            'url': self.url,
            'video_type': self.video_type,
            'uploaded_at': self.uploaded_at.isoformat()
        }