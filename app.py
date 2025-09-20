from flask import Flask, request, jsonify
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore, storage
import os
from dotenv import load_dotenv
from firebase_service import FirebaseService
from werkzeug.utils import secure_filename
import uuid

load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize Firebase
try:
    cred = credentials.Certificate(os.getenv('FIREBASE_CREDENTIALS_PATH'))
    firebase_admin.initialize_app(cred, {
        'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET', 'your-project-id.appspot.com')
    })
    db = firestore.client()
    bucket = storage.bucket()
    firebase_service = FirebaseService(db)
    print("Firebase initialized successfully")
except Exception as e:
    print(f"Firebase initialization error: {e}")
    db = None
    bucket = None
    firebase_service = None

ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'wmv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "firebase_connected": db is not None})

# User Management Endpoints
@app.route('/api/users', methods=['POST'])
def create_user():
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.json
    username = data.get('username')
    email = data.get('email')

    if not username or not email:
        return jsonify({"error": "Username and email required"}), 400

    try:
        user_id = firebase_service.create_user(username, email)
        return jsonify({"user_id": user_id, "message": "User created successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        user = firebase_service.get_user(user_id)
        if user:
            return jsonify(user), 200
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Video Upload Endpoint
@app.route('/api/users/<user_id>/upload-video', methods=['POST'])
def upload_video(user_id):
    if not firebase_service or not bucket:
        return jsonify({"error": "Firebase not initialized"}), 500

    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400

    file = request.files['video']
    title = request.form.get('title', 'Untitled Video')

    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if file and allowed_file(file.filename):
        try:
            filename = secure_filename(file.filename)
            file_extension = filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{user_id}_{str(uuid.uuid4())}.{file_extension}"

            blob = bucket.blob(f"user_videos/{unique_filename}")
            blob.upload_from_file(file)
            blob.make_public()

            video_url = blob.public_url

            video_id = firebase_service.create_video(title, video_url, 'user_upload')
            firebase_service.update_user_videos(user_id, video_url)

            return jsonify({
                "video_id": video_id,
                "video_url": video_url,
                "message": "Video uploaded successfully"
            }), 201

        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return jsonify({"error": "Invalid file type"}), 400

# Baseball Player Management Endpoints
@app.route('/api/players', methods=['POST'])
def create_player():
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.json
    name = data.get('name')
    team = data.get('team')
    position = data.get('position')

    if not name or not team or not position:
        return jsonify({"error": "Name, team, and position required"}), 400

    try:
        player_id = firebase_service.create_player(name, team, position)
        return jsonify({"player_id": player_id, "message": "Player created successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/players', methods=['GET'])
def get_all_players():
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        players = firebase_service.get_all_players()
        return jsonify({"players": players}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/players/<player_id>', methods=['GET'])
def get_player(player_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        player = firebase_service.get_player(player_id)
        if player:
            return jsonify(player), 200
        return jsonify({"error": "Player not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/players/<player_id>/videos', methods=['POST'])
def add_player_video():
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.json
    player_id = data.get('player_id')
    video_url = data.get('video_url')
    title = data.get('title', 'Player Video')

    if not player_id or not video_url:
        return jsonify({"error": "Player ID and video URL required"}), 400

    try:
        video_id = firebase_service.create_video(title, video_url, 'youtube')
        firebase_service.add_player_video(player_id, video_url)
        return jsonify({"video_id": video_id, "message": "Video added to player successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Bookmark Management Endpoints
@app.route('/api/users/<user_id>/bookmarks', methods=['POST'])
def add_bookmark(user_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.json
    player_id = data.get('player_id')

    if not player_id:
        return jsonify({"error": "Player ID required"}), 400

    try:
        firebase_service.add_bookmark(user_id, player_id)
        return jsonify({"message": "Player bookmarked successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/users/<user_id>/bookmarks/<player_id>', methods=['DELETE'])
def remove_bookmark(user_id, player_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        firebase_service.remove_bookmark(user_id, player_id)
        return jsonify({"message": "Bookmark removed successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/users/<user_id>/bookmarks', methods=['GET'])
def get_user_bookmarks(user_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        bookmarked_players = firebase_service.get_user_bookmarked_players(user_id)
        return jsonify({"bookmarked_players": bookmarked_players}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Video Retrieval Endpoints
@app.route('/api/users/<user_id>/videos', methods=['GET'])
def get_user_videos(user_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        user = firebase_service.get_user(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        video_urls = user.get('video_urls', [])
        return jsonify({"user_videos": video_urls}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/videos/<video_id>', methods=['GET'])
def get_video(video_id):
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    try:
        video = firebase_service.get_video(video_id)
        if video:
            return jsonify(video), 200
        return jsonify({"error": "Video not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Comparison endpoint for side-by-side viewing
@app.route('/api/compare-videos', methods=['POST'])
def compare_videos():
    if not firebase_service:
        return jsonify({"error": "Firebase not initialized"}), 500

    data = request.json
    user_video_url = data.get('user_video_url')
    player_video_url = data.get('player_video_url')

    if not user_video_url or not player_video_url:
        return jsonify({"error": "Both user and player video URLs required"}), 400

    try:
        return jsonify({
            "user_video": user_video_url,
            "player_video": player_video_url,
            "message": "Videos ready for comparison"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)