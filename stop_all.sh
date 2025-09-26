#!/bin/bash

# HiyaFinal - Complete System Shutdown Script
# This script stops all services and cleans up processes

echo "🛑 Stopping HiyaFinal Dental Practice System..."
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to stop service by PID file
stop_service() {
    local name=$1
    local pid_file=$2
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 $pid 2>/dev/null; then
            echo -e "${BLUE}🛑 Stopping $name (PID: $pid)...${NC}"
            kill $pid 2>/dev/null || true
            sleep 2
            if kill -0 $pid 2>/dev/null; then
                echo -e "${YELLOW}⚠️  Force killing $name...${NC}"
                kill -9 $pid 2>/dev/null || true
            fi
            echo -e "${GREEN}✅ $name stopped${NC}"
        else
            echo -e "${YELLOW}⚠️  $name was not running${NC}"
        fi
        rm -f "$pid_file"
    else
        echo -e "${YELLOW}⚠️  No PID file found for $name${NC}"
    fi
}

# Function to kill processes by port
kill_port() {
    local port=$1
    local name=$2
    
    echo -e "${BLUE}🔍 Checking port $port for $name...${NC}"
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${YELLOW}⚠️  Killing processes on port $port${NC}"
        lsof -ti:$port | xargs kill -9 2>/dev/null || true
        sleep 2
    else
        echo -e "${GREEN}✅ Port $port is free${NC}"
    fi
}

# Function to kill processes by name pattern
kill_pattern() {
    local pattern=$1
    local name=$2
    
    echo -e "${BLUE}🔍 Checking for $name processes...${NC}"
    if pgrep -f "$pattern" >/dev/null; then
        echo -e "${YELLOW}⚠️  Killing $name processes...${NC}"
        pkill -f "$pattern" 2>/dev/null || true
        sleep 2
    else
        echo -e "${GREEN}✅ No $name processes found${NC}"
    fi
}

# Stop services by PID files
echo -e "${BLUE}🛑 Stopping services by PID files...${NC}"
stop_service "Frontend Backend" "/tmp/frontend_backend.pid"
stop_service "ReceptionistAgent" "/tmp/receptionistagent.pid"
stop_service "InsuranceBot" "/tmp/insurancebot.pid"
stop_service "React Frontend" "/tmp/react_frontend.pid"

# Stop tunnels by PID files
echo -e "${BLUE}🛑 Stopping tunnels by PID files...${NC}"
stop_service "Dental Voice Tunnel" "/tmp/dental_voice_tunnel.pid"
stop_service "Insurance Bot Tunnel" "/tmp/insurance_bot_tunnel.pid"

# Kill processes by port (backup method)
echo -e "${BLUE}🛑 Killing processes by port...${NC}"
kill_port 8001 "Frontend Backend"
kill_port 7001 "ReceptionistAgent"
kill_port 5001 "InsuranceBot"
kill_port 3000 "React Frontend"

# Kill tunnel processes by pattern
echo -e "${BLUE}🛑 Killing tunnel processes...${NC}"
kill_pattern "localtunnel.*dental-voice-test" "Dental Voice Tunnel"
kill_pattern "localtunnel.*insurance-bot-test" "Insurance Bot Tunnel"

# Kill any remaining Python processes related to our services
echo -e "${BLUE}🛑 Cleaning up Python processes...${NC}"
kill_pattern "python.*receptionistAgent.py" "ReceptionistAgent"
kill_pattern "python.*insurancebot.py" "InsuranceBot"
kill_pattern "python.*frontend_backend.py" "Frontend Backend"

# Kill any remaining Node processes related to our frontend
echo -e "${BLUE}🛑 Cleaning up Node processes...${NC}"
kill_pattern "npm.*run.*dev" "React Frontend"
kill_pattern "next.*dev" "Next.js"

# Clean up PID files
echo -e "${BLUE}🧹 Cleaning up PID files...${NC}"
rm -f /tmp/frontend_backend.pid
rm -f /tmp/receptionistagent.pid
rm -f /tmp/insurancebot.pid
rm -f /tmp/react_frontend.pid
rm -f /tmp/dental_voice_tunnel.pid
rm -f /tmp/insurance_bot_tunnel.pid

echo ""
echo -e "${GREEN}✅ All services stopped successfully!${NC}"
echo "================================================"
echo ""
echo -e "${BLUE}📊 Final Status Check:${NC}"

# Final status check
ports=(8001 7001 5001 3000)
for port in "${ports[@]}"; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${RED}❌ Port $port is still in use${NC}"
    else
        echo -e "${GREEN}✅ Port $port is free${NC}"
    fi
done

echo ""
echo -e "${GREEN}🎉 System shutdown complete!${NC}"
echo -e "${YELLOW}💡 To start all services again, run: ./start_all.sh${NC}"
