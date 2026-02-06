import React, { useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../contexts/AuthContext';

const Navbar = () => {
  const { user, logout } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="gradient-primary text-white sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 py-4">
        <div className="flex justify-between items-center">
          <div className="flex items-center gap-12">
            <div 
              className="text-3xl font-black cursor-pointer hover:scale-105 transition-transform duration-300 flex items-center gap-2"
              onClick={() => navigate('/dashboard')}
            >
              <span className="text-4xl">🧠</span>
              <span>EmoLearn</span>
            </div>
            <div className="hidden md:flex gap-2">
              <button 
                onClick={() => navigate('/dashboard')}
                className="px-4 py-2 rounded-lg transition-all duration-300 text-white hover:bg-white hover:bg-opacity-20 font-semibold"
              >
                📊 Dashboard
              </button>
              <button 
                onClick={() => navigate('/courses')}
                className="px-4 py-2 rounded-lg transition-all duration-300 text-white hover:bg-white hover:bg-opacity-20 font-semibold"
              >
                📚 Courses
              </button>
              <button 
                onClick={() => navigate('/progress')}
                className="px-4 py-2 rounded-lg transition-all duration-300 text-white hover:bg-white hover:bg-opacity-20 font-semibold"
              >
                📈 Progress
              </button>
            </div>
          </div>
          
          <div className="flex items-center gap-6">
            {user && (
              <>
                <div className="hidden sm:flex flex-col items-end">
                  <span className="text-sm font-semibold">
                    {user.firstName} {user.lastName}
                  </span>
                  <span className="text-xs opacity-90">Student</span>
                </div>
                <button
                  onClick={handleLogout}
                  className="px-4 py-2 rounded-lg bg-white bg-opacity-20 text-white font-semibold hover:bg-opacity-30 transition-all duration-300 border border-white border-opacity-30"
                >
                  Logout
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
