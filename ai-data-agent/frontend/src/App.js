import React, { useState } from 'react';
import Upload from './components/Upload';
import DataPreview from './components/DataPreview';
import Chat from './components/Chat';
import './App.css';

function App() {
  const [sessionId, setSessionId] = useState(null);
  const [showChat, setShowChat] = useState(false);

  return (
    <div className="App">
      <header className="App-header">
        <h1>AI Data Agent</h1>
        <p>Upload an Excel file and ask questions about your data.</p>
      </header>
      <div className="content">
        {!sessionId ? (
          <div className="card">
            <Upload onUpload={setSessionId} />
          </div>
        ) : !showChat ? (
          <div className="card">
            <DataPreview sessionId={sessionId} />
            <button className="btn" onClick={() => setShowChat(true)}>Start Asking Questions</button>
          </div>
        ) : (
          <div className="card">
            <Chat sessionId={sessionId} />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
