# Colombo & Hurd Intake Frontend

React frontend for the Colombo & Hurd Law intake agent chat interface.

## Features

- Real-time WebSocket chat interface
- Modern, professional UI design
- Responsive design for mobile and desktop
- Auto-reconnection on connection loss
- Message history and session management

## Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Create `.env` file (optional, defaults to localhost):
```env
REACT_APP_WS_URL=ws://localhost:8000/api/ws/chat
```

3. Start the development server:
```bash
npm start
```

The app will open at `http://localhost:3000`

## Build for Production

```bash
npm run build
```

This creates an optimized production build in the `build` folder.

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── ChatInterface.tsx    # Main chat component
│   │   ├── ChatInterface.css
│   │   ├── ChatMessage.tsx       # Individual message component
│   │   └── ChatMessage.css
│   ├── hooks/
│   │   └── useWebSocket.ts       # WebSocket connection hook
│   ├── types/
│   │   └── index.ts              # TypeScript type definitions
│   ├── App.tsx
│   ├── App.css
│   ├── index.tsx
│   └── index.css
├── package.json
└── tsconfig.json
```

## Usage

The chat interface automatically connects to the backend WebSocket server when the component mounts. Users can:

1. Start a conversation - the assistant will greet them
2. Type messages and press Enter to send
3. View conversation history
4. See connection status in the header

## Integration with Backend

The frontend connects to the backend WebSocket endpoint at `/api/ws/chat`. Make sure the backend is running and accessible at the configured URL.


