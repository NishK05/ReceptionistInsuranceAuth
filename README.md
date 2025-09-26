# Receptionist Insurance Authentication System

A comprehensive system for automating insurance verification calls using AI-powered receptionist and insurance bot agents.

## 🏗️ Architecture

This system consists of three main components:

1. **ReceptionistAgent** - Handles incoming patient calls and collects insurance information
2. **InsuranceBot** - Automatically calls insurance providers to verify coverage
3. **PatientFrontend** - Next.js web interface for patients to view appointment status

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 18+
- Twilio account with phone numbers
- OpenAI API key

### Environment Setup

1. Copy the example environment file:
   ```bash
   cp env.example .env.local
   ```

2. Create environment files for each component:
   ```bash
   # ReceptionistAgent
   cp env.example ReceptionistAgent/.env.local
   
   # InsuranceBot  
   cp env.example InsuranceBot/.env.local
   
   # PatientFrontend
   cp env.example PatientFrontend/frontend/.env.local
   ```

3. Fill in your actual values in each `.env.local` file:
   - `TWILIO_SID` - Your Twilio Account SID
   - `TWILIO_TOKEN` - Your Twilio Auth Token
   - `TWILIO_NUM` - Your Twilio phone number
   - `OPENAI_API_KEY` - Your OpenAI API key
   - `PAYER_NUM` - Phone number for insurance verification calls
   - `PRIMERA_HEALTHCARE_PHONE` - Primera Healthcare phone number

### Installation

1. **Install Python dependencies:**
   ```bash
   # ReceptionistAgent
   cd ReceptionistAgent
   pip install -r requirements.txt
   
   # InsuranceBot
   cd ../InsuranceBot
   pip install -r requirements.txt
   ```

2. **Install Node.js dependencies:**
   ```bash
   # PatientFrontend
   cd PatientFrontend/frontend
   npm install
   ```

### Running the System

1. **Start all services:**
   ```bash
   ./start_all.sh
   ```

2. **Check status:**
   ```bash
   ./status.sh
   ```

3. **Stop all services:**
   ```bash
   ./stop_all.sh
   ```

## 📁 Project Structure

```
├── ReceptionistAgent/          # AI receptionist for patient calls
│   ├── receptionistAgent.py    # Main Flask application
│   ├── parse.py               # Call transcript parsing
│   └── requirements.txt       # Python dependencies
├── InsuranceBot/              # AI bot for insurance verification
│   ├── insurancebot.py        # Main Flask application  
│   ├── parse.py               # Call transcript parsing
│   └── requirements.txt       # Python dependencies
├── PatientFrontend/            # Next.js web interface
│   └── frontend/              # Next.js application
├── shared_data.py             # Shared data structures
├── frontend_backend.py         # Backend API for frontend
└── start_all.sh               # Script to start all services
```

## 🔧 Configuration

### Twilio Setup

1. Create a Twilio account
2. Purchase phone numbers for inbound and outbound calls
3. Set up webhooks pointing to your deployed services
4. Configure the phone numbers in your `.env.local` files

### OpenAI Setup

1. Create an OpenAI account
2. Generate an API key
3. Add the key to your `.env.local` files

## 🚨 Security Notes

- **Never commit `.env.local` files** - They contain sensitive API keys
- All sensitive configuration is loaded from environment variables
- Phone numbers and API keys are not hardcoded in the source code
- Use the provided `.gitignore` to ensure sensitive files are excluded

## 📞 Phone Number Configuration

The system uses environment variables for all phone numbers:

- `TWILIO_NUM` - Your Twilio phone number for receiving calls
- `PAYER_NUM` - Phone number for making insurance verification calls  
- `PRIMERA_HEALTHCARE_PHONE` - Primera Healthcare contact number

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure no sensitive data is committed
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
