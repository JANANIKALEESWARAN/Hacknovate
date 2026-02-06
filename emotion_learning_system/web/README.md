# MERN Stack - Emotion-Aware Adaptive Learning System

## 🎯 Project Overview

Complete MERN (MongoDB, Express, React, Node.js) implementation of an emotion-aware adaptive learning platform with:

✅ **User Authentication** - Signup, Login, Profile Management
✅ **Course Management** - Browse, enroll, and manage courses
✅ **Interactive Tests** - Take tests with emotion detection
✅ **Emotion Detection** - AI-powered emotion tracking during tests
✅ **Adaptive Rewards** - RL-based reward calculation
✅ **Progress Analytics** - Detailed learning analytics dashboard
✅ **Responsive UI** - Modern design with Tailwind CSS

---

## 📋 Project Structure

```
web/
├── backend/                    # Node.js + Express API
│   ├── server.js              # Main server file
│   ├── package.json           # Dependencies
│   ├── .env.example           # Environment variables
│   ├── models/                # MongoDB schemas
│   │   ├── User.js
│   │   ├── Course.js
│   │   ├── Test.js
│   │   ├── TestAttempt.js
│   │   ├── StudentEmotion.js
│   │   └── StudentProgress.js
│   └── routes/                # API endpoints
│       ├── auth.js            # User authentication
│       ├── courses.js         # Course management
│       ├── tests.js           # Test management + emotion detection
│       ├── emotions.js        # Emotion tracking
│       └── progress.js        # Progress analytics
│
└── frontend/                  # React application
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── App.js
        ├── index.js
        ├── index.css          # Tailwind + custom styles
        ├── contexts/
        │   └── AuthContext.js # Global auth state
        ├── components/
        │   ├── Navbar.js
        │   └── ProtectedRoute.js
        └── pages/
            ├── Login.js
            ├── Signup.js
            ├── Dashboard.js
            ├── Courses.js
            ├── CourseDetail.js
            ├── Test.js
            ├── Notes.js
            └── Progress.js
```

---

## 🚀 Quick Start

### 1️⃣ Backend Setup

```bash
cd web/backend

# Create .env file
cp .env.example .env

# Install MongoDB (if not installed)
# Download from https://www.mongodb.com/try/download/community

# Start MongoDB
mongod

# Install dependencies
npm install

# Start backend (Terminal 1)
npm run dev
```

Backend runs on: **http://localhost:5000**

### 2️⃣ Frontend Setup

```bash
cd web/frontend

# Install dependencies
npm install

# Start frontend (Terminal 2)
npm start
```

Frontend runs on: **http://localhost:3000**

### 3️⃣ Python ML Service (Keep Running)

```bash
cd d:\AIML\emotion_learning_system

# Terminal 3: Start Python ML API
python -m uvicorn src.api:app --reload
```

ML Service runs on: **http://localhost:8000**

---

## 🔑 Key Features

### 🔐 Authentication
- Signup with email & password
- Secure JWT token-based login
- Password hashing with bcryptjs
- Protected routes

### 📚 Course Management
- Browse all available courses
- Filter by category
- Enroll in courses
- View course notes and tests
- Track course progress

### 🧪 Test System
- Multiple choice questions
- Real-time emotion detection
- Adaptive feedback based on emotions
- Time tracking per question
- Immediate results with performance metrics

### 🤖 Emotion Detection Integration
During tests, the system:
1. Tracks accuracy on each question
2. Measures time spent on questions
3. Counts skipped questions
4. Sends to Python ML model
5. Receives: Emotion (Engaged/Confused/Frustrated/Bored)
6. Shows adaptive feedback
7. Learns and adjusts teaching strategy

### 📊 Analytics Dashboard
- Total courses, tests, and scores
- Emotion distribution breakdown
- Most frequent emotion tracking
- Recent test results
- Learning rewards earned
- Pass rate statistics

---

## 🔌 API Endpoints

### Authentication
```
POST   /api/auth/signup          - Register new user
POST   /api/auth/login           - Login user
GET    /api/auth/me              - Get current user
PUT    /api/auth/profile         - Update profile
```

### Courses
```
GET    /api/courses              - Get all courses
GET    /api/courses/:id          - Get course details
POST   /api/courses/:id/enroll   - Enroll in course
GET    /api/courses/student/enrolled  - Get enrolled courses
GET    /api/courses/:id/notes    - Get course notes
POST   /api/courses/:id/notes    - Add note to course
```

### Tests
```
GET    /api/tests/course/:courseId  - Get tests for course
GET    /api/tests/:id               - Get test details
POST   /api/tests/:testId/start    - Start test attempt
POST   /api/tests/:testAttemptId/answer  - Submit answer (emotion detection)
POST   /api/tests/:testAttemptId/submit  - Submit complete test
```

### Emotions
```
GET    /api/emotions/student/:studentId  - Get emotions
GET    /api/emotions/course/:courseId/stats  - Emotion stats for course
```

### Progress
```
GET    /api/progress               - Get student progress
GET    /api/progress/course/:courseId  - Get course progress
GET    /api/progress/analytics/dashboard  - Get analytics
```

---

## 📊 Database Schema

### Users
```javascript
{
  username: String,
  email: String,
  password: String (hashed),
  firstName: String,
  lastName: String,
  profilePicture: String,
  enrolledCourses: [ObjectId],
  createdAt: Date,
  updatedAt: Date
}
```

### Courses
```javascript
{
  title: String,
  description: String,
  category: String,
  instructor: String,
  level: String,
  duration: String,
  notes: [{
    title: String,
    content: String,
    order: Number
  }],
  tests: [ObjectId],
  enrollmentCount: Number
}
```

### TestAttempt
```javascript
{
  studentId: ObjectId,
  testId: ObjectId,
  courseId: ObjectId,
  startTime: Date,
  endTime: Date,
  answers: [{
    questionId: ObjectId,
    selectedOption: String,
    isCorrect: Boolean,
    timeSpent: Number,
    emotionAtQuestion: String
  }],
  score: Number,
  accuracy: Number,
  primaryEmotion: String,
  emotionChanges: [{emotion, timestamp, confidence}],
  adaptiveActions: [{action, timestamp, reward}],
  finalReward: Number,
  passed: Boolean
}
```

### StudentEmotion
```javascript
{
  studentId: ObjectId,
  testId: ObjectId,
  courseId: ObjectId,
  testAttemptId: ObjectId,
  emotion: String,
  confidence: Number,
  featureData: {
    accuracy: Number,
    avgTimePerQuestion: Number,
    skipCount: Number,
    hintCount: Number
  },
  recommendedAction: String,
  performanceLevel: String,
  timestamp: Date
}
```

---

## 🎨 UI Features

### Responsive Design
- Mobile, tablet, and desktop layouts
- Touch-friendly buttons and forms
- Optimized navigation

### Color Scheme
- **Primary**: Indigo (#6366f1)
- **Secondary**: Pink (#ec4899)
- **Success**: Green (#10b981)
- **Warning**: Amber (#f59e0b)
- **Danger**: Red (#ef4444)

### Emotion Badges
- 🟢 Engaged - Green
- 🟡 Confused - Yellow
- 🔴 Frustrated - Red
- 🔵 Bored - Blue

---

## 🔒 Security

- Password hashing with bcryptjs (10 salt rounds)
- JWT authentication with 7-day expiration
- Protected routes with ProtectedRoute component
- CORS configuration for frontend-backend communication
- Secure token storage in localStorage

---

## 📦 Dependencies

### Backend
- **express** - Web framework
- **mongoose** - MongoDB ORM
- **jsonwebtoken** - JWT authentication
- **bcryptjs** - Password hashing
- **cors** - Cross-origin requests
- **axios** - HTTP client for ML service
- **dotenv** - Environment variables
- **nodemon** - Development auto-reload

### Frontend
- **react** - UI framework
- **react-router-dom** - Routing
- **axios** - API calls
- **tailwindcss** - CSS framework

---

## 🚨 Common Issues & Solutions

### MongoDB connection failed
```bash
# Make sure MongoDB is running
mongod

# Or update MONGODB_URI in .env
MONGODB_URI=mongodb://localhost:27017/emotion_learning_system
```

### CORS errors
Check that frontend (3000), backend (5000), and ML (8000) are all running

### Emotion detection not working
- Make sure Python ML API is running: `python -m uvicorn src.api:app --reload`
- Update ML_SERVICE_URL in backend .env if needed

### Tests not starting
- Ensure you're enrolled in the course first
- Check test ID matches in database

---

## 📈 Workflow

### Student Journey
1. **Signup** → Create account with name, email, password
2. **Login** → Enter dashboard with learning overview
3. **Explore Courses** → Browse and filter courses
4. **Enroll** → Join a course
5. **Study Notes** → Read course materials
6. **Take Test** → 
   - Answer questions
   - AI detects emotions
   - Gets adaptive feedback
   - Earns rewards
7. **View Progress** → See analytics and improvements

### Emotion Detection Flow
1. Student answers question
2. System calculates: accuracy, time spent, skips, hints
3. Sends to Python ML model
4. Receives: emotion + confidence + action
5. Shows emotion badge + recommendation
6. Stores for analytics

### Reward System
- **Accuracy Bonus**: 2.0 × (score/100)
- **Emotion Bonus**: +1.0 if Engaged, 0 otherwise
- **Time Bonus**: +0.5 if completed within duration
- **Total Reward**: Sum of all bonuses

---

## 🔄 Next Steps

### For Development
1. Add course admin interface
2. Implement real-time notifications
3. Add video tutorials
4. Create mobile app with React Native
5. Implement discussion forums
6. Add gamification elements

### For Production
1. Deploy backend to AWS/Heroku/Railway
2. Deploy frontend to Vercel/Netlify
3. Setup MongoDB Atlas for cloud database
4. Implement payment system
5. Setup monitoring and logging
6. Configure CI/CD pipeline

---

## 📚 Documentation Files

- **README.md** - This file
- **SETUP_GUIDE.md** - Detailed setup instructions
- **API_REFERENCE.md** - Complete API documentation
- **DATABASE_SCHEMA.md** - Database design details

---

## 🤝 Support

For issues or questions:
1. Check the documentation files
2. Review API endpoint responses
3. Check browser console for frontend errors
4. Check terminal for backend/ML errors
5. Verify all services are running on correct ports

---

**Happy Learning! 🚀📚✨**
