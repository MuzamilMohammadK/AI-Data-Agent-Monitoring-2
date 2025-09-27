import React, { useState } from 'react';
import axios from 'axios';
import Table from './Table';
import Chart from './Chart';

const Chat = ({ sessionId }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = { type: 'user', text: input };
    setMessages([...messages, userMessage]);
    setLoading(true);

    try {
      const response = await axios.post('/query', {
        session_id: sessionId,
        question: input,
      });
      const botMessage = {
        type: 'bot',
        answer: response.data.answer,
        sql: response.data.sql,
        data: response.data.data,
        chart: response.data.chart,
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = { type: 'bot', text: 'Error: ' + error.response?.data?.detail || error.message };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
      setInput('');
    }
  };

  return (
    <div className="chat-container">
      <h2>Chat with Your Data</h2>
      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.type}`}>
            <strong>{msg.type === 'user' ? 'You' : 'AI'}:</strong>
            {msg.text && <p>{msg.text}</p>}
            {msg.answer && <p><strong>Answer:</strong> {msg.answer}</p>}
            {msg.sql && <pre>SQL: {msg.sql}</pre>}
            {msg.data && <Table data={msg.data} />}
            {msg.chart && <Chart src={msg.chart} />}
          </div>
        ))}
      </div>
      <div className="chat-input-container">
        <input
          className="chat-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Ask a question..."
          disabled={loading}
        />
        <button className="btn" onClick={handleSend} disabled={loading}>
          {loading && <span className="loading"></span>}
          {loading ? 'Thinking...' : 'Send'}
        </button>
      </div>
    </div>
  );
};

export default Chat;
