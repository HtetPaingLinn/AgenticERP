# Command Cockpit - AI Chat Interface

## 🚀 Overview

The Command Cockpit is the main AI chat interface for Agentic ERP, providing users with an intuitive way to interact with AI agents for business insights and operations.

## ✨ Features

### **Modern Chat Interface**
- 💬 Real-time messaging with AI agents
- 🎨 Beautiful, responsive design
- 📱 Mobile-friendly interface
- ⚡ Auto-scrolling message list
- 🔄 Loading indicators and animations

### **AI Integration**
- 🤖 Connected to LeadAgent via FastAPI
- 📊 Confidence scores and metadata display
- 🛠️ Tool usage tracking
- ⏱️ Response time monitoring
- 💡 Smart suggestions for follow-up questions

### **User Experience**
- 🎯 Quick suggestion buttons
- ⌨️ Keyboard shortcuts (Enter to send, Shift+Enter for new line)
- 🧹 Clear chat functionality
- 📈 Real-time status indicators
- 🎨 Gradient AI avatar

## 🏗️ Architecture

```
Command Cockpit
├── ChatMessage Component     # Individual message display
├── ChatInput Component       # Message input with auto-resize
├── ChatSuggestions Component # Quick action buttons
├── ChatLoading Component     # Loading animation
└── Main Page                 # Orchestrates all components
```

## 🎨 Components

### **ChatMessage**
- Displays user and AI messages
- Shows metadata (agent, confidence, tools used)
- Responsive design with proper spacing
- Color-coded by message type

### **ChatInput**
- Auto-resizing textarea
- Keyboard shortcuts
- Send button with loading state
- Input validation

### **ChatSuggestions**
- Dynamic suggestion buttons
- Click to auto-fill input
- Configurable max visible count
- Responsive layout

### **ChatLoading**
- Animated typing indicator
- Consistent with message design
- Smooth animations

## 🔗 API Integration

### **Endpoints Used**
- `POST /api/ai/chat` - Send messages to AI
- `GET /api/ai/status` - Check AI system status

### **Message Flow**
1. User types message
2. Message sent to Next.js API route
3. API route proxies to FastAPI
4. AI processes with RAG pipeline
5. Response displayed with metadata

## 🎯 Usage Examples

### **Revenue Queries**
```
User: "What is our revenue this quarter?"
AI: "Revenue last quarter is $120,000 with strong growth in enterprise sales."
Confidence: 89.4%
Tools: database_query_revenue, vector_search
```

### **Inventory Management**
```
User: "Show me inventory levels"
AI: "Current inventory: 150 items in stock, 12 items below reorder level."
Suggestions: "Show items below reorder level", "Generate purchase orders"
```

## 🚀 Getting Started

1. **Start the servers:**
   ```bash
   # FastAPI backend
   cd apps/ai-core && python server.py
   
   # Next.js frontend
   cd apps/web && npm run dev
   ```

2. **Visit the Command Cockpit:**
   ```
   http://localhost:3000/command-cockpit
   ```

3. **Try sample queries:**
   - "What is our revenue this quarter?"
   - "Show me inventory levels"
   - "How many outstanding invoices?"
   - "Tell me about our customers"

## 🎨 Styling

- **Design System**: Tailwind CSS
- **Color Palette**: Blue primary, gray neutrals
- **Typography**: System fonts with proper hierarchy
- **Animations**: Smooth transitions and loading states
- **Responsive**: Mobile-first design approach

## 🔮 Future Enhancements

- 🌊 **Streaming Responses**: Real-time message streaming
- 📎 **File Attachments**: Upload documents for analysis
- 🔍 **Search History**: Search through chat history
- 👥 **Multi-Agent**: Switch between different AI agents
- 📊 **Analytics Dashboard**: Chat usage and insights
- 🎙️ **Voice Input**: Speech-to-text integration
- 🌙 **Dark Mode**: Theme switching
- 💾 **Export Chat**: Save conversations

## 🧪 Testing

Visit the test page to verify integration:
```
http://localhost:3000/test-api
```

The Command Cockpit is now ready for production use with full AI integration!
