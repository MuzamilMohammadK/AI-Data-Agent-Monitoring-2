import React, { useState } from 'react';
import axios from 'axios';

const Upload = ({ onUpload }) => {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      onUpload(response.data.session_id);
    } catch (error) {
      const errorMessage = error.response?.data?.detail || error.message || 'Unknown error';
      alert('Error uploading file: ' + errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Upload Excel File</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="file-upload">Choose an Excel file (.xlsx or .xls)</label>
          <input
            id="file-upload"
            type="file"
            accept=".xlsx,.xls"
            onChange={(e) => setFile(e.target.files[0])}
            required
          />
        </div>
        <button className="btn" type="submit" disabled={loading}>
          {loading && <span className="loading"></span>}
          {loading ? 'Uploading...' : 'Upload'}
        </button>
      </form>
    </div>
  );
};

export default Upload;
