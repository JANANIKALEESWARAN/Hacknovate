import React, { useState, useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';
import { AuthContext } from '../contexts/AuthContext';

const Dashboard = () => {
  const { user } = useContext(AuthContext);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/progress/analytics/dashboard');
      setAnalytics(response.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-6 py-12">
        {/* Header Section */}
        <div className="mb-12">
          <h1 className="text-5xl font-black bg-gradient-to-r from-indigo-600 to-pink-600 bg-clip-text text-transparent mb-3">
            Welcome back, {user?.firstName}! 👋
          </h1>
          <p className="text-xl text-slate-600 font-medium">Track your learning journey with emotion-aware insights</p>
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="animate-spin text-5xl mb-4">⏳</div>
            <p className="text-lg text-slate-600 font-medium">Loading your dashboard...</p>
          </div>
        ) : analytics ? (
          <div>
            {/* Stats Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
              <div className="stat-card">
                <div className="text-4xl mb-3">📚</div>
                <div className="stat-value">{analytics.overview.coursesEnrolled}</div>
                <p className="stat-label">Courses Enrolled</p>
              </div>
              <div className="stat-card">
                <div className="text-4xl mb-3">✅</div>
                <div className="stat-value">{analytics.overview.testsPassed}</div>
                <p className="stat-label">Tests Passed</p>
              </div>
              <div className="stat-card">
                <div className="text-4xl mb-3">📊</div>
                <div className="stat-value">{analytics.overview.averageScore}%</div>
                <p className="stat-label">Average Score</p>
              </div>
              <div className="stat-card">
                <div className="text-4xl mb-3">⭐</div>
                <div className="stat-value">{analytics.overview.totalReward}</div>
                <p className="stat-label">Total Rewards</p>
              </div>
            </div>

            {/* Emotion Stats */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-10">
              <div className="card lg:col-span-2">
                <h2 className="text-2xl font-black text-slate-900 mb-8">Your Emotions During Learning</h2>
                <div className="space-y-6">
                  {Object.entries(analytics.emotionBreakdown).map(([emotion, count]) => {
                    const total = analytics.overview.testsTaken || 1;
                    const percentage = (count / total) * 100;
                    const emojis = { engaged: '😊', confused: '😕', frustrated: '😠', bored: '😑' };
                    return (
                      <div key={emotion} className="hover:bg-slate-50 p-3 rounded-lg transition-colors">
                        <div className="flex justify-between items-center mb-3">
                          <span className="font-bold text-slate-900 capitalize flex items-center gap-2">
                            <span className="text-2xl">{emojis[emotion] || '❓'}</span>
                            {emotion}
                          </span>
                          <span className="text-sm font-bold text-indigo-600 bg-indigo-50 px-3 py-1 rounded-full">{count} times ({Math.round(percentage)}%)</span>
                        </div>
                        <div className="progress-bar">
                          <div
                            className="progress-fill"
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="card">
                <h3 className="text-xl font-bold text-slate-900 mb-6">Most Frequent Emotion</h3>
                <div className={`emotion-badge emotion-${analytics.mostFrequentEmotion.toLowerCase()} text-center block mb-4`}>
                  {analytics.mostFrequentEmotion}
                </div>
                <p className="text-slate-600 text-sm leading-relaxed">
                  This emotion was detected most frequently during your recent tests. Understanding your emotions helps personalize your learning experience.
                </p>
              </div>
            </div>

            {/* Recent Tests */}
            <div className="card mb-10">
              <h2 className="text-2xl font-black text-slate-900 mb-8">Recent Test Results</h2>
              <div className="space-y-4">
                {analytics.recentTests.length > 0 ? (
                  analytics.recentTests.map((test) => (
                    <div key={test.id} className="flex items-center justify-between p-4 bg-gradient-to-r from-slate-50 to-slate-100 rounded-lg border border-slate-200 hover:shadow-md transition-shadow duration-300">
                      <div>
                        <p className="font-bold text-slate-900 text-lg">Score: <span className="text-indigo-600">{test.score}%</span></p>
                        <p className="text-sm text-slate-600 mt-1">
                          📅 {new Date(test.date).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' })}
                        </p>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className={`emotion-badge emotion-${test.emotion.toLowerCase()}`}>
                          {test.emotion}
                        </span>
                        <span className="text-lg font-bold text-amber-500 bg-amber-50 px-4 py-2 rounded-lg">⭐ +{test.reward}</span>
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-center text-slate-600 py-8">No tests taken yet. Start with a course to take your first test!</p>
                )}
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex gap-4 justify-center flex-wrap">
              <button
                onClick={() => navigate('/courses')}
                className="btn btn-primary text-lg px-8 py-3"
              >
                📚 Explore Courses
              </button>
              <button
                onClick={() => navigate('/progress')}
                className="btn btn-secondary text-lg px-8 py-3"
              >
                📊 View Detailed Progress
              </button>
            </div>
          </div>
        ) : (
          <div className="card text-center py-12">
            <p className="text-lg text-slate-600 mb-4">No data available yet</p>
            <button 
              onClick={() => navigate('/courses')}
              className="btn btn-primary"
            >
              Get Started with a Course
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
