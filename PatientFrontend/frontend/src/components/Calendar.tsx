'use client'

import { useState } from 'react'
import FullCalendar from '@fullcalendar/react'
import dayGridPlugin from '@fullcalendar/daygrid'
import timeGridPlugin from '@fullcalendar/timegrid'
import interactionPlugin from '@fullcalendar/interaction'

interface CalendarProps {
  appointments: any[] // eslint-disable-line @typescript-eslint/no-explicit-any
  onEventClick: (appointment: any) => void // eslint-disable-line @typescript-eslint/no-explicit-any
}

const getStatusColor = (appointment: any) => {
  // Color based on insurance status
  const insuranceStatus = appointment.insuranceStatus;
  
  if (insuranceStatus === 'VERIFIED') {
    return '#10b981'; // Light green for covered
  } else if (insuranceStatus === 'NOT_COVERED') {
    return '#ef4444'; // Light red for not covered
  } else if (insuranceStatus === 'UNCLEAR') {
    return '#6b7280'; // Grey for unclear
  } else if (insuranceStatus === 'VERIFYING') {
    return '#f59e0b'; // Orange for verifying
  } else {
    return '#3b82f6'; // Blue for pending
  }
}

export default function Calendar({ appointments, onEventClick }: CalendarProps) {
  const [view, setView] = useState<'timeGridWeek' | 'timeGridDay'>('timeGridWeek')

  const events = appointments.map(apt => {
    console.log('Processing appointment:', apt.id, apt.patientName, apt.startTime, apt.endTime)
    
    // Special debugging for Shreya Khanna
    if (apt.patientName === 'Shreya Khanna') {
      console.log('🔍 Shreya Khanna Debug:')
      console.log('  - Original startTime:', apt.startTime)
      console.log('  - Original endTime:', apt.endTime)
      console.log('  - Date object:', new Date(apt.startTime))
      console.log('  - Local string:', new Date(apt.startTime).toLocaleString())
      console.log('  - ISO string:', new Date(apt.startTime).toISOString())
    }
    
    return {
      id: apt.id,
      title: apt.patientName, // Just show the patient name
      start: apt.startTime,
      end: apt.endTime,
      backgroundColor: getStatusColor(apt),
      borderColor: getStatusColor(apt),
      textColor: '#ffffff',
      extendedProps: apt
    }
  })

  console.log('📅 Calendar - Total appointments:', appointments.length)
  console.log('📅 Calendar - Generated events:', events.length)
  console.log('📅 Calendar - Appointments data:', appointments)
  console.log('📅 Calendar - Events data:', events)
  

  return (
    <div className="bg-white/90 backdrop-blur-sm rounded-2xl shadow-2xl border border-gray-200">
      <div className="p-6 border-b border-gray-200">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-2xl font-bold text-gray-800">📅 Appointment Calendar</h2>
            <p className="text-sm text-gray-600 mt-1">Manage dental appointments and patient schedules</p>
          </div>
          <button
            onClick={() => setView(view === 'timeGridWeek' ? 'timeGridDay' : 'timeGridWeek')}
            className="bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white px-6 py-3 rounded-xl text-sm font-semibold transition-all duration-200 shadow-lg"
          >
            {view === 'timeGridWeek' ? '📅 Day View' : '📊 Week View'}
          </button>
        </div>
      </div>
      
      <div className="p-6">
        <FullCalendar
          plugins={[dayGridPlugin, timeGridPlugin, interactionPlugin]}
          initialView={view}
          headerToolbar={{ left: 'prev,next today', center: 'title', right: '' }}
          events={events}
          eventClick={(info) => {
            console.log('Event clicked:', info.event.title, info.event.extendedProps)
            onEventClick(info.event.extendedProps)
          }}
          datesSet={(dateInfo) => {
            console.log('📅 Calendar Date Range:', {
              start: dateInfo.start,
              end: dateInfo.end,
              startStr: dateInfo.startStr,
              endStr: dateInfo.endStr,
              view: dateInfo.view.type
            })
          }}
          slotDuration="00:30:00"
          slotLabelInterval="01:00:00"
          height="auto"
          allDaySlot={false}
          slotMinTime="08:00:00"
          slotMaxTime="18:00:00"
          nowIndicator={true}
          eventDisplay="block"
          dayMaxEvents={true}
          moreLinkClick="popover"
          eventTextColor="#ffffff"
          eventClassNames="appointment-event"
          selectable={false}
          selectMirror={false}
          eventStartEditable={false}
          eventDurationEditable={false}
          eventResizableFromStart={false}
          key={`${view}-${appointments.length}`}
        />
      </div>
    </div>
  )
}
