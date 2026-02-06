import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './components/ProtectedRoute';
import { AuthProvider } from './contexts/AuthContext';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import Courses from './pages/Courses';
import CourseDetail from './pages/CourseDetail';
import Notes from './pages/Notes';
import Test from './pages/Test';
import Progress from './pages/Progress';
import './index.css';

function App() {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />
          <Route path="/" element={<Navigate to="/dashboard" />} />
          <Route 
            path="/dashboard" 
            element={<ProtectedRoute><Dashboard /></ProtectedRoute>} 
          />
          <Route 
            path="/courses" 
            element={<ProtectedRoute><Courses /></ProtectedRoute>} 
          />
          <Route 
            path="/courses/:id" 
            element={<ProtectedRoute><CourseDetail /></ProtectedRoute>} 
          />
          <Route 
            path="/courses/:id/notes" 
            element={<ProtectedRoute><Notes /></ProtectedRoute>} 
          />
          <Route 
            path="/tests/:testId" 
            element={<ProtectedRoute><Test /></ProtectedRoute>} 
          />
          <Route 
            path="/progress" 
            element={<ProtectedRoute><Progress /></ProtectedRoute>} 
          />
        </Routes>
      </AuthProvider>
    </Router>
  );
}

export default App;
