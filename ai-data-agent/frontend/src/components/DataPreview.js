import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Table from './Table';
import Chart from './Chart';

const DataPreview = ({ sessionId }) => {
  const [tables, setTables] = useState([]);
  const [autoCharts, setAutoCharts] = useState([]);
  const [autoVisualizations, setAutoVisualizations] = useState([]);
  const [autoAnswers, setAutoAnswers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    const fetchPreview = async () => {
      try {
        const response = await axios.get(`/preview/${sessionId}`);
        setTables(response.data.tables);
      } catch (error) {
        console.error('Error fetching preview:', error);
      } finally {
        setLoading(false);
      }
    };
    if (sessionId) fetchPreview();
  }, [sessionId]);

  useEffect(() => {
    const generateAutoAnalysis = async () => {
      if (tables.length > 0 && autoCharts.length === 0 && !analyzing) {
        setAnalyzing(true);
        const questions = [
          'Provide summary statistics for numerical columns.',
          'Show distribution of categorical data.',
          'Identify top trends or values in the dataset.',
          'Generate a correlation overview if applicable.',
        ];
        const charts = [];
        const answers = [];
        const visualizations = [];
        for (const question of questions) {
          try {
            const response = await axios.post('/query', {
              session_id: sessionId,
              question: question,
            });
            if (response.data.chart) {
              charts.push({ question, chart: response.data.chart });
              visualizations.push({
                id: visualizations.length,
                title: question,
                chart: response.data.chart,
                data: response.data.data
              });
            }
            if (response.data.answer) {
              answers.push({ question, answer: response.data.answer });
            }
          } catch (error) {
            console.error('Error generating auto analysis:', error);
          }
        }
        setAutoCharts(charts);
        setAutoAnswers(answers);
        setAutoVisualizations(visualizations);
        setAnalyzing(false);
      }
    };
    generateAutoAnalysis();
  }, [tables, sessionId, autoCharts, analyzing]);

  if (loading) return <p>Loading data preview...</p>;

  return (
    <div>
      <h2>Data Preview & Auto-Analysis</h2>
      {tables.map((table, idx) => (
        <div key={idx} style={{ marginBottom: '20px' }}>
          <h3>{table.name} ({table.total_rows} rows)</h3>
          <Table data={table.rows} />
        </div>
      ))}
      {analyzing && <p>Generating automatic visualizations...</p>}
      {autoAnswers.length > 0 && (
        <div style={{ marginTop: '20px' }}>
          <h3>Automatic Data Analysis</h3>
          {autoAnswers.map((item, idx) => (
            <div key={idx} style={{ marginBottom: '20px' }}>
              <p><strong>{item.question}</strong></p>
              <p>{item.answer}</p>
            </div>
          ))}
        </div>
      )}
      {autoVisualizations.length > 0 && (
        <div style={{ marginTop: '20px' }}>
          <h3>Automatic Data Visualizations</h3>
          {autoVisualizations.map((vis, idx) => (
            <div key={idx} style={{ marginBottom: '30px', padding: '10px', border: '1px solid #ddd' }}>
              <h4>{vis.title}</h4>
              <Chart chartData={vis.chart} data={vis.data} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default DataPreview;
