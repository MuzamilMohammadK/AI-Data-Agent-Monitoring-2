import React from 'react';

const Chart = ({ src }) => {
  if (!src) return null;

  if (src.startsWith('data:text/html;base64,')) {
    // Decode and render HTML
    const html = atob(src.split(',')[1]);
    return (
      <div style={{ margin: '10px 0' }} dangerouslySetInnerHTML={{ __html: html }} />
    );
  } else {
    // Fallback for image
    return (
      <div style={{ margin: '10px 0' }}>
        <img src={src} alt="Generated Chart" style={{ maxWidth: '100%', height: 'auto' }} />
      </div>
    );
  }
};

export default Chart;
