import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Navbar from '../components/Navbar';

const Progress = () => {
  const [progress, setProgress] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProgress();
  }, []);

  const fetchProgress = async () => {
    try {
      const [progressRes, analyticsRes] = await Promise.all([
        axios.get('http://localhost:5000/api/progress'),
        axios.get('http://localhost:5000/api/progress/analytics/dashboard')
      ]);
      setProgress(progressRes.data);
      setAnalytics(analyticsRes.data);
    } catch (error) {
      console.error('Error fetching progress:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-50">
        <Navbar />
        <div className="flex flex-col items-center justify-center py-20">
          <div className="animate-spin text-5xl mb-4">⏳</div>
          <p className="text-lg text-slate-600 font-medium">Loading your progress...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-6 py-12">
        <h1 className="text-5xl font-black bg-gradient-to-r from-indigo-600 to-pink-600 bg-clip-text text-transparent mb-12">
          📊 Your Learning Progress
        </h1>

        {/* Overview Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-10">
          <div className="stat-card">
            <div className="text-4xl mb-3">📚</div>
            <div className="stat-value">{progress?.totalCoursesEnrolled || 0}</div>
            <p className="stat-label">Courses Enrolled</p>
          </div>
          <div className="stat-card">
            <div className="text-4xl mb-3">✏️</div>
            <div className="stat-value">{progress?.totalTestsTaken || 0}</div>
            <p className="stat-label">Tests Taken</p>
          </div>
          <div className="stat-card">
            <div className="text-4xl mb-3">✅</div>
            <div className="stat-value">{progress?.testsPassed || 0}</div>
            <p className="stat-label">Tests Passed</p>
          </div>
          <div className="stat-card">
            <div className="text-4xl mb-3">📈</div>
            <div className="stat-value">{Math.round(progress?.averageScore || 0)}%</div>
            <p className="stat-label">Average Score</p>
          </div>
        </div>

        {/* Detailed Stats */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-10">
          {/* Emotion Stats */}
          <div className="card">
            <h2 className="text-2xl font-black text-slate-900 mb-8">Emotion Distribution</h2>
            <div className="space-y-6">
              {analytics && Object.entries(analytics.emotionBreakdown).map(([emotion, count]) => {
                const total = progress?.totalTestsTaken || 1;
                const percentage = (count / total) * 100;
                const emojis = { engaged: '😊', confused: '😕', frustrated: '😠', bored: '😑' };
                return (
                  <div key={emotion} className="hover:bg-slate-50 p-3 rounded-lg transition-colors">
                    <div className="flex justify-between mb-3">
                      <span className="font-bold text-slate-900 capitalize flex items-center gap-2">
                        <span className="text-2xl">{emojis[emotion] || '❓'}</span>
                        {emotion}
                      </span>
                      <span className="text-sm font-bold text-indigo-600 bg-indigo-50 px-3 py-1 rounded-full">{count} ({Math.round(percentage)}%)</span>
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

          {/* Rewards & Streak */}
          <div className="card">
            <h2 className="text-2xl font-black text-slate-900 mb-8">Achievements & Milestones</h2>
            <div className="space-y-4">
              <div className="p-5 bg-gradient-to-br from-yellow-50 to-amber-50 rounded-lg border border-yellow-200 hover:shadow-lg transition-shadow">
                <p className="text-sm font-semibold text-slate-700 mb-1">Total Rewards Earned</p>
                <p className="text-4xl font-black text-amber-600">⭐ {Math.round(progress?.totalRewardEarned || 0)}</p>
              </div>
              <div className="p-5 bg-gradient-to-br from-orange-50 to-red-50 rounded-lg border border-orange-200 hover:shadow-lg transition-shadow">
                <p className="text-sm font-semibold text-slate-700 mb-1">Learning Streak</p>
                <p className="text-4xl font-black text-orange-600">🔥 {progress?.learningStreak || 0} days</p>
              </div>
              <div className="p-5 bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg border border-purple-200 hover:shadow-lg transition-shadow">
                <p className="text-sm font-semibold text-slate-700 mb-1">Pass Rate</p>
                <p className="text-4xl font-black text-purple-600">
                  {progress?.totalTestsTaken > 0 
                    ? Math.round((progress?.testsPassed / progress?.totalTestsTaken) * 100) 
                    : 0}%
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Recent Tests */}
        <div className="card">
          <h2 className="text-2xl font-black text-slate-900 mb-8">Recent Test Results</h2>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gradient-to-r from-indigo-50 to-pink-50 border-b-2 border-slate-300">
                <tr>
                  <th className="px-4 py-4 text-left font-bold text-slate-900">Date</th>
                  <th className="px-4 py-4 text-left font-bold text-slate-900">Score</th>
                  <th className="px-4 py-4 text-left font-bold text-slate-900">Status</th>
                  <th className="px-4 py-4 text-left font-bold text-slate-900">Emotion</th>
                  <th className="px-4 py-4 text-left font-bold text-slate-900">Reward</th>
                </tr>
              </thead>
              <tbody>
                {analytics?.recentTests && analytics.recentTests.length > 0 ? (
                  analytics.recentTests.map((test, index) => (
                    <tr key={index} className="border-b border-slate-200 hover:bg-slate-50 transition-colors">
                      <td className="px-4 py-4 text-sm font-medium text-slate-700">
                        📅 {new Date(test.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                      </td>
                      <td className="px-4 py-4 font-bold text-lg text-indigo-600">{test.score}%</td>
                      <td className="px-4 py-4">
                        <span className={`px-4 py-2 rounded-full text-sm font-bold ${
                          test.passed ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
                        }`}>
                          {test.passed ? '✅ Passed' : '❌ Failed'}
                        </span>
                      </td>
                      <td className="px-4 py-4">
                        <span className={`emotion-badge emotion-${test.emotion.toLowerCase()}`}>
                          {test.emotion}
                        </span>
                      </td>
                      <td className="px-4 py-4 font-bold text-lg text-amber-600">⭐ +{test.reward}</td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="5" className="px-4 py-8 text-center text-slate-600 font-medium">
                      No tests taken yet
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Progress;
