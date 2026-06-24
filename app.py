import os
import json
import re
from pathlib import Path
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='public', static_url_path='')
CORS(app)

# ============================================================================
# KNOWLEDGE BASE LOADERS & DATA
# ============================================================================
KB_PATH = Path(__file__).parent / 'knowledge_base'
KNOWLEDGE_BASE_QA = []

def load_knowledge_base():
    global KNOWLEDGE_BASE_QA
    try:
        qa_file = KB_PATH / 'questions_answers.json'
        if qa_file.exists():
            with open(qa_file, 'r', encoding='utf-8') as f:
                KNOWLEDGE_BASE_QA = json.load(f)
                print(f"* Loaded {len(KNOWLEDGE_BASE_QA)} Q&A pairs from questions_answers.json")
    except Exception as e:
        print(f"Error loading questions_answers.json: {e}")

# Extended structured NNRG Database for planning and local searches
NNRG_DATA = {
    "collegeName": "Nalla Narasimha Reddy Education Society's Group of Institutions (NNRG)",
    "established": "2009",
    "location": "Korremula X Road, Via Narapally, Chowdariguda (Vill), Ghatkesar (Mandal), Medchal (Dist), Hyderabad - 500088, Warangal Highway",
    "timings": "9:15 AM to 4:00 PM (Monday to Saturday). Library is open from 8:30 AM to 5:00 PM.",
    "about": "Nalla Narasimha Reddy Education Society (NNRG) is an Integrated Contiguous Campus established in 2009 in Hyderabad. It houses engineering, pharmacy, and management sciences under one campus.",
    "accreditations": "Accredited by NAAC with A+ Grade, NBA Accredited (CSE, ECE, ME), UGC 2(f) recognized, ISO 9001:2015 certified.",
    
    "canteen": {
        "description": "Multi-Cuisine campus cafeteria with high standards of hygiene.",
        "menu": {
            "breakfast": [
                {"name": "Idli", "price": 30},
                {"name": "Dosa", "price": 40},
                {"name": "Puri", "price": 40},
                {"name": "Vada", "price": 35},
                {"name": "Tea", "price": 12},
                {"name": "Coffee", "price": 15}
            ],
            "lunch": [
                {"name": "Veg Meals", "price": 90},
                {"name": "Chicken Biryani", "price": 120},
                {"name": "Egg Biryani", "price": 100},
                {"name": "Fried Rice", "price": 50}
            ],
            "snacks": [
                {"name": "Samosa", "price": 15},
                {"name": "Veg Puff", "price": 25},
                {"name": "Cool Drinks", "price": 20},
                {"name": "Ice Cream", "price": 30}
            ]
        }
    },
    
    "transport": {
        "routesCount": 12,
        "fee": "Rs. 20,000 to Rs. 30,000 per academic year, depending on pick-up station distance.",
        "routes": [
            {
                "route": 1,
                "driver": "Narendra Kumar",
                "phone": "93909 43533",
                "bus": "AP 29W 2296",
                "start": "Miyapur (7:10 AM)",
                "stops": ["Miyapur", "JNTU", "KPHB", "Kukatpally", "Moosapet", "Balanagar", "Paradise", "Tarnaka", "Habsiguda", "Peerzadiguda", "NNRG Campus (8:45 AM)"]
            },
            {
                "route": 2,
                "driver": "G Yadagiri",
                "phone": "93986 78241",
                "bus": "AP 29V 2910",
                "start": "Moosapet Flyover (7:20 AM)",
                "stops": ["Moosapet Flyover", "Erragadda", "SR Nagar", "Mytrivanam", "Yosufguda", "Tarnaka", "Peerzadiguda", "NNRG Campus (8:45 AM)"]
            },
            {
                "route": 3,
                "driver": "V Tirupathi",
                "phone": "99490 39544",
                "bus": "TS 08UE 2604",
                "start": "Musheerabad (7:30 AM)",
                "stops": ["Musheerabad", "Seethaphal Mandi", "Warasiguda", "Amberpet", "Ramanthapur", "Uppal Ring Road", "NNRG Campus (8:45 AM)"]
            },
            {
                "route": 4,
                "driver": "Ravi",
                "phone": "99088 04917",
                "bus": "TS 08UE 2605",
                "start": "Mehdipatnam (7:20 AM)",
                "stops": ["Mehdipatnam", "Masabtank", "NTR Stadium", "Himayat Nagar", "Amberpet", "Ramanthapur", "NNRG Campus (8:45 AM)"]
            },
            {
                "route": 8,
                "driver": "Naresh",
                "phone": "86867 47628",
                "bus": "AP 29V 2865",
                "start": "Nagaram X Road (7:35 AM)",
                "stops": ["Nagaram X Road", "ECIL X Road", "Mallapur", "Habsiguda NGRI", "Medipalli", "NNRG Campus (8:45 AM)"]
            }
        ]
    },
    
    "departments": {
        "cse": {"name": "Computer Science & Engineering", "hod": "Dr. K. Rameshwaraiah", "email": "hod.cse@nnrg.edu.in", "intake": 360},
        "ds": {"name": "Data Science", "hod": "Mrs. V. Indrani", "email": "hod.ds@nnrg.edu.in", "intake": 60},
        "aiml": {"name": "Artificial Intelligence & Machine Learning", "hod": "Dr. G. Sravan Kumar", "email": "hod.aiml@nnrg.edu.in", "intake": 60},
        "ece": {"name": "Electronics & Communication Engineering", "hod": "Dr. Ravi Bolimera", "email": "hod.ece@nnrg.edu.in", "intake": 180},
        "civil": {"name": "Civil Engineering", "hod": "Dr. G. Subba Rao", "email": "hod.civil@nnrg.edu.in", "intake": 30},
        "mech": {"name": "Mechanical Engineering", "hod": "Dr. G. Laxmaiah", "email": "hod.mech@nnrg.edu.in", "intake": 120},
        "mba": {"name": "School of Management Sciences (MBA)", "hod": "Dr. T. Ravindra Reddy", "email": "hod.mba@nnrg.edu.in", "intake": 60}
    },
    
    "exams": {
        "midTerm": "Mid-II exams for II, III, and IV year engineering students: June 22nd to June 27th, 2026.",
        "lab": "Practical/Lab exams: June 29th to July 3rd, 2026.",
        "semester": "B.Tech Regular/Supply Semester Exams (JNTUH): July 5th, 2026 onwards."
    },
    
    "events": [
        {"name": "TECH SAMPRATHI 2026", "date": "February 15-16, 2027", "desc": "Annual National Level Tech & Cultural Fest"},
        {"name": "PARAMPARA 2026", "date": "April 10, 2026", "desc": "National Level Management Fest by School of Management Sciences"},
        {"name": "Pharmasamprathi 2026", "date": "Feb 26-27, 2026", "desc": "National-level 2-day technical symposium by School of Pharmacy"},
        {"name": "Generative AI Workshop", "date": "July 1, 2026", "desc": "One-Day Workshop on Generative AI organized by CSE Department"}
    ],
    
    "previous_papers": {
        "CSE": [
            {"subject": "Design & Analysis of Algorithms", "year": "2025", "url": "https://exams-nnrg.in/question-papers/CSE-DAA-2025.pdf"},
            {"subject": "Database Management Systems", "year": "2025", "url": "https://exams-nnrg.in/question-papers/CSE-DBMS-2025.pdf"},
            {"subject": "Compiler Design", "year": "2024", "url": "https://exams-nnrg.in/question-papers/CSE-CD-2024.pdf"},
            {"subject": "Web Technologies", "year": "2024", "url": "https://exams-nnrg.in/question-papers/CSE-WT-2024.pdf"}
        ],
        "ECE": [
            {"subject": "Microprocessors & Microcontrollers", "year": "2025", "url": "https://exams-nnrg.in/question-papers/ECE-MPMC-2025.pdf"},
            {"subject": "Digital Signal Processing", "year": "2025", "url": "https://exams-nnrg.in/question-papers/ECE-DSP-2025.pdf"},
            {"subject": "VLSI Design", "year": "2024", "url": "https://exams-nnrg.in/question-papers/ECE-VLSI-2024.pdf"}
        ],
        "DS": [
            {"subject": "Data Science Tools & Methods", "year": "2025", "url": "https://exams-nnrg.in/question-papers/DS-Tools-2025.pdf"},
            {"subject": "Applied Machine Learning", "year": "2025", "url": "https://exams-nnrg.in/question-papers/DS-ML-2025.pdf"}
        ],
        "AIML": [
            {"subject": "Artificial Intelligence Foundations", "year": "2025", "url": "https://exams-nnrg.in/question-papers/AIML-AI-2025.pdf"},
            {"subject": "Deep Neural Networks", "year": "2025", "url": "https://exams-nnrg.in/question-papers/AIML-NN-2025.pdf"}
        ]
    }
}

# ============================================================================
# CONTEXT MEMORY STORE
# ============================================================================
# Dictionary to store session memory. In production, this can be backed by Redis or cookies.
session_memory = {}

def get_session_memory(session_id):
    if not session_id:
        session_id = "default_session"
    if session_id not in session_memory:
        session_memory[session_id] = {
            "enrolled_courses": [],
            "interests": [],
            "dietary_preference": None,
            "budget": None,
            "completed_tasks": [],
            "student_name": "Student"
        }
    return session_memory[session_id]

def update_memory_from_query(query, session_id):
    memory = get_session_memory(session_id)
    q_lower = query.lower()
    
    # 1. Parse Enrolled Courses
    for dept_code in NNRG_DATA["departments"].keys():
        if re.search(r'\b' + re.escape(dept_code) + r'\b', q_lower):
            code_upper = dept_code.upper()
            if code_upper in memory["enrolled_courses"]:
                memory["enrolled_courses"].remove(code_upper)
            memory["enrolled_courses"].insert(0, code_upper)
    if "computer science" in q_lower or "cse" in q_lower:
        if "CSE" in memory["enrolled_courses"]:
            memory["enrolled_courses"].remove("CSE")
        memory["enrolled_courses"].insert(0, "CSE")
            
    # 2. Parse Interests
    interests_keywords = {
        "ai": "Artificial Intelligence",
        "machine learning": "Machine Learning",
        "web": "Web Development",
        "robot": "Robotics",
        "coding": "Coding/Programming",
        "sports": "Sports/Athletics",
        "cultural": "Cultural activities",
        "placement": "Placements/Jobs"
    }
    for kw, label in interests_keywords.items():
        if kw in q_lower:
            if label not in memory["interests"]:
                memory["interests"].append(label)
                
    # 3. Parse Budget
    budget_match = re.search(r'(?:budget|money|limit|rs\.?|rupees?)\s*(?:is|of|about)?\s*(\d+)', q_lower)
    if budget_match:
        memory["budget"] = int(budget_match.group(1))
        
    # 4. Parse Dietary Preferences
    if "vegetarian" in q_lower or "pure veg" in q_lower or "only veg" in q_lower:
        memory["dietary_preference"] = "veg"
    elif "non vegetarian" in q_lower or "non veg" in q_lower or "chicken" in q_lower or "egg" in q_lower:
        memory["dietary_preference"] = "non-veg"
        
    # 5. Parse Student Name
    name_match = re.search(r'(?:my name is|i am|call me)\s*([a-zA-Z\s]{2,15})', query, re.IGNORECASE)
    if name_match:
        name = name_match.group(1).strip()
        lower_name = name.lower()
        # filter out common descriptors, prepositions, and stop phrases
        stop_phrases = ["student", "coder", "programmer", "vegetarian", "non veg", "veg", "in ", "interested", "hungry", "looking", "a ", "an "]
        if not any(phrase in lower_name for phrase in stop_phrases):
            memory["student_name"] = name.title()

def clean_html(html_str):
    # Remove script and style sections
    html_str = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', ' ', html_str, flags=re.IGNORECASE)
    html_str = re.sub(r'<style\b[^<]*(?:(?!<\/style>)<[^<]*)*<\/style>', ' ', html_str, flags=re.IGNORECASE)
    # Strip HTML tags
    text = re.sub(r'<[^>]+>', ' ', html_str)
    return ' '.join(text.split())

def tool_web_crawler(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            text = clean_html(res.text)
            return text[:4000] # Limit to 4000 chars for context window
        else:
            return f"Failed to fetch content, HTTP status code: {res.status_code}"
    except Exception as e:
        return f"Error fetching url: {e}"

# ============================================================================
# SEARCH ENGINE (LOCAL FALLBACK)
# ============================================================================
def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return ' '.join(text.split())

def search_local_qa(query):
    query_clean = clean_text(query)
    if not query_clean:
        return None
        
    query_words = set(query_clean.split())
    best_match = None
    best_score = 0
    
    for pair in KNOWLEDGE_BASE_QA:
        q_clean = clean_text(pair.get('q', ''))
        q_words = set(q_clean.split())
        
        score = 0
        # Phrase exact matching
        if query_clean in q_clean or q_clean in query_clean:
            score += 80
            
        # Overlapping words
        overlap = query_words & q_words
        score += len(overlap) * 10
        
        if score > best_score:
            best_score = score
            best_match = pair.get('a')
            
    # Return match only if threshold is met
    return best_match if best_score >= 15 else None

# ============================================================================
# AGENT TOOL BOX (EXTERNAL APIS AND LOCAL DATABASES)
# ============================================================================
def tool_joke_api():
    """Fetches a joke from JokeAPI with local fallback on failure"""
    try:
        res = requests.get("https://v2.jokeapi.dev/joke/Programming?safe-mode", timeout=4)
        if res.status_code == 200:
            data = res.json()
            if data.get("type") == "single":
                return f"😆 **Here's a study break joke for you:**\n\n{data.get('joke')}"
            else:
                return f"😆 **Here's a study break joke for you:**\n\n**{data.get('setup')}**\n\n*... {data.get('delivery')}*"
    except Exception as e:
        print(f"JokeAPI Failed: {e}")
        
    # Local fallback
    fallback_jokes = [
        "Why do programmers wear glasses? Because they can't C#.",
        "There are 10 types of people in the world: those who understand binary, and those who don't.",
        "How many programmers does it take to change a light bulb? None, that's a hardware problem.",
        "What is a programmer's favorite place to hang out? Foo Bar!"
    ]
    import random
    return f"😆 **Here's a study break joke (local fallback):**\n\n{random.choice(fallback_jokes)}"

def tool_trivia_api():
    """Fetches a Computer Science trivia question from Open Trivia DB"""
    try:
        res = requests.get("https://opentdb.com/api.php?amount=1&category=18&type=multiple", timeout=4)
        if res.status_code == 200:
            data = res.json()
            results = data.get("results", [])
            if results:
                item = results[0]
                question = item.get("question").replace("&quot;", '"').replace("&#039;", "'").replace("&amp;", "&")
                correct = item.get("correct_answer").replace("&quot;", '"').replace("&#039;", "'")
                incorrects = [i.replace("&quot;", '"').replace("&#039;", "'") for i in item.get("incorrect_answers", [])]
                
                options = incorrects + [correct]
                import random
                random.shuffle(options)
                
                options_str = "\n".join([f"* {opt}" for opt in options])
                return f"🧠 **Computer Science Trivia Question for study breaks:**\n\n**Q: {question}**\n\n**Options:**\n{options_str}\n\n*(Answer: {correct})*"
    except Exception as e:
        print(f"Trivia API Failed: {e}")
        
    return "🧠 **Study Break Trivia (Local Fallback):**\n\n**Q: What does CPU stand for?**\n* Central Processing Unit (Correct)\n* Computer Processing Unit\n* Core Program Utility"

def tool_canteen_lookup(food_query, budget=None, diet=None):
    """Searches canteen menu filtering by budget and diet preferences"""
    all_items = []
    menu = NNRG_DATA["canteen"]["menu"]
    for category, items in menu.items():
        for item in items:
            item_diet = "non-veg" if any(x in item["name"].lower() for x in ["chicken", "egg"]) else "veg"
            all_items.append({
                "name": item["name"],
                "price": item["price"],
                "category": category,
                "diet": item_diet
            })
            
    # Filter
    matches = []
    for item in all_items:
        if food_query.lower() in item["name"].lower():
            matches.append(item)
            
    # If no specific match, list items within budget/diet
    if not matches and (budget or diet):
        matches = [i for i in all_items if 
                   (not budget or i["price"] <= budget) and 
                   (not diet or i["diet"] == diet)]
                   
    return matches

def tool_transport_lookup(query):
    """Looks up NNRG Bus Route details by route number or stop name"""
    routes = NNRG_DATA["transport"]["routes"]
    
    # Try finding explicit route number
    num_match = re.search(r'\b(?:route|bus)\s*(\d+)\b', query.lower())
    if num_match:
        route_num = int(num_match.group(1))
        for r in routes:
            if r["route"] == route_num:
                return [r]
                
    # Search by stop name
    matches = []
    for r in routes:
        for stop in r["stops"]:
            if clean_text(stop) in clean_text(query):
                if r not in matches:
                    matches.append(r)
                    
    return matches

# ============================================================================
# MULTI-STEP TASK PLANNING & EXECUTION ENGINE
# ============================================================================
def plan_and_execute_task(query, session_id):
    """Decomposes a user query, executes steps, gathers results, and checks constraints"""
    memory = get_session_memory(session_id)
    q_lower = query.lower()
    
    steps = []
    results = {}
    
    steps.append({
        "name": "Decompose Request",
        "status": "done",
        "detail": f"Parsed query for academic, canteen, transportation, and study break constraints."
    })
    
    # 0. Check Profile Memory Task
    if any(k in q_lower for k in ["who am i", "my profile", "what is my name", "what do you know about me", "what do you remember"]):
        steps.append({
            "name": "Lookup Context Memory",
            "status": "executing",
            "detail": "Retrieving stored student preferences from session memory."
        })
        results["profile_memory"] = memory
        steps[-1]["status"] = "done"
        steps[-1]["detail"] = f"Retrieved profile details for: {memory['student_name']}."
        
    # Live Web Crawler Task (Detect URLs in query)
    url_match = re.search(r'(https?://[^\s]+)', query)
    if url_match:
        url = url_match.group(1).strip()
        steps.append({
            "name": "Live Web Crawler Tool",
            "status": "executing",
            "detail": f"Fetching HTML and parsing text from: {url}"
        })
        web_text = tool_web_crawler(url)
        if not web_text.startswith("Error") and not web_text.startswith("Failed"):
            results["web_crawler"] = {
                "url": url,
                "text": web_text
            }
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = f"Successfully crawled {len(web_text)} characters of text from website."
        else:
            steps[-1]["status"] = "failed"
            steps[-1]["detail"] = f"Web crawl failed: {web_text}"
    
    # 1. Check Canteen Task
    if any(k in q_lower for k in ["canteen", "menu", "food", "eat", "biryani", "dosa", "idli", "lunch", "breakfast"]):
        steps.append({
            "name": "Execute Canteen Lookup",
            "status": "executing",
            "detail": "Searching canteen menu and evaluating budget/dietary constraints."
        })
        
        # Extract specific food target if any
        food_query = ""
        for category, items in NNRG_DATA["canteen"]["menu"].items():
            for item in items:
                if item["name"].lower() in q_lower:
                    food_query = item["name"]
                    break
        
        diet_pref = memory.get("dietary_preference")
        budget_limit = memory.get("budget")
        
        canteen_matches = tool_canteen_lookup(food_query, budget=budget_limit, diet=diet_pref)
        results["canteen"] = canteen_matches
        
        if canteen_matches:
            # Check constraints
            details_list = []
            for item in canteen_matches[:3]:
                is_ok = True
                warnings = []
                if budget_limit and item["price"] > budget_limit:
                    is_ok = False
                    warnings.append(f"Exceeds budget Rs.{budget_limit}")
                if diet_pref and item["diet"] != diet_pref:
                    is_ok = False
                    warnings.append(f"Not {diet_pref}")
                    
                status_str = "✅ Approved" if is_ok else f"⚠️ Warning ({', '.join(warnings)})"
                details_list.append(f"{item['name']} (Rs.{item['price']}) - {status_str}")
                
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = f"Found {len(canteen_matches)} item(s): " + "; ".join(details_list)
        else:
            steps[-1]["status"] = "failed"
            steps[-1]["detail"] = "No canteen items match your current preferences or budget."
            
    # 2. Check Transport Task
    if any(k in q_lower for k in ["bus", "route", "transport", "driver", "stop", "miyapur", "uppal"]):
        steps.append({
            "name": "Lookup Transport Routes",
            "status": "executing",
            "detail": "Searching NNRG bus schedules and driver contacts."
        })
        
        route_matches = tool_transport_lookup(query)
        results["transport"] = route_matches
        
        if route_matches:
            routes_details = [f"Route {r['route']} by {r['driver']} ({r['phone']})" for r in route_matches[:2]]
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = f"Located Route: " + " & ".join(routes_details)
        else:
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = f"No specific bus route matched. NNRG has {NNRG_DATA['transport']['routesCount']} standard routes starting from Miyapur, ECIL, etc."
            
    # 3. Check Academic / Exam Task
    if any(k in q_lower for k in ["exam", "midterm", "schedule", "syllabus", "mid-term", "semester", "practical"]):
        steps.append({
            "name": "Fetch Academic Calendar",
            "status": "executing",
            "detail": "Looking up engineering midterm and semester exam dates."
        })
        
        # Filter details by enrolled course if available
        courses = memory.get("enrolled_courses", [])
        c_str = f" for {', '.join(courses)}" if courses else ""
        
        exam_details = NNRG_DATA["exams"]["midTerm"]
        if "semester" in q_lower:
            exam_details = NNRG_DATA["exams"]["semester"]
        elif "practical" in q_lower or "lab" in q_lower:
            exam_details = NNRG_DATA["exams"]["lab"]
            
        results["exams"] = exam_details
        steps[-1]["status"] = "done"
        steps[-1]["detail"] = f"Retrieved schedule{c_str}: {exam_details}"
        
    # 3b. Check Exam Preparation & Question Paper Request
    if any(k in q_lower for k in ["preparation", "prep", "plan by exam", "study plan", "previous paper", "question paper", "papers"]):
        steps.append({
            "name": "Fetch Previous Question Papers",
            "status": "executing",
            "detail": "Looking up JNTUH/NNRG previous question paper database."
        })
        
        enrolled_courses = memory.get("enrolled_courses", [])
        target_course = enrolled_courses[0].upper() if enrolled_courses else "CSE"
        
        papers_db = NNRG_DATA.get("previous_papers", {})
        course_papers = papers_db.get(target_course, papers_db.get("CSE"))
        
        steps[-1]["status"] = "done"
        steps[-1]["detail"] = f"Located {len(course_papers)} previous question papers for {target_course}."
        
        steps.append({
            "name": "Generate Exam Preparation Schedule",
            "status": "executing",
            "detail": f"Formulating day-by-day exam preparation schedule for {target_course}."
        })
        
        if target_course == "CSE":
            schedule = [
                "Day 1: Study Design & Analysis of Algorithms (Divide & Conquer, Greedy).",
                "Day 2: Practice DAA previous paper problems. Solve 2025 DBMS questions.",
                "Day 3: Review Database Management Systems (ER-Models, SQL, Normalization).",
                "Day 4: Study Compiler Design (Lexical analysis, Parsing tables).",
                "Day 5: Solve 2024 WT (HTML, JavaScript, Servlets) model papers.",
                "Day 6: Final revision and mock exam test."
            ]
        elif target_course == "ECE":
            schedule = [
                "Day 1: Review Microprocessors & Microcontrollers (8086 architecture, assembly language).",
                "Day 2: Solve 2025 MPMC JNTUH previous papers.",
                "Day 3: Study Digital Signal Processing (DFT, FFT algorithms).",
                "Day 4: Review VLSI Design (CMOS gates, Layout design rules).",
                "Day 5: Revise and solve VLSI 2024 question paper.",
                "Day 6: Final formula check and time management practice."
            ]
        else:
            schedule = [
                "Day 1: Review core subjects syllabus.",
                "Day 2: Retrieve and read topic-wise notes.",
                "Day 3: Solve previous year question papers.",
                "Day 4: Focus on high-weightage chapters and derivations.",
                "Day 5: Solve mock quizzes and review incorrect answers.",
                "Day 6: Complete a full mock test paper under exam conditions."
            ]
            
        results["exam_prep"] = {
            "course": target_course,
            "papers": course_papers,
            "schedule": schedule
        }
        
        steps[-1]["status"] = "done"
        steps[-1]["detail"] = "Preparation plan compiled successfully."
        
    # 4. Check External Tool Task (Joke/Trivia)
    if any(k in q_lower for k in ["joke", "laugh", "humor", "trivia", "quiz", "break", "stress"]):
        is_quiz = any(k in q_lower for k in ["trivia", "quiz"])
        tool_name = "CS Trivia Tool" if is_quiz else "Joke API Tool"
        
        steps.append({
            "name": f"Call External API ({tool_name})",
            "status": "executing",
            "detail": f"Fetching fresh content from external service..."
        })
        
        if is_quiz:
            trivia_res = tool_trivia_api()
            results["external_content"] = trivia_res
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Successfully retrieved Computer Science trivia."
        else:
            joke_res = tool_joke_api()
            results["external_content"] = joke_res
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Successfully retrieved programming joke."
            
    # 5. Check Faculty / HOD Directory Task
    if any(k in q_lower for k in ["hod", "head of department", "dean", "director", "chair", "faculty"]):
        steps.append({
            "name": "Query Faculty Directory",
            "status": "executing",
            "detail": "Searching institutional leadership and department chairs database."
        })
        
        dept_match = None
        dept_key = None
        
        aliases = {
            "cse": ["cse", "computer science", "computer"],
            "ece": ["ece", "electronics", "communication"],
            "ds": ["ds", "data science"],
            "aiml": ["aiml", "artificial intelligence", "machine learning"],
            "civil": ["civil", "ce"],  # ce matches civil!
            "mech": ["mech", "mechanical"],
            "mba": ["mba", "management", "business"]
        }
        
        for key, words in aliases.items():
            if any(w in q_lower for w in words):
                dept_match = NNRG_DATA["departments"][key]
                dept_key = key.upper()
                break
                
        if "vice chairman" in q_lower or "vice-chairman" in q_lower:
            results["faculty"] = {"role": "Vice Chairman", "name": "Mr. Nalla Prashanth Reddy", "email": "vicechairman@nnrg.edu.in"}
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Located Vice Chairman of NNRG."
        elif "chairman" in q_lower:
            results["faculty"] = {"role": "Chairman", "name": "Sri Nalla Narasimha Reddy", "email": "chairman@nnrg.edu.in"}
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Located Chairman of NNRG."
        elif "director" in q_lower:
            results["faculty"] = {"role": "Director", "name": "Dr. C. V. Krishna Reddy", "email": "director@nnrg.edu.in"}
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Located Director of NNRG."
        elif "dean" in q_lower:
            results["faculty"] = {"role": "Dean Academic", "name": "Dr. G. Janardhana Raju", "email": "dean.academic@nnrg.edu.in"}
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Located Dean Academic of NNRG."
        elif dept_match:
            results["faculty"] = {"role": f"HOD of {dept_key}", "name": dept_match["hod"], "email": dept_match["email"]}
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = f"Located {dept_key} Head of Department."
        else:
            results["faculty_list"] = NNRG_DATA["departments"]
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "No specific department matched. Listing all department HODs."
            
    # If no complex steps triggered, execute standard QA or fallback search
    if len(steps) == 1:
        steps.append({
            "name": "Query Local Knowledge Base",
            "status": "executing",
            "detail": "Looking up details in NNRG College Database Q&A index."
        })
        
        local_ans = search_local_qa(query)
        if local_ans:
            results["local_qa"] = local_ans
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "Match found in local database."
        else:
            steps[-1]["status"] = "done"
            steps[-1]["detail"] = "No direct exact match. Utilizing general fallback reply."
            
    # Compile Final Consolidated Answer
    response_parts = []
    
    # Greet user by name if stored
    name_greet = f"Hi {memory['student_name']}! " if memory["student_name"] != "Student" else ""
    response_parts.append(name_greet)
    
    if "local_qa" in results:
        response_parts.append(results["local_qa"])
    else:
        if "profile_memory" in results:
            m = results["profile_memory"]
            courses_str = ", ".join(m["enrolled_courses"]) if m["enrolled_courses"] else "None"
            interests_str = ", ".join(m["interests"]) if m["interests"] else "None"
            diet_str = "Vegetarian" if m["dietary_preference"] == "veg" else ("Non-Vegetarian" if m["dietary_preference"] == "non-veg" else "None")
            budget_str = f"Rs. {m['budget']}" if m["budget"] else "None"
            response_parts.append(
                f"### Stored Profile Memory Context:\n"
                f"* **Name:** {m['student_name']}\n"
                f"* **Enrolled Courses:** {courses_str}\n"
                f"* **Interests:** {interests_str}\n"
                f"* **Dietary Preference:** {diet_str}\n"
                f"* **Canteen Budget:** {budget_str}\n\n"
                f"I remember these details from our conversation and will use them to customize future responses!"
            )
        # Construct summary response from steps
        if "canteen" in results:
            items = results["canteen"]
            if items:
                response_parts.append(f"### Canteen Options:\n" + "\n".join([f"* **{item['name']}**: Rs.{item['price']} ({item['category']} category, {item['diet']})" for item in items[:4]]))
            else:
                response_parts.append("### Canteen Menu:\nI couldn't find any canteen items matching your specific parameters.")
                
        if "transport" in results:
            routes = results["transport"]
            if routes:
                response_parts.append(f"### Bus Route Details:\n" + "\n".join([f"* **Route {r['route']}** starts at {r['start']}. Driver: **{r['driver']}** (Phone: {r['phone']}, Bus No: {r['bus']}). Stops: {', '.join(r['stops'][:4])}..." for r in routes]))
            else:
                response_parts.append("### Transportation:\nFor transport details, please specify a Route Number (1-12) or location name (e.g. Miyapur, ECIL).")
                
        if "exams" in results:
            response_parts.append(f"### Academic Exam Schedule:\n{results['exams']}")
            
        if "exam_prep" in results:
            prep = results["exam_prep"]
            papers_list = "\n".join([f"* **{p['subject']} ({p['year']})**: [Download PDF Question Paper]({p['url']})" for p in prep["papers"]])
            schedule_list = "\n".join([f"* **{day.split(':', 1)[0]}**: {day.split(':', 1)[1]}" if ":" in day else f"* {day}" for day in prep["schedule"]])
            response_parts.append(
                f"### 📚 JNTUH/NNRG Exam Preparation Planner ({prep['course']})\n"
                f"I have retrieved the previous years' JNTUH question papers. Click below to view/download:\n"
                f"{papers_list}\n\n"
                f"#### 📅 6-Day Study Preparation Plan:\n"
                f"{schedule_list}\n\n"
                f"*(Tip: Update your profile in the sidebar memory editor to ECE, DS, or AIML to get customized question papers and study guides!)*"
            )
            
        if "external_content" in results:
            response_parts.append(results["external_content"])
            
        if "web_crawler" in results:
            w = results["web_crawler"]
            response_parts.append(
                f"### Live Website Contents from [{w['url']}]({w['url']}):\n"
                f"{w['text'][:800]}...\n\n"
                f"*(Note: You can ask specific questions about this page. In local fallback mode, the first 800 characters are printed above.)*"
            )
            
        if "faculty" in results:
            f = results["faculty"]
            response_parts.append(
                f"### 👤 Faculty Directory Contact:\n"
                f"* **Role/Position:** {f['role']}\n"
                f"* **Name:** {f['name']}\n"
                f"* **Official Email:** {f['email']}\n"
            )
            
        if "faculty_list" in results:
            f_list = results["faculty_list"]
            lines = []
            for code, dept in f_list.items():
                lines.append(f"* **{code.upper()} Head of Department:** {dept['hod']} ({dept['email']})")
            response_parts.append(
                f"### 👥 NNRG Department HODs Directory:\n" + "\n".join(lines)
            )
            
    # Add offdomain guardrail if no steps succeeded and nothing relevant found
    final_response = "\n\n".join(response_parts)
    
    # Enforce Offdomain Rules if completely outside NNRG domains and not a crawler/prep/faculty request
    off_domain_triggers = ["recipe", "politics", "medical advice", "diet plan", "stock prices", "bitcoin", "weather in new york"]
    is_web_crawl = "web_crawler" in results
    is_exam_prep = "exam_prep" in results
    is_faculty = "faculty" in results or "faculty_list" in results
    if (any(trigger in q_lower for trigger in off_domain_triggers) or not final_response.strip()) and not is_web_crawl and not is_exam_prep and not is_faculty:
        # Fallback to offdomain response
        final_response = "I'm sorry, but as the NNRG College Assistant, I can only help you with campus-related information like college events, faculty contacts, exam schedules, and the canteen menu. Please let me know if you have any questions about NNRG!"
        steps = [
            {"name": "Domain Classification", "status": "done", "detail": "Identified query as off-domain."},
            {"name": "Safety Guardrail Triggered", "status": "done", "detail": "Prevented general off-topic answer."}
        ]
        
    return {
        "response": final_response,
        "steps": steps,
        "memory": memory,
        "web_text": results["web_crawler"]["text"] if "web_crawler" in results else None
    }

# ============================================================================
# API FLASK ENDPOINTS
# ============================================================================
@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    message = data.get('message', '').strip()
    session_id = data.get('sessionId', 'default_session')
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
        
    # Update Session Memory based on inputs
    update_memory_from_query(message, session_id)
    memory = get_session_memory(session_id)
    
    # 1. Use the Multi-Step Planning and Execution Engine to run the task
    agent_output = plan_and_execute_task(message, session_id)
    
    # 2. Check if we should enrich via Gemini API
    api_key = os.getenv("GEMINI_API_KEY")
    # If the query is offdomain, don't hit Gemini - keep safety responses intact
    is_offdomain = "I'm sorry, but as the NNRG College Assistant" in agent_output["response"]
    
    if api_key and api_key != "your_gemini_api_key_here" and not is_offdomain:
        try:
            # We construct a system prompt reinforcing NNRG context & the agent's plan results
            system_instruction = f"""You are CampusNavigator, the dedicated AI Assistant for NNRG.
You help students with canteen prices, bus routes, exam schedules, and faculty contacts.

STUDENT PROFILE (From Memory):
- Enrolled Courses: {memory['enrolled_courses']}
- Interests: {memory['interests']}
- Dietary Preferences: {memory['dietary_preference']}
- Budget: {memory['budget']}

We have run a local execution plan for this query. Use the following structured facts in your answer:
{agent_output['response']}
"""
            # Inject live crawled content if available
            web_text = agent_output.get("web_text")
            if web_text:
                system_instruction += f"\n\nLIVE WEBSITE SCRAPED CONTENT:\n{web_text}\n"

            system_instruction += """
STRICT OPERATIONAL RULES:
1. STRICT DOMAIN ADHERENCE: You must ONLY assist with topics relevant to NNRG College. If off-topic, decline with the exact message:
"I'm sorry, but as the NNRG College Assistant, I can only help you with campus-related information like college events, faculty contacts, exam schedules, and the canteen menu. Please let me know if you have any questions about NNRG!"
2. FORMATTING: Use clean markdown, tables, and bullet points. Greet the student by name if their name is known: {memory['student_name']}.
"""
            
            payload = {
                "contents": [{"role": "user", "parts": [{"text": message}]}],
                "systemInstruction": {"parts": [{"text": system_instruction}]},
                "generationConfig": {"temperature": 0.3, "maxOutputTokens": 800}
            }
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=8)
            
            if res.status_code == 200:
                res_data = res.json()
                candidates = res_data.get("candidates", [])
                if candidates:
                    reply_text = candidates[0].get("content", {}).get("parts", [])[0].get("text", "")
                    if reply_text.strip():
                        # Successfully enriched
                        agent_output["response"] = reply_text
                        agent_output["source"] = "Gemini AI + Local Database"
                        return jsonify(agent_output)
        except Exception as e:
            print(f"Gemini API enrichment failed: {e}. Falling back to local plan execution output.")
            
    # Fallback to local plan execution output
    agent_output["source"] = "Local Database Planner"
    return jsonify(agent_output)

@app.route('/api/clear', methods=['POST'])
def clear():
    data = request.json or {}
    session_id = data.get('sessionId')
    if session_id and session_id in session_memory:
        del session_memory[session_id]
    return jsonify({"success": True})

# ============================================================================
# START SERVER
# ============================================================================
if __name__ == '__main__':
    load_knowledge_base()
    port = int(os.getenv("PORT", 3000))
    app.run(host='0.0.0.0', port=port, debug=True)
