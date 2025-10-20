# InsightBot - Multi-Agent CRM & Inbox Intelligence Platform

InsightBot is a sophisticated AI-powered platform that uses a multi-agent orchestration system to seamlessly integrate with any CRM, intelligently analyze inbox emails, and generate personalized messages and action recommendations.

![InsightBot Dashboard](https://via.placeholder.com/800x400/0ea5e9/ffffff?text=InsightBot+Dashboard)

## Features

### 🤖 Multi-Agent System
- **Orchestrator Agent**: Coordinates all other agents and manages workflows
- **CRM Agent**: Integrates with HubSpot, Attio, and Salesforce
- **Email Intelligence Agent**: Analyzes emails from Gmail and Outlook
- **Research Agent**: Enriches contact data from web sources
- **Message Synthesis Agent**: Generates personalized outreach messages

### 📊 CRM Integration
- Connect to multiple CRMs simultaneously
- Automatic contact syncing and updates
- Unified contact view across all CRMs
- Smart data enrichment

### 📧 Intelligent Inbox
- AI-powered email classification and prioritization
- Automatic opportunity detection
- Sentiment analysis and intent recognition
- Smart filtering and categorization

### ✍️ Message Generation
- Personalized outreach email creation
- Follow-up message drafting
- Tone and style customization
- Context-aware content generation

### 🎯 Visual Agent Orchestration
- Real-time agent activity monitoring
- Interactive workflow management
- Task execution tracking
- Performance analytics

## Architecture

```
InsightBot/
├── backend/              # FastAPI backend with LangGraph agents
│   ├── app/
│   │   ├── agents/       # Multi-agent system
│   │   ├── integrations/ # CRM & Email integrations
│   │   ├── api/          # REST API routes
│   │   ├── models/       # Database models
│   │   └── main.py       # FastAPI application
│   └── requirements.txt
├── frontend/             # React frontend with Vite
│   ├── src/
│   │   ├── components/   # React components
│   │   └── App.jsx       # Main application
│   └── package.json
├── docker-compose.yml    # Docker orchestration
└── README.md
```

## Technology Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **LangGraph**: Agent orchestration and workflow management
- **LangChain**: LLM integration framework
- **OpenAI & Anthropic**: Dual LLM support with fallback
- **PostgreSQL**: Relational database
- **Redis**: Caching and task queue
- **SQLAlchemy**: ORM for database operations

### Frontend
- **React 18**: Modern UI library
- **Vite**: Fast build tool
- **TailwindCSS**: Utility-first CSS framework
- **Axios**: HTTP client for API calls

### CRM Integrations
- HubSpot API
- Attio API
- Salesforce API (coming soon)

### Email Integrations
- Gmail API (OAuth2)
- Microsoft Graph API for Outlook

## Getting Started

### Prerequisites

- Docker and Docker Compose
- OpenAI API Key
- Anthropic API Key
- CRM API credentials (HubSpot, Attio, or Salesforce)
- Email OAuth credentials (Gmail and/or Outlook)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/InsightBot.git
cd InsightBot
```

2. **Set up environment variables**
```bash
# Copy the example environment file
cp backend/.env.example backend/.env

# Edit the .env file with your credentials
nano backend/.env
```

Required environment variables:
```env
# LLM API Keys
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# CRM Credentials
HUBSPOT_API_KEY=your_hubspot_api_key
ATTIO_API_KEY=your_attio_api_key

# Email OAuth (optional for development)
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
OUTLOOK_CLIENT_ID=your_outlook_client_id
OUTLOOK_CLIENT_SECRET=your_outlook_client_secret
```

3. **Start the application**
```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Local Development (Without Docker)

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Usage Guide

### 1. Dashboard
The main dashboard provides an overview of:
- Total contacts and recent additions
- Processed emails and opportunities
- Agent status and recent activity
- Quick action buttons

### 2. Agent Orchestrator
Submit natural language requests like:
- "Get the latest 10 contacts from HubSpot"
- "Scan my inbox and find high-priority emails"
- "Generate an outreach message for John Doe at Acme Corp"
- "Enrich contact data for jane@example.com"

The orchestrator will automatically coordinate the appropriate agents to fulfill your request.

### 3. CRM Contacts
- View all contacts from connected CRMs
- Filter by CRM source
- Search contacts by email
- Sync CRM data manually
- Enrich contact information
- Generate personalized messages

### 4. Intelligent Inbox
- Connect Gmail or Outlook
- View AI-analyzed emails with priority scores
- Filter by priority level
- See opportunity scores for each email
- Quick actions: reply, archive, mark as read

### 5. Message Composer
- Select message type (outreach or follow-up)
- Enter contact information
- Choose tone (professional, casual, friendly, formal)
- Add context or value proposition
- Generate AI-powered personalized messages
- Copy and customize the generated content

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation powered by Swagger UI.

### Key Endpoints

#### Agents
- `POST /api/agents/orchestrate` - Main orchestration endpoint
- `POST /api/agents/crm` - Run CRM agent tasks
- `POST /api/agents/email` - Run email agent tasks
- `POST /api/agents/research` - Run research agent tasks
- `POST /api/agents/message` - Run message agent tasks

#### CRM
- `GET /api/crm/contacts` - Get contacts from CRM
- `POST /api/crm/contacts/search` - Search for contact by email
- `POST /api/crm/sync` - Sync CRM data

#### Email
- `POST /api/email/fetch` - Fetch emails from provider
- `POST /api/email/send` - Send email via provider

#### Messages
- `POST /api/messages/generate/outreach` - Generate outreach message
- `POST /api/messages/generate/followup` - Generate follow-up message
- `POST /api/messages/draft/response` - Draft email response
- `POST /api/messages/actions/suggest` - Suggest next actions

## Configuration

### LLM Provider Settings

By default, InsightBot uses OpenAI as the primary LLM with Anthropic as fallback. You can change this in `backend/app/core/config.py`:

```python
DEFAULT_LLM_PROVIDER = "openai"  # or "anthropic"
FALLBACK_LLM_PROVIDER = "anthropic"  # or "openai"
```

### Adding New CRM Integrations

1. Create a new client in `backend/app/integrations/crm/`
2. Implement the standard methods: `get_recent_contacts()`, `get_contact_by_email()`, `sync_all_contacts()`
3. Add the client to the CRM Agent in `backend/app/agents/crm_agent.py`
4. Update the CRM enum in `backend/app/models/models.py`

### Adding New Email Providers

1. Create a new client in `backend/app/integrations/email/`
2. Implement: `get_recent_emails()`, `send_email()`, `mark_as_read()`
3. Add the client to the Email Agent
4. Update the frontend provider selection

## Deployment

### Production Deployment Checklist

- [ ] Set strong `SECRET_KEY` in environment variables
- [ ] Use production-grade PostgreSQL instance
- [ ] Configure Redis for production
- [ ] Set up proper OAuth callback URLs
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS for production domains
- [ ] Set up monitoring and logging
- [ ] Configure backup strategies
- [ ] Review and limit API rate limits
- [ ] Secure sensitive environment variables

### Docker Production

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

## Security Considerations

- All API keys are stored in environment variables
- OAuth tokens are encrypted in the database
- CORS is configured to prevent unauthorized access
- SQL injection protection via SQLAlchemy ORM
- Input validation on all endpoints
- Rate limiting on API endpoints (recommended)

## Troubleshooting

### Backend won't start
- Check that PostgreSQL is running: `docker-compose ps`
- Verify environment variables in `.env`
- Check logs: `docker-compose logs backend`

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS configuration in `backend/app/main.py`
- Verify proxy settings in `frontend/vite.config.js`

### CRM sync fails
- Verify API credentials in `.env`
- Check API rate limits for your CRM provider
- Review logs for specific error messages

### Email integration not working
- OAuth setup is required for Gmail and Outlook
- Follow provider documentation for OAuth app setup
- Ensure redirect URIs are correctly configured

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Roadmap

- [ ] Salesforce integration
- [ ] Advanced workflow builder UI
- [ ] Custom agent creation interface
- [ ] Zapier/Make.com integration
- [ ] Mobile application
- [ ] Advanced analytics dashboard
- [ ] A/B testing for messages
- [ ] Calendar integration
- [ ] Slack/Teams notifications
- [ ] Export/import functionality

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph) for agent orchestration
- Powered by [FastAPI](https://fastapi.tiangolo.com/) and [React](https://react.dev/)
- UI components styled with [TailwindCSS](https://tailwindcss.com/)

## Support

For support, please open an issue on GitHub or contact the development team.

---

**Made with ❤️ by the InsightBot Team**
