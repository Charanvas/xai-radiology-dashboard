import React from 'react';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  return (
    <div className="App">
      <h1 style={{color: 'white', padding: '20px'}}>XAI Radiology Dashboard</h1>
      <Dashboard />
    </div>
  );
}

export default App;