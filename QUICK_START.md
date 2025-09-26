# Quick Start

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