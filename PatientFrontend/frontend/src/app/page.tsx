'use client'

import { useState, useEffect } from 'react'
import { useAppStore } from '@/store/appStore'
import Calendar from '@/components/Calendar'
import AppointmentModal from '@/components/AppointmentModal'

export default function Home() {
  const [selectedAppointment, setSelectedAppointment] = useState(null)
  
  // Debug selected appointment changes
  useEffect(() => {
    console.log('Selected appointment changed:', selectedAppointment)
  }, [selectedAppointment])
  const { appointments, setAppointments } = useAppStore()

  useEffect(() => {
    console.log('🚀 useEffect triggered - calling fetchAppointments')
    fetchAppointments()
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const fetchAppointments = async () => {
    try {
      console.log('🔄 Fetching appointments from http://localhost:8001/appointments')
      const response = await fetch('http://localhost:8001/appointments')
      console.log('📡 Response status:', response.status)
      const data = await response.json()
      console.log('📋 Fetched appointments:', data.length, 'appointments')
      console.log('📋 First appointment:', data[0])
      setAppointments(data) // This now uses the store's setAppointments method
      console.log('✅ Appointments set in store')
    } catch (error) {
      console.error('❌ Failed to fetch appointments:', error)
    }
  }

  const handleAppointmentAction = async (action: string, appointmentId: string) => {
    try {
      if (action === 'cancel') {
        await fetch(`http://localhost:8001/appointments/${appointmentId}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ status: 'CANCELED' })
        })
        fetchAppointments()
      }
    } catch (error) {
      console.error('Failed to perform action:', error)
    }
  }

  return (
    <div className="p-8">
      {/* Calendar */}
      <Calendar 
        appointments={appointments}
        onEventClick={(appointment) => {
          console.log('Calendar event clicked:', appointment)
          setSelectedAppointment(appointment)
        }}
      />

      {/* Appointment Modal */}
      <AppointmentModal
        appointment={selectedAppointment}
        isOpen={selectedAppointment !== null}
        onClose={() => setSelectedAppointment(null)}
        onAction={handleAppointmentAction}
      />
    </div>
  )
}
