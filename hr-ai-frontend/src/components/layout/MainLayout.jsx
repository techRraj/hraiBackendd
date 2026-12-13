// src/components/layout/MainLayout.jsx
import { Outlet } from 'react-router-dom';
import ChatWidget from '../ChatWidget'; // ✅ Import the widget

export default function MainLayout() {
  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Your existing Sidebar/Navbar */}
      <aside className="w-64 bg-white border-r border-gray-200 hidden md:block">
        {/* ... sidebar content ... */}
      </aside>
      
      <main className="flex-1 overflow-auto">
        <Outlet /> 
      </main>

      {/* ✅ Add Chat Widget here - outside of Outlet so it persists */}
      <ChatWidget />
    </div>
  );
}