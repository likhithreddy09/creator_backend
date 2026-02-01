# Instagram Backend API

Production-ready backend integration for Instagram using the official Meta Instagram Graph API.

## Tech Stack

- **Backend**: Python (Flask)
- **Database**: MongoDB (PyMongo)
- **Authentication**: Instagram Login (OAuth via Meta)
- **Background Jobs**: APScheduler
- **Environment Variables**: python-dotenv

## Features

- OAuth flow with Instagram/Meta authentication
- Secure token management with automatic refresh
- Instagram data fetching and storage
- Background sync jobs (24-hour intervals)
- MongoDB integration with proper indexing
- Production-ready security and error handling

## Project Structure

```
backend/
 ├── app.py                 # Main Flask application
 ├── config.py              # Configuration management
 ├── requirements.txt       # Python dependencies
 ├── .env.example          # Environment variables template
 ├── routes/
 │    └── instagram.py     # Instagram API routes
 ├── services/
 │    └── instagram_service.py  # Instagram Graph API service
 ├── models/
 │    └── creator_model.py # MongoDB creator model
 ├── utils/
 │    └── oauth.py         # OAuth utilities
 └── jobs/
      └── sync_instagram.py # Background sync jobs
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` with your Meta app credentials:

```env
INSTAGRAM_APP_ID=your-instagram-app-id
INSTAGRAM_APP_SECRET=your-instagram-app-secret
INSTAGRAM_REDIRECT_URI=http://localhost:5000/api/instagram/callback
MONGO_URI=mongodb://localhost:27017/
DATABASE_NAME=instagram_backend
SECRET_KEY=your-secret-key-here
```

### 3. MongoDB Setup

Make sure MongoDB is running on your system:

```bash
# Start MongoDB (macOS with Homebrew)
brew services start mongodb-community

# Or start manually
mongod
```

### 4. Run the Application

```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### OAuth Flow

#### Initiate Login
```
GET /api/instagram/login
```
Returns authorization URL for Instagram OAuth.

#### OAuth Callback
```
GET /api/instagram/callback?code=...&state=...
```
Handles OAuth callback and creates/updates creator record.

### Creator Data

#### Get Current Creator
```
GET /api/instagram/creators/me?instagram_user_id=USER_ID
```
Returns creator metrics from MongoDB.

#### Get All Creators
```
GET /api/instagram/creators
```
Returns all creators (admin endpoint).

#### Sync Creator Data
```
POST /api/instagram/sync/USER_ID
```
Manually trigger sync for specific creator.

#### Disconnect Account
```
DELETE /api/instagram/disconnect/USER_ID
```
Remove creator data and disconnect Instagram.

### System

#### Health Check
```
GET /health
```
Returns API health status.

#### Scheduler Status
```
GET /api/scheduler/status
```
Returns background scheduler status.

## Database Schema

### Creators Collection

```javascript
{
  "_id": ObjectId,
  "instagram_user_id": String,
  "username": String,
  "profile_picture": String,
  "followers": Number,
  "posts": Number,
  "average_likes": Number,
  "average_comments": Number,
  "engagement_rate": Number,
  "access_token": String, // Encrypted/obfuscated
  "token_expires_at": Date,
  "last_synced_at": Date,
  "created_at": Date
}
```

## Security Features

- OAuth state parameter validation (CSRF protection)
- Access tokens never exposed to frontend
- Token expiration handling with buffer
- Environment variable configuration
- Error handling and logging
- Rate limiting ready

## Background Jobs

- **Instagram Sync**: Runs every 24 hours
- **State Cleanup**: Runs every hour
- **Manual Sync**: Available via API endpoint

## Meta App Setup

1. Create a Meta app at [developers.facebook.com](https://developers.facebook.com)
2. Add Instagram Basic Display product
3. Configure OAuth redirect URI
4. Get App ID and App Secret
5. Add required scopes:
   - `instagram_basic`
   - `instagram_manage_insights`
   - `pages_show_list`

## Development

### Running Tests

```bash
# Add test commands here
```

### Code Style

```bash
# Format code
black .

# Lint code
flake8 .
```

## Production Deployment

### Environment Variables

Set the following in production:

```env
SECRET_KEY=strong-secret-key
INSTAGRAM_APP_ID=your-app-id
INSTAGRAM_APP_SECRET=your-app-secret
INSTAGRAM_REDIRECT_URI=https://yourdomain.com/api/instagram/callback
MONGO_URI=mongodb://your-production-db/
DATABASE_NAME=instagram_backend_prod
```

### Security Considerations

- Use HTTPS in production
- Set strong SECRET_KEY
- Use production MongoDB with authentication
- Monitor Meta API rate limits
- Implement proper logging and monitoring

## API Rate Limits

The Instagram Graph API has rate limits. This implementation:

- Uses long-lived tokens (60 days)
- Implements background sync to minimize API calls
- Handles rate limit errors gracefully
- Stores data locally to reduce API dependency

## Troubleshooting

### Common Issues

1. **OAuth fails**: Check redirect URI matches Meta app settings
2. **Token expired**: Background sync handles refresh, check scheduler status
3. **MongoDB connection**: Verify MongoDB is running and credentials are correct
4. **Missing data**: Ensure Instagram account is Business/Creator type

### Logs

Check application logs for detailed error information.

## License

MIT License
