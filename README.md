# Baseball Coach App Backend

A simple Python Flask backend for a baseball pitching video comparison app.

## Features

- User profile management
- Video upload for user pitching videos
- Baseball player database with YouTube video URLs
- Bookmark favorite players
- Side-by-side video comparison
- Firebase integration for data storage

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Firebase:**
   - Create a Firebase project
   - Download service account credentials JSON file
   - Copy `.env.example` to `.env` and update:
     ```
     FIREBASE_CREDENTIALS_PATH=path/to/your/firebase-credentials.json
     FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
     ```

3. **Run the application:**
   ```bash
   python app.py
   ```

## API Endpoints

### Users
- `POST /api/users` - Create user
- `GET /api/users/{user_id}` - Get user profile
- `POST /api/users/{user_id}/upload-video` - Upload video
- `GET /api/users/{user_id}/videos` - Get user videos

### Baseball Players
- `POST /api/players` - Create player
- `GET /api/players` - Get all players
- `GET /api/players/{player_id}` - Get specific player
- `POST /api/players/{player_id}/videos` - Add YouTube video to player

### Bookmarks
- `POST /api/users/{user_id}/bookmarks` - Bookmark player
- `DELETE /api/users/{user_id}/bookmarks/{player_id}` - Remove bookmark
- `GET /api/users/{user_id}/bookmarks` - Get bookmarked players

### Videos
- `GET /api/videos/{video_id}` - Get video details
- `POST /api/compare-videos` - Get video URLs for comparison

## Database Structure

### Users Collection
```json
{
  "user_id": "string",
  "username": "string",
  "email": "string",
  "created_at": "timestamp",
  "video_urls": ["array of strings"],
  "bookmarked_players": ["array of player_ids"]
}
```

### Players Collection
```json
{
  "player_id": "string",
  "name": "string",
  "team": "string",
  "position": "string",
  "video_urls": ["array of YouTube URLs"]
}
```

### Videos Collection
```json
{
  "video_id": "string",
  "title": "string",
  "url": "string",
  "video_type": "user_upload | youtube",
  "uploaded_at": "timestamp"
}
```

## Flutter Integration

Your Flutter app can communicate with this backend using HTTP requests:

```dart
// Example: Get all players
final response = await http.get('http://localhost:5000/api/players');
final players = json.decode(response.body)['players'];

// Example: Upload video
var request = http.MultipartRequest('POST', Uri.parse('http://localhost:5000/api/users/$userId/upload-video'));
request.files.add(await http.MultipartFile.fromPath('video', videoPath));
request.fields['title'] = 'My Pitching Video';
```