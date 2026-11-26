import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Button, Chip, Box, Typography, CircularProgress } from '@mui/material';
import axios from 'axios';

function PatientList({ onPatientSelect }) {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchPatients = async () => {
      try {
        const response = await axios.get('/api/v1/patients');
        setPatients(response.data);
      } catch (error) {
        console.error('Error fetching patients:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchPatients();
  }, [onPatientSelect]);

  const handlePatientSelect = (patient) => {
    onPatientSelect(patient);
    navigate(`/patients/${patient.id}/monitor`);
  };

  if (loading) {
    return (
      <Box sx={{ pt: 4, pb: 4 }}>
        <Typography variant="h6">Loading Patients...</Typography>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box sx={{ pt: 4, pb: 4 }}>
      <Typography variant="h4" sx={{ mb: 3 }}>
        Patient List
      </Typography>
      
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>MRN</TableCell>
              <TableCell>Patient Name</TableCell>
              <TableCell>Room</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {patients.map((patient) => (
              <TableRow key={patient.id} sx={{ hover: true }}>
                <TableCell component={Link} to={`/patients/${patient.id}/monitor`}>
                  {patient.mrn}
                </TableCell>
                <TableCell>{patient.first_name} {patient.last_name}</TableCell>
                <TableCell>{patient.room_number || 'N/A'}</TableCell>
                <TableCell>
                  <Chip
                    label={patient.status}
                    color={patient.status === 'critical' ? 'error' : 'primary'}
                  />
                </TableCell>
                <TableCell>
                  <Button
                    variant="contained"
                    color="primary"
                    sx={{ px: 2, py: 1 }}
                    onClick={() => handlePatientSelect(patient)}
                  >
                    View Monitor
                  </Button>
                </TableCell>
              </TableRow>
            ))}
            {patients.length === 0 && (
              <TableRow>
                <TableCell colSpan={5}>
                  <Typography variant="body2">No patients found. Add a patient via the Python API.</Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}

export default PatientList;