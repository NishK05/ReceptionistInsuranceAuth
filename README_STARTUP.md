# HiyaFinal Dental Practice System

## Start Everything
```bash
./start_all.sh
```

## Stop Everything
```bash
./stop_all.sh
```

## Check Status
```bash
./status.sh
```

## What It Does
- Starts 4 services: Frontend (3000), Backend (8001), Receptionist (7001), Insurance (5001)
- Sets up Twilio webhooks for voice calls
- Patient calendar at http://localhost:3000
- Call +15108519782 to test voice bot

## Prerequisites
1. Node.js and npm installed
2. Python 3.12+ installed
3. Install dependencies:
   ```bash
   cd PatientFrontend/frontend && npm install
   cd ReceptionistAgent && pip install -r requirements.txt
   cd InsuranceBot && pip install -r requirements.txt
   ```
4. Configure environment files:
   - `ReceptionistAgent/.env.local`
   - `InsuranceBot/.env.local`

## Usage
1. Start system: `./start_all.sh`
2. Call +15108519782 to test voice bot
3. Visit http://localhost:3000 for patient calendar
4. Click "Verify Insurance" to test insurance calls

## Troubleshooting
- Port conflicts: Script will kill existing processes
- Service not starting: Check terminal logs
- Tunnel issues: Check internet connection
- Environment issues: Verify API keys in .env.local files

## Emergency Stop
```bash
pkill -f python
pkill -f node
pkill -f localtunnel
./stop_all.sh
```