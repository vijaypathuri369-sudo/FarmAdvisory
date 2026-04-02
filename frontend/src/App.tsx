import { useState } from 'react';
import ChatInterface from './components/ChatInterface';
import References from './components/References';
import { Sprout } from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState<'chat' | 'references'>('chat');

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-yellow-50">
      <header className="bg-green-600 shadow-lg">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Sprout className="w-8 h-8 text-yellow-300" />
            <h1 className="text-2xl font-bold text-white">FarmAssist</h1>
          </div>
          <p className="text-green-100 text-sm hidden sm:block">
            AI-Powered Farming Assistant
          </p>
        </div>
      </header>

      <nav className="bg-white border-b border-green-200">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex gap-1">
            <button
              onClick={() => setActiveTab('chat')}
              className={`px-6 py-3 font-medium transition-colors ${
                activeTab === 'chat'
                  ? 'text-green-700 border-b-2 border-green-600'
                  : 'text-gray-600 hover:text-green-600'
              }`}
            >
              Chat
            </button>
            <button
              onClick={() => setActiveTab('references')}
              className={`px-6 py-3 font-medium transition-colors ${
                activeTab === 'references'
                  ? 'text-green-700 border-b-2 border-green-600'
                  : 'text-gray-600 hover:text-green-600'
              }`}
            >
              References
            </button>
          </div>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto p-4">
        {activeTab === 'chat' ? <ChatInterface /> : <References />}
      </main>
    </div>
  );
}

export default App;
