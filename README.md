# LawVriksh Blog Management System

A FastAPI-based blog management system with JWT authentication, full CRUD operations, likes, and comments.

## Project Structure

```
backend-intern-crud/
├── src/
│   └── main.py                 # Main FastAPI application
├── README.md                   # This file
├── requirements.txt            # Python dependencies
└── LawVriksh_Blog_API.postman_collection.json  # Postman collection
```

## Installation & Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   uvicorn src.main:app --reload
   ```

3. Access the API documentation:
   - Interactive docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. All write operations require authentication:

### Register a new user:
```bash
POST /api/auth/register
{
  "username": "your_username",
  "password": "your_password"
}
```

### Login to get access token:
```bash
POST /api/auth/login
{
  "username": "your_username", 
  "password": "your_password"
}
```

### Use the token for protected endpoints:
Include the token in the `Authorization` header:
```
Authorization: Bearer <your_access_token>
```

## API Endpoints

### Authentication
- **POST** `/api/auth/register` - Register new user
- **POST** `/api/auth/login` - Login and get access token

### Blog Posts (🔒 = Authentication Required)
- **POST** `/api/posts` 🔒 - Create blog post
- **GET** `/api/posts` - Get all blog posts (public)
- **GET** `/api/posts/{id}` - Get single blog post (public)
- **PUT** `/api/posts/{id}` 🔒 - Update blog post
- **DELETE** `/api/posts/{id}` 🔒 - Delete blog post

### Likes & Comments (🔒 = Authentication Required)
- **POST** `/api/posts/{id}/like` 🔒 - Like a blog post
- **GET** `/api/posts/{id}/likes` - Get post likes (public)
- **POST** `/api/posts/{id}/comment` 🔒 - Add comment to post
- **GET** `/api/posts/{id}/comments` - Get post comments (public)

### Example Requests

#### Create Blog Post (Protected):
```json
POST /api/posts
Authorization: Bearer <your_token>
{
  "title": "My First Blog Post",
  "content": "This is the content of my blog post.",
  "author": "John Doe"
}
```

#### Like a Post (Protected):
```json
POST /api/posts/1/like
Authorization: Bearer <your_token>
{
  "user_id": "user123"
}
```

#### Add Comment (Protected):
```json
POST /api/posts/1/comment
Authorization: Bearer <your_token>
{
  "user_id": "user123",
  "content": "Great article! Very informative."
}
```

## Features

- ✅ **JWT Authentication** - Secure user registration and login
- ✅ **Full CRUD operations** for blog posts with authentication
- ✅ **Like functionality** with duplicate prevention
- ✅ **Comment functionality** for blog posts
- ✅ **Automatic timestamp tracking** (created_at, updated_at)
- ✅ **Input validation** with Pydantic models
- ✅ **Proper HTTP status codes** and error handling
- ✅ **Auto-generated API documentation**
- ✅ **In-memory data storage**
- ✅ **Protected write operations** (create, update, delete, like, comment)
- ✅ **Public read operations** (get posts, get likes, get comments)

## Testing

### 1. Interactive API Documentation
Access the built-in FastAPI docs at: http://localhost:8000/docs

### 2. Postman Collection
Import the provided `LawVriksh_Blog_API.postman_collection.json` file into Postman for comprehensive testing.

**Postman Collection Features:**
- ✅ Complete authentication workflow
- ✅ Authorized vs unauthorized request examples
- ✅ Full CRUD operations testing
- ✅ Like & comment functionality
- ✅ Error case demonstrations
- ✅ Auto-token storage for authenticated requests
- ✅ Complete workflow test sequence

**Environment Variables:**
Set these in your Postman environment:
- `base_url`: `http://localhost:8000`
- `access_token`: (automatically set after login)

### 3. cURL Commands with Authentication

First, register and login to get a token:

```bash
# Register a user
curl -X POST "http://localhost:8000/api/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"username": "testuser", "password": "testpass123"}'

# Login to get token
curl -X POST "http://localhost:8000/api/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "testuser", "password": "testpass123"}'
```

Then use the token for protected operations:

```bash
# Create a blog post (Protected)
curl -X POST "http://localhost:8000/api/posts" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     -d '{"title": "Test Post", "content": "Test content", "author": "Test Author"}'

# Get all posts (Public)
curl -X GET "http://localhost:8000/api/posts"

# Like a post (Protected)
curl -X POST "http://localhost:8000/api/posts/1/like" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     -d '{"user_id": "testuser"}'

# Add comment (Protected)
curl -X POST "http://localhost:8000/api/posts/1/comment" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     -d '{"user_id": "testuser", "content": "Great article!"}'
```

### 4. Testing Authentication

**Authorized Request (200 OK):**
```bash
curl -X POST "http://localhost:8000/api/posts" \
     -H "Authorization: Bearer valid_token" \
     -H "Content-Type: application/json" \
     -d '{"title": "Authorized Post", "content": "Content", "author": "User"}'
```

**Unauthorized Request (403 Forbidden):**
```bash
curl -X POST "http://localhost:8000/api/posts" \
     -H "Content-Type: application/json" \
     -d '{"title": "Unauthorized Post", "content": "Content", "author": "User"}'
```

## Security

- **JWT Authentication:** All write operations are protected
- **Password Hashing:** User passwords are securely hashed with bcrypt
- **Token Expiration:** Access tokens expire after 30 minutes
- **Bearer Token:** Standard Authorization header format

## Status Codes

- **200 OK:** Successful operation
- **400 Bad Request:** Invalid input data
- **401 Unauthorized:** Missing or invalid authentication
- **403 Forbidden:** Access denied
- **404 Not Found:** Resource not found

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational purposes as part of the LawVriksh backend intern assignment.

---
**Note:** This is an in-memory storage system. Data will be lost when the server restarts. For production use, implement a proper database.
