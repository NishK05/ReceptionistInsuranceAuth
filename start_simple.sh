#!/bin/bash

# HiyaFinal - Simple Startup Script
# This script starts all services in separate terminal windows

echo "🚀 Starting HiyaFinal Dental Practice System..."
echo "================================================"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Change to project directory
cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal

echo -e "${BLUE}📋 Starting services...${NC}"

# Start Frontend Backend
echo -e "${BLUE}🚀 Starting Frontend Backend (Port 8001)...${NC}"
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal && python frontend_backend.py"'
sleep 3

# Start ReceptionistAgent
echo -e "${BLUE}🚀 Starting ReceptionistAgent (Port 7001)...${NC}"
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal/ReceptionistAgent && python receptionistAgent.py"'
sleep 3

# Start InsuranceBot
echo -e "${BLUE}🚀 Starting InsuranceBot (Port 5001)...${NC}"
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal/InsuranceBot && python insurancebot.py"'
sleep 3

# Start React Frontend
echo -e "${BLUE}🚀 Starting React Frontend (Port 3000)...${NC}"
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal/PatientFrontend/frontend && npm run dev"'
sleep 5

# Start Tunnels
echo -e "${BLUE}🌐 Starting tunnels...${NC}"
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal && npx localtunnel --port 7001 --subdomain dental-voice-test"'
sleep 3
osascript -e 'tell app "Terminal" to do script "cd /Users/nishanthkankipati/Documents/Dreams/HiyaFinal && npx localtunnel --port 5001 --subdomain insurance-bot-test"'

echo ""
echo -e "${GREEN}🎉 All services started in separate terminal windows!${NC}"
echo "================================================"
echo ""
echo -e "${BLUE}📊 Service URLs:${NC}"
echo "   • React Frontend:     http://localhost:3000"
echo "   • Frontend Backend:   http://localhost:8001"
echo "   • ReceptionistAgent:  http://localhost:7001"
echo "   • InsuranceBot:       http://localhost:5001"
echo ""
echo -e "${BLUE}🌐 Twilio Webhooks:${NC}"
echo "   • ReceptionistAgent:  https://dental-voice-test.loca.lt/inbound"
echo "   • InsuranceBot:       https://insurance-bot-test.loca.lt/wait_for_voice"
echo ""
echo -e "${BLUE}📞 Twilio Phone Numbers:${NC}"
echo "   • Inbound Calls:      +15108519782"
echo "   • Outbound Calls:     +19255923431"
echo ""
echo -e "${YELLOW}💡 Each service runs in its own terminal window${NC}"
echo -e "${YELLOW}💡 To stop services, close the terminal windows or run: ./stop_all.sh${NC}"
