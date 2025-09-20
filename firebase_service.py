from firebase_admin import firestore, storage
import uuid
from models import User, BaseballPlayer, Video

class FirebaseService:
    def __init__(self, db):
        self.db = db

    # User Management
    def create_user(self, username: str, email: str) -> str:
        user_id = str(uuid.uuid4())
        user = User(user_id, username, email)
        self.db.collection('users').document(user_id).set(user.to_dict())
        return user_id

    def get_user(self, user_id: str) -> dict:
        doc = self.db.collection('users').document(user_id).get()
        return doc.to_dict() if doc.exists else None

    def update_user_videos(self, user_id: str, video_url: str):
        user_ref = self.db.collection('users').document(user_id)
        user_ref.update({
            'video_urls': firestore.ArrayUnion([video_url])
        })

    def add_bookmark(self, user_id: str, player_id: str):
        user_ref = self.db.collection('users').document(user_id)
        user_ref.update({
            'bookmarked_players': firestore.ArrayUnion([player_id])
        })

    def remove_bookmark(self, user_id: str, player_id: str):
        user_ref = self.db.collection('users').document(user_id)
        user_ref.update({
            'bookmarked_players': firestore.ArrayRemove([player_id])
        })

    # Baseball Player Management
    def create_player(self, name: str, team: str, position: str) -> str:
        player_id = str(uuid.uuid4())
        player = BaseballPlayer(player_id, name, team, position)
        self.db.collection('players').document(player_id).set(player.to_dict())
        return player_id

    def get_player(self, player_id: str) -> dict:
        doc = self.db.collection('players').document(player_id).get()
        return doc.to_dict() if doc.exists else None

    def get_all_players(self) -> list:
        players = []
        docs = self.db.collection('players').stream()
        for doc in docs:
            players.append(doc.to_dict())
        return players

    def add_player_video(self, player_id: str, video_url: str):
        player_ref = self.db.collection('players').document(player_id)
        player_ref.update({
            'video_urls': firestore.ArrayUnion([video_url])
        })

    # Video Management
    def create_video(self, title: str, url: str, video_type: str) -> str:
        video_id = str(uuid.uuid4())
        video = Video(video_id, title, url, video_type)
        self.db.collection('videos').document(video_id).set(video.to_dict())
        return video_id

    def get_video(self, video_id: str) -> dict:
        doc = self.db.collection('videos').document(video_id).get()
        return doc.to_dict() if doc.exists else None

    def get_user_bookmarked_players(self, user_id: str) -> list:
        user = self.get_user(user_id)
        if not user or 'bookmarked_players' not in user:
            return []

        bookmarked_players = []
        for player_id in user['bookmarked_players']:
            player = self.get_player(player_id)
            if player:
                bookmarked_players.append(player)
        return bookmarked_players