# 🏫 CampusNavigator: AI College Assistant Agent (NNRG)

**CampusNavigator** is an advanced, autonomous AI-powered assistant built specifically for the **Nalla Narasimha Reddy Group of Institutions (NNRG)** campus. Built as part of the **GENAI Internship - Milestone 2**, this application features a premium, responsive glassmorphic dark-theme dashboard that manages complex student requests, orchestrates external tools, maintains session context, and integrates live web crawling.

---

## 🚀 Key Capabilities

### 1. Multi-Step Task Planning & Execution
- **Task Decomposition**: When a student asks a complex query (e.g., combining exam lookups, canteen menu checks, and study plans), the agent planner decomposes the request into sequential sub-tasks.
- **Visual Log**: The agent displays a live status widget in the sidebar panel (`Idle`, `Planning`, `Executing`) to show exactly what phase the planner is in.

### 2. Tool & API Integration
- **Joke API Tool**: Dynamic integration with the external [JokeAPI](https://v2.jokeapi.dev/) to fetch programming jokes for students taking study breaks.
- **CS Trivia Tool**: Connects to the [Open Trivia DB](https://opentdb.com/) to retrieve live computer science trivia questions.
- **Local DB Fallbacks**: If the external APIs are rate-limited or offline, the agent falls back seamlessly to localized databases, ensuring zero downtime.

### 3. Context Memory & Adaptive Decisions
- **Session Profile Memory**: Remembers student names, enrolled courses, interests, dietary preferences, and budgets across a session.
- **Personalized Logic**: 
  - If you ask about canteen options, the agent checks your dietary preference and alerts you if a selected item exceeds your budget.
  - If you ask about midterm schedules, it retrieves the calendar specific to your enrolled courses (CSE, ECE, DS, AIML, etc.).
- **Real-Time Sidebar Widget**: The sidebar displays active memory values in real-time, which you can also manually override using the profile editor form.

### 4. Live Web Crawler Tool
- **On-Demand Crawling**: If you provide a URL (e.g., `https://nnrg.edu.in/`), the agent will dynamically fetch the page HTML, strip script/style tags, extract the raw page text, and use it as context to answer specific questions about the site.

### 5. Domain Safety Guardrails
- **Guardrails**: Strictly filters off-domain requests (e.g. recipes, general coding, politics) to protect the NNRG assistant domain context.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Flask, Flask-CORS, Requests, Python-dotenv
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism dark theme, independent scroll panes, sliding hover animations), JavaScript (marked parser, memory synchronizers, status monitors)
- **AI Core**: Google Gemini API (`gemini-2.5-flash`) with local keyword/similarity Q&A fallback search engines

---

## 📂 Project Structure

```text
├── knowledge_base/
│   └── questions_answers.json   # Local search fallback QA database (116+ entries)
├── public/                      # Static client assets
│   ├── index.html               # Glassmorphic agent dashboard interface
│   ├── style.css                # Style sheets (Dark mode, keyframe animations)
│   └── app.js                   # Client controller (DOM bindings, history manager)
├── app.py                       # Python Flask server (agent planner & memory manager)
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables configuration
└── README.md                    # Project documentation
```

---

## 💻 Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/vujjiniramya7-byte/nnrg-college-assistant.git
cd nnrg-college-assistant
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your Google Gemini API Key:
```env
PORT=3000
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run the Server
```bash
python app.py
```
Open your browser and navigate to **[http://127.0.0.1:3000](http://127.0.0.1:3000)**.

---

## 🛡️ Author & Licensing
Designed and Built by **Ramya** | Developed for **GENAI Internship - Milestone 2**
