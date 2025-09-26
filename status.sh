#!/bin/bash

# HiyaFinal - System Status Check Script
# This script checks the status of all services

echo "📊 HiyaFinal System Status"
echo "=========================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check service status
check_service() {
    local name=$1
    local port=$2
    local url=$3
    
    echo -e "${BLUE}🔍 Checking $name...${NC}"
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${GREEN}✅ $name is running on port $port${NC}"
        if [ ! -z "$url" ]; then
            if curl -s --connect-timeout 5 "$url" >/dev/null 2>&1; then
                echo -e "${GREEN}✅ $name is responding to HTTP requests${NC}"
            else
                echo -e "${YELLOW}⚠️  $name is running but not responding to HTTP${NC}"
            fi
        fi
    else
        echo -e "${RED}❌ $name is not running on port $port${NC}"
    fi
    echo ""
}

# Function to check tunnel status
check_tunnel() {
    local name=$1
    local subdomain=$2
    
    echo -e "${BLUE}🌐 Checking $name tunnel...${NC}"
    
    if pgrep -f "localtunnel.*$subdomain" >/dev/null; then
        echo -e "${GREEN}✅ $name tunnel is running${NC}"
        echo -e "${BLUE}   URL: https://$subdomain.loca.lt${NC}"
    else
        echo -e "${RED}❌ $name tunnel is not running${NC}"
    fi
    echo ""
}

# Check all services
check_service "Frontend Backend" 8001 "http://localhost:8001/health"
check_service "ReceptionistAgent" 7001 "http://localhost:7001/test_fetch_schedule"
check_service "InsuranceBot" 5001 "http://localhost:5001/place_call"
check_service "React Frontend" 3000 "http://localhost:3000"

# Check tunnels
check_tunnel "Dental Voice" "dental-voice-test"
check_tunnel "Insurance Bot" "insurance-bot-test"

# Check for PID files
echo -e "${BLUE}📁 PID Files Status:${NC}"
pid_files=(
    "/tmp/frontend_backend.pid"
    "/tmp/receptionistagent.pid"
    "/tmp/insurancebot.pid"
    "/tmp/react_frontend.pid"
    "/tmp/dental_voice_tunnel.pid"
    "/tmp/insurance_bot_tunnel.pid"
)

for pid_file in "${pid_files[@]}"; do
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if kill -0 $pid 2>/dev/null; then
            echo -e "${GREEN}✅ $(basename $pid_file) - PID $pid is running${NC}"
        else
            echo -e "${YELLOW}⚠️  $(basename $pid_file) - PID $pid is not running${NC}"
        fi
    else
        echo -e "${RED}❌ $(basename $pid_file) - No PID file${NC}"
    fi
done

echo ""
echo -e "${BLUE}📞 Twilio Configuration:${NC}"
echo "   • Inbound Number: +15108519782"
echo "   • Outbound Number: +19255923431"
echo "   • ReceptionistAgent Webhook: https://dental-voice-test.loca.lt/inbound"
echo "   • InsuranceBot Webhook: https://insurance-bot-test.loca.lt/wait_for_voice"
echo ""
echo -e "${YELLOW}💡 To start all services: ./start_all.sh${NC}"
echo -e "${YELLOW}💡 To stop all services: ./stop_all.sh${NC}"
