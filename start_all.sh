#!/bin/bash

# HiyaFinal - Complete System Startup Script
# This script starts all necessary services and tunnels for the dental practice system

set -e  # Exit on any error

echo "🚀 Starting HiyaFinal Dental Practice System..."
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${YELLOW}⚠️  Port $1 is already in use${NC}"
        return 1
    else
        return 0
    fi
}

# Function to kill existing processes on ports
kill_port() {
    echo -e "${YELLOW}🔄 Checking for existing processes on port $1...${NC}"
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${YELLOW}⚠️  Killing existing process on port $1${NC}"
        lsof -ti:$1 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
}

# Function to start a service in background
start_service() {
    local name=$1
    local command=$2
    local port=$3
    
    echo -e "${BLUE}🚀 Starting $name...${NC}"
    kill_port $port
    
    # Start the service in background
    eval "$command" &
    local pid=$!
    
    # Wait a moment and check if it's still running
    sleep 3
    if kill -0 $pid 2>/dev/null; then
        echo -e "${GREEN}✅ $name started successfully (PID: $pid)${NC}"
        echo $pid > "/tmp/$(echo $name | tr '[:upper:]' '[:lower:]').pid"
    else
        echo -e "${RED}❌ Failed to start $name${NC}"
        exit 1
    fi
}

# Function to start tunnel
start_tunnel() {
    local name=$1
    local port=$2
    local subdomain=$3
    
    echo -e "${BLUE}🌐 Starting $name tunnel...${NC}"
    
    # Kill existing tunnel processes
    pkill -f "localtunnel.*$subdomain" 2>/dev/null || true
    sleep 2
    
    # Start tunnel in background
    npx localtunnel --port $port --subdomain $subdomain &
    local pid=$!
    
    # Wait and check
    sleep 5
    if kill -0 $pid 2>/dev/null; then
        echo -e "${GREEN}✅ $name tunnel started (PID: $pid)${NC}"
        echo $pid > "/tmp/$(echo $name | tr '[:upper:]' '[:lower:]')_tunnel.pid"
    else
        echo -e "${RED}❌ Failed to start $name tunnel${NC}"
        exit 1
    fi
}

# Main execution
echo -e "${BLUE}📋 System Components:${NC}"
echo "   • ReceptionistAgent (Voice Bot) - Port 7001"
echo "   • InsuranceBot (Outbound Calls) - Port 5001" 
echo "   • Frontend Backend (API) - Port 8001"
echo "   • React Frontend - Port 3000"
echo "   • Tunnels for Twilio webhooks"
echo ""

# Change to project directory
cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal

# 1. Start Frontend Backend (Python API)
start_service "Frontend Backend" "python frontend_backend.py" 8001

# 2. Start ReceptionistAgent (Voice Bot)
start_service "ReceptionistAgent" "cd ReceptionistAgent && python receptionistAgent.py" 7001

# 3. Start InsuranceBot
start_service "InsuranceBot" "cd InsuranceBot && python insurancebot.py" 5001

# 4. Start React Frontend
start_service "React Frontend" "cd PatientFrontend/frontend && npm run dev" 3000

# 5. Start Tunnels
echo -e "${BLUE}🌐 Starting tunnels for Twilio webhooks...${NC}"
start_tunnel "Dental Voice" 7001 "dental-voice-test"
start_tunnel "Insurance Bot" 5001 "insurance-bot-test"

# Wait a moment for everything to start
echo -e "${YELLOW}⏳ Waiting for all services to initialize...${NC}"
sleep 10

# Display status
echo ""
echo -e "${GREEN}🎉 All services started successfully!${NC}"
echo "================================================"
echo ""
echo -e "${BLUE}📊 Service Status:${NC}"
echo "   • Frontend Backend:    http://localhost:8001"
echo "   • ReceptionistAgent:  http://localhost:7001"
echo "   • InsuranceBot:       http://localhost:5001"
echo "   • React Frontend:     http://localhost:3000"
echo ""
echo -e "${BLUE}🌐 Twilio Webhooks:${NC}"
echo "   • ReceptionistAgent:  https://dental-voice-test.loca.lt/inbound"
echo "   • InsuranceBot:       https://insurance-bot-test.loca.lt/wait_for_voice"
echo ""
echo -e "${BLUE}📞 Twilio Phone Numbers:${NC}"
echo "   • Inbound Calls:      [CONFIGURED_IN_ENV]"
echo "   • Outbound Calls:     [CONFIGURED_IN_ENV]"
echo ""
echo -e "${YELLOW}💡 To stop all services, run: ./stop_all.sh${NC}"
echo -e "${YELLOW}💡 To view logs, check the terminal output above${NC}"
echo ""

# Keep script running and show process status
echo -e "${BLUE}📈 Monitoring services... (Press Ctrl+C to stop all)${NC}"
echo ""

# Function to check if services are still running
check_services() {
    local all_running=true
    
    # Check each service
    if ! kill -0 $(cat /tmp/frontend_backend.pid 2>/dev/null) 2>/dev/null; then
        echo -e "${RED}❌ Frontend Backend stopped${NC}"
        all_running=false
    fi
    
    if ! kill -0 $(cat /tmp/receptionistagent.pid 2>/dev/null) 2>/dev/null; then
        echo -e "${RED}❌ ReceptionistAgent stopped${NC}"
        all_running=false
    fi
    
    if ! kill -0 $(cat /tmp/insurancebot.pid 2>/dev/null) 2>/dev/null; then
        echo -e "${RED}❌ InsuranceBot stopped${NC}"
        all_running=false
    fi
    
    if ! kill -0 $(cat /tmp/react_frontend.pid 2>/dev/null) 2>/dev/null; then
        echo -e "${RED}❌ React Frontend stopped${NC}"
        all_running=false
    fi
    
    if [ "$all_running" = true ]; then
        echo -e "${GREEN}✅ All services running${NC}"
    fi
}

# Monitor loop
while true; do
    check_services
    sleep 30
done
