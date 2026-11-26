import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Box, CssBaseline } from '@mui/material';
import PatientList from './PatientList';
import PatientMonitor from './PatientMonitor';
import './App.css';

function App() {
  const selectPatient = (patient) => {
    // This state management could be replaced with context or URL params
    console.log('Patient selected:', patient);
  };

  return (
    <Router>
      <CssBaseline />
      <Box sx={{ px: 2, pb: 2 }}>
        <Routes>
          <Route path="/" element={<PatientList onPatientSelect={selectPatient} />} />
          <Route
            path="/patients/:patientId/monitor"
            element={<PatientMonitor />}
          />
        </Routes>
      </Box>
    </Router>
  );
}

export default App;