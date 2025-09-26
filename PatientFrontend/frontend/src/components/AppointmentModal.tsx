'use client'

import { useState, useEffect } from 'react'
import { useAppStore } from '@/store/appStore'

interface AppointmentModalProps {
  appointment: any // eslint-disable-line @typescript-eslint/no-explicit-any
  isOpen: boolean
  onClose: () => void
  onAction: (action: string, appointmentId: string) => void
}

export default function AppointmentModal({ appointment, isOpen, onClose, onAction }: AppointmentModalProps) {
  const [isVerifying, setIsVerifying] = useState(false)
  const [showTranscript, setShowTranscript] = useState(false)
  const [transcript, setTranscript] = useState('')
  // Local optimistic UI state so the modal reflects updates immediately
  const [localInsuranceStatus, setLocalInsuranceStatus] = useState<string>(appointment?.insuranceStatus || 'NEEDS_VERIFICATION')
  const [localInsuranceNote, setLocalInsuranceNote] = useState<string>(appointment?.insuranceNote || '')
  const { updateAppointment } = useAppStore()
  
  console.log('AppointmentModal render:', { isOpen, appointment })
  if (!isOpen || !appointment) return null

  const formatTime = (dateString: string) => {
    return new Date(dateString).toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    })
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      'CONFIRMED': 'bg-green-100 text-green-800',
      'PENDING': 'bg-yellow-100 text-yellow-800',
      'CANCELED': 'bg-red-100 text-red-800',
      'VERIFIED': 'bg-blue-100 text-blue-800'
    }
    return colors[status] || 'bg-gray-100 text-gray-800'
  }

  // Get insurance status color based on verification result
  const getInsuranceStatusColor = (status: string) => {
    switch (status) {
      case 'VERIFIED':
        return 'bg-green-100 text-green-800'
      case 'NOT_COVERED':
        return 'bg-red-100 text-red-800'
      case 'UNCERTAIN':
        return 'bg-yellow-100 text-yellow-800'
      case 'VERIFYING':
        return 'bg-blue-100 text-blue-800'
      default:
        return 'bg-blue-100 text-blue-800' // Default blue for never verified
    }
  }

  // Get insurance status text
  const getInsuranceStatusText = (status: string) => {
    switch (status) {
      case 'VERIFIED':
        return 'COVERED'
      case 'NOT_COVERED':
        return 'NOT COVERED'
      case 'UNCERTAIN':
        return 'UNCERTAIN'
      case 'VERIFYING':
        return 'VERIFYING'
      default:
        return 'NEEDS VERIFICATION'
    }
  }

  const handleVerifyInsurance = async () => {
    setIsVerifying(true)
    try {
      // Call the InsuranceBot to verify insurance
      const response = await fetch('http://localhost:5001/place_call', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          appointment_id: appointment.id,
          patient_name: appointment.patientName,
          patient_ssn_last4: appointment.patientSsn?.slice(-4) || '0000',
          reason_for_procedure: appointment.reason || appointment.visitType || 'Dental procedure',
          insurance_provider: appointment.insuranceProvider || 'Unknown'
          // phone_number removed - let the backend determine based on insurance_provider
        })
      })
      
      const result = await response.json()
      console.log('Insurance verification initiated:', result)
      
      // Update appointment status to VERIFYING
      await fetch(`http://localhost:8001/appointments/${appointment.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          insuranceStatus: 'VERIFYING',
          insuranceNote: 'Insurance verification call initiated'
        })
      })
      
      // Optimistically update global store and local state so UI reflects VERIFYING immediately
      updateAppointment(appointment.id, {
        insuranceStatus: 'VERIFYING',
        insuranceNote: 'Insurance verification call initiated'
      })
      setLocalInsuranceStatus('VERIFYING')
      setLocalInsuranceNote('Insurance verification call initiated')
      
      // Start polling for results
      pollForResults(result.call_sid)
      
    } catch (error) {
      console.error('Failed to verify insurance:', error)
    } finally {
      setIsVerifying(false)
    }
  }

  const pollForResults = async (callSid: string) => {
    const maxAttempts = 30 // Poll for up to 5 minutes (10 seconds * 30)
    let attempts = 0
    
    const poll = async () => {
      try {
        const response = await fetch(`http://localhost:5001/get_call_result/${callSid}`)
        const result = await response.json()
        
        if (result.status === 'success' && result.parsing_result) {
          // Determine final status based on parsing result
          let finalStatus = 'UNCERTAIN'
          let finalNote = result.parsing_result.summary || 'Insurance verification completed'

          if (result.parsing_result.status === 'yes') {
            finalStatus = 'VERIFIED'
          } else if (result.parsing_result.status === 'no') {
            finalStatus = 'NOT_COVERED'
          }

          // Always keep latest transcript for the viewer
          if (result.transcript) {
            setTranscript(result.transcript)
          }

          // Only commit results when definitive (avoid racing UNCERTAIN overwrites)
          if (finalStatus !== 'UNCERTAIN') {
            // Update appointment with final results (backend)
            await fetch(`http://localhost:8001/appointments/${appointment.id}`, {
              method: 'PATCH',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ 
                insuranceStatus: finalStatus,
                insuranceNote: finalNote
              })
            })

            // Optimistically update global store so Calendar color updates immediately
            updateAppointment(appointment.id, { insuranceStatus: finalStatus, insuranceNote: finalNote })

            // Update local modal display immediately
            setLocalInsuranceStatus(finalStatus)
            setLocalInsuranceNote(finalNote)

            // Stop polling on definitive result
            return
          }
          // If UNCERTAIN, keep polling without committing; UI remains VERIFYING
        }
        
        attempts++
        if (attempts < maxAttempts) {
          setTimeout(poll, 10000) // Poll every 10 seconds
        }
      } catch (error) {
        console.error('Error polling for results:', error)
        attempts++
        if (attempts < maxAttempts) {
          setTimeout(poll, 10000)
        }
      }
    }
    
    // Start polling after a short delay
    setTimeout(poll, 5000)
  }

  const handleViewTranscript = async () => {
    if (transcript) {
      setShowTranscript(true)
      return
    }
    
    // Try to fetch transcript from the latest verification
    try {
      // This would need to be implemented in the backend to store and retrieve transcripts
      console.log('Transcript viewing not yet implemented')
    } catch (error) {
      console.error('Failed to fetch transcript:', error)
    }
  }

  // Check if verification button should be shown
  const shouldShowVerifyButton = () => {
    const status = localInsuranceStatus || appointment.insuranceStatus
    return status === 'PENDING' || 
           status === 'UNCERTAIN' ||
           !status ||
           status === 'NEEDS_VERIFICATION'
  }

  return (
    <div className="fixed inset-0 bg-white/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 text-white p-6 rounded-t-2xl">
          <div className="flex justify-between items-start">
            <div>
              <h2 className="text-2xl font-bold">{appointment.patientName}</h2>
              <p className="text-blue-100 mt-1">{appointment.visitType}</p>
              <p className="text-blue-200 text-sm mt-1">
                {formatDate(appointment.startTime)} • {formatTime(appointment.startTime)} - {formatTime(appointment.endTime)}
              </p>
            </div>
            <button
              onClick={onClose}
              className="text-white hover:text-blue-200 transition-colors"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Patient Information */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Patient Information</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Full Name:</span>
                <p className="font-medium">{appointment.patientName}</p>
              </div>
              <div>
                <span className="text-gray-500">Last 4 SSN:</span>
                <p className="font-medium">{appointment.patientSsn || '****-****-0000'}</p>
              </div>
              <div>
                <span className="text-gray-500">Email:</span>
                <p className="font-medium">{appointment.patientEmail || 'patient@email.com'}</p>
              </div>
              <div>
                <span className="text-gray-500">Date of Birth:</span>
                <p className="font-medium">{appointment.patientDob || '2004-12-09'}</p>
              </div>
              <div>
                <span className="text-gray-500">Phone:</span>
                <p className="font-medium">{appointment.patientPhone || '6785078649'}</p>
              </div>
            </div>
          </div>

          {/* Insurance Information */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Insurance Information</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Provider:</span>
                <p className="font-medium">{appointment.insuranceProvider || 'Unknown'}</p>
              </div>
              <div>
                <span className="text-gray-500">Status:</span>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getInsuranceStatusColor(localInsuranceStatus || appointment.insuranceStatus)}`}>
                  {getInsuranceStatusText(localInsuranceStatus || appointment.insuranceStatus)}
                </span>
              </div>
              <div>
                <span className="text-gray-500">Insurance ID:</span>
                <p className="font-medium">{appointment.insuranceId || 'N/A'}</p>
              </div>
              <div>
                <span className="text-gray-500">Notes:</span>
                <p className="font-medium">{localInsuranceNote || appointment.insuranceNote || 'No verification attempted'}</p>
              </div>
            </div>
          </div>

          {/* Appointment Details */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Appointment Details</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Doctor:</span>
                <p className="font-medium">{appointment.doctor || 'Dr. Smith'}</p>
              </div>
              <div>
                <span className="text-gray-500">Reason:</span>
                <p className="font-medium">{appointment.reason || appointment.visitType}</p>
              </div>
              <div>
                <span className="text-gray-500">Notes:</span>
                <p className="font-medium">{appointment.notes || 'No additional notes'}</p>
              </div>
              <div>
                <span className="text-gray-500">Room:</span>
                <p className="font-medium">{appointment.room || 'Room 101'}</p>
              </div>
              <div>
                <span className="text-gray-500">Status:</span>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(appointment.status)}`}>
                  {appointment.status}
                </span>
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="flex flex-col space-y-3 pt-4 border-t border-gray-200">
            {/* Insurance Verification Button - only show if needed */}
            {shouldShowVerifyButton() && (
              <button
                onClick={handleVerifyInsurance}
                disabled={isVerifying || appointment.insuranceStatus === 'VERIFYING'}
                className={`w-full px-4 py-2 rounded-lg font-medium transition-colors ${
                  isVerifying || appointment.insuranceStatus === 'VERIFYING'
                    ? 'bg-yellow-400 text-yellow-800 cursor-not-allowed'
                    : 'bg-blue-500 hover:bg-blue-600 text-white'
                }`}
              >
                {isVerifying ? '🔄 Verifying Insurance...' : '📞 Verify Insurance'}
              </button>
            )}
            
            {/* View Transcript Button - only show if transcript exists */}
            {transcript && (
              <button
                onClick={handleViewTranscript}
                className="w-full px-4 py-2 rounded-lg font-medium transition-colors bg-gray-500 hover:bg-gray-600 text-white"
              >
                📄 View Call Transcript
              </button>
            )}
            
            {/* Other Actions */}
            <div className="flex space-x-4">
              <button
                onClick={() => onAction('cancel', appointment.id)}
                className="flex-1 bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg font-medium transition-colors"
              >
                Cancel Appointment
              </button>
              <button
                onClick={onClose}
                className="flex-1 bg-gray-500 hover:bg-gray-600 text-white px-4 py-2 rounded-lg font-medium transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Transcript Modal */}
      {showTranscript && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-60 p-4">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-semibold">Call Transcript</h3>
                <button
                  onClick={() => setShowTranscript(false)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="bg-gray-50 p-4 rounded-lg">
                <pre className="whitespace-pre-wrap text-sm">{transcript}</pre>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}