import React, { useState, useEffect, useRef } from 'react';
import { Container, Box, Typography, CircularProgress, Alert, Button } from '@mui/material';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';

function PatientMonitor() {
  const { patientId } = useParams();
  const navigate = useNavigate();
  const [patient, setPatient] = useState(null);
  const [vitals, setVitals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [realTimeData, setRealTimeData] = useState(null);
  const [error, setError] = useState(null);
  const wsRef = useRef(null);

  // Fetch patient details
  useEffect(() => {
    const fetchPatient = async () => {
      try {
        const response = await axios.get(`/api/v1/patients/${patientId}`);
        setPatient(response.data);
      } catch (error) {
        setError('Patient not found');
        navigate('/');
      } finally {
        setLoading(false);
      }
    };

    fetchPatient();
  }, [patientId]);

  // Fetch vital signs history
  useEffect(() => {
    const fetchVitals = async () => {
      try {
        const response = await axios.get(`/api/v1/vitals/patient/${patientId}/latest`);
        setVitals([response.data]);
      } catch (error) {
        console.error('Error fetching vitals:', error);
      }
    };

    fetchVitals();
  }, [patientId]);

  // WebSocket for real-time data
  useEffect(() => {
    if (!patientId) return;

    const websocketUrl = `ws://localhost:8000/api/v1/vitals/ws/patients/${patientId}`;
    const ws = new WebSocket(websocketUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log('WebSocket connected for patient', patientId);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setRealTimeData(data);
        // Also add to the vitals list for history
        setVitals(prev => [data, ...prev.slice(0, 99)]); // Keep last 100 readings
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      // Attempt reconnection after 3 seconds
      const timer = setTimeout(() => {
        wsRef.current = new WebSocket(websocketUrl);
      }, 3000);
      return () => clearTimeout(timer);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    return () => {
      ws.close();
    };
  }, [patientId]);

  // Format data for Recharts
  const chartData = vitals.map((v, index) => ({
    key: index,
    timestamp: new Date(v.timestamp).toLocaleTimeString(),
    heart_rate: v.heart_rate || 0,
    systolic: v.systolic || 0,
    diastolic: v.diastolic || 0,
    spo2: v.spo2 || 0,
  }));

  if (loading || !patient) {
    return (
      <Box sx={{ pt: 4, pb: 4 }}>
        <Typography variant="h4">Patient Monitor</Typography>
        <CircularProgress />
        <Typography variant="body2">Loading patient data...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ pt: 4, pb: 4 }}>
        <Alert severity="error">{error}</Alert>
        <Button variant="contained" onClick={() => navigate('/')}>Back to Patient List</Button>
      </Box>
    );
  }

  return (
    <Container maxWidth="lg">
      <Box sx={{ pt: 3, pb: 3 }}>
        <Typography variant="h3">
          {patient.first_name} {patient.last_name} - {patient.mrn}
        </Typography>
        <Typography variant="body2" sx={{ color: 'text.secondary' }}>
          Room {patient.room_number} | Status: {patient.status}
        </Typography>
      </Box>

      {/* Vital Signs Summary Cards */}
      <Box sx={{ mt: 3, mb: 3 }}>
        {realTimeData && (
          <Box sx={{ display: 'flex', gap: 2 }}>
            <Box sx={{ flex: 1, p: 2, bgcolor: 'background.paper', borderRadius: 2 }}>
              <Typography variant="h5" component="h6">
                {realTimeData.heart_rate || 0} bpm
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Heart Rate
              </Typography>
            </Box>
            <Box sx={{ flex: 1, p: 2, bgcolor: 'background.paper', borderRadius: 2 }}>
              <Typography variant="h5" component="h6">
                {realTimeData.systorial || realTimeData.systolic || 0}/{realTimeData.diastolic || realTimeData.diastolic || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Blood Pressure
              </Typography>
            </Box>
            <Box sx={{ flex: 1, p: 2, bgcolor: 'background.paper', borderRadius: 2 }}>
              <Typography variant="h5" component="h6">
                {realTimeData.spo2 || 0}%
              </Typography>
              <Typography variant="body2" color="text.secondary">
                SpO2
              </Typography>
            </Box>
            {realTimeData.temperature && (
              <Box sx={{ flex: 1, p: 2, bgcolor: 'background.paper', borderRadius: 2 }}>
                <Typography variant="h5" component="h6">
                  {realTimeData.temperature.toFixed(1)}°C
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Temperature
                </Typography>
              </Box>
            )}
          </Box>
        )}
      </Box>

      {/* ECG Chart */}
      <Box sx={{ mt: 3, pb: 3 }}>
        <Typography variant="h5">ECG / Heart Rate Trend</Typography>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="timestamp" />
              <YAxis title="bpm" />
              <Tooltip />
              <Line type="monotone" dataKey="heart_rate" stroke="#8884d8" />
              <Legend verticalAlign="bottom" />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <Typography variant="body2">No data available yet</Typography>
        )}
      </Box>

      {/* Blood Pressure Trend */}
      {chartData.length > 1 && (
        <Box sx={{ mt: 3, pb: 3 }}>
          <Typography variant="h5">Blood Pressure Trend</Typography>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="timestamp" />
              <YAxis title="mmHg" />
              <Tooltip />
              <Line type="monotone" dataKey="systolic" stroke="#e53935" />
              <Line type="monotone" dataKey="diastolic" stroke="#1e88e5" />
              <Legend verticalAlign="bottom" />
            </LineChart>
          </ResponsiveContainer>
        </Box>
      )}

      {/* SpO2 Reading */}
      {realTimeData && (
        <Box sx={{ mt: 3, pb: 3 }}>
          <Typography variant="h5">Blood Oxygen (SpO2)</Typography>
          <Box
            sx={{
              width: 200,
              height: 200,
              borderRadius: "50%",
              bgcolor:
                realTimeData.spo2 >= 95 ? 'background.success' : 'background.error',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Typography variant="h4" sx={{ color: 'white' }}>
              {realTimeData.spo2 || 0}%
            </Typography>
            <Typography variant="body2" sx={{ color: 'white' }}>
              SpO2
            </Typography>
          </Box>
        </Box>
      )}

      {/* Action Button */}
      <Box sx={{ mt: 4 }}>
        <Button
          variant="contained"
          color="primary"
          onClick={() => navigate('/')}
          style={{ width: '100%' }}
        >
          ← Back to Patient List
        </Button>
      </Box>
    </Container>
  );
}

export default PatientMonitor;