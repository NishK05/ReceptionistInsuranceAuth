// Minimal store for appointments and metrics
import { create } from 'zustand'

interface Appointment {
  id: string
  startTime: string
  endTime: string
  patientName: string
  patientDob: string
  visitType: string
  reason?: string
  status: string
  insuranceStatus?: string
  insuranceNote?: string
  isDemo: boolean
  transcripts: any[] // eslint-disable-line @typescript-eslint/no-explicit-any
}

interface AppStore {
  appointments: Appointment[]
  setAppointments: (appointments: Appointment[]) => void
  addAppointment: (appointment: Appointment) => void
  updateAppointment: (id: string, updates: Partial<Appointment>) => void
}

export const useAppStore = create<AppStore>((set) => ({
  appointments: [],
  
  // Set all appointments
  setAppointments: (appointments) => set({ appointments }),
  
  // Add new appointment
  addAppointment: (appointment) => set((state) => ({
    appointments: [...state.appointments, appointment]
  })),
  
  // Update single appointment
  updateAppointment: (id, updates) => set((state) => ({
    appointments: state.appointments.map(apt => 
      apt.id === id ? { ...apt, ...updates } : apt
    )
  }))
}))
