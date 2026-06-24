// Generate a unique session ID for this user session
const sessionId = 'session_' + Math.random().toString(36).substring(2, 15);

// Configure marked options for safe markdown rendering
if (window.marked) {
    marked.setOptions({
        gfm: true,
        breaks: true,
        headerIds: false,
        mangle: false
    });
}

// Initial page setup on content load
document.addEventListener('DOMContentLoaded', () => {
    // Populate form fields with placeholder values from memory panel
    syncFormInputsFromIndicators();
});

// ============================================================================
// STATE AND CONFIGS
// ============================================================================
let isAwaitingResponse = false;
const searchHistory = [];

function renderSearchHistory() {
    const section = document.getElementById('history-section');
    const list = document.getElementById('history-list');
    if (!section || !list) return;
    
    list.innerHTML = '';
    
    if (searchHistory.length === 0) {
        section.style.display = 'none';
        return;
    }
    
    section.style.display = 'block';
    
    // Render in reverse order so newest is at the top
    for (let i = searchHistory.length - 1; i >= 0; i--) {
        const q = searchHistory[i];
        const btn = document.createElement('button');
        btn.className = 'history-item-btn';
        btn.innerText = q;
        btn.title = q;
        btn.onclick = () => askPreset(q);
        list.appendChild(btn);
    }
}

// ============================================================================
// CHAT OPERATIONS
// ============================================================================
async function handleSendMessage(event) {
    if (event) event.preventDefault();
    
    const chatInput = document.getElementById('chat-input');
    const query = chatInput.value.trim();
    
    if (!query || isAwaitingResponse) return;
    
    chatInput.value = '';
    appendUserMessage(query);
    
    await executeQuery(query);
}

async function executeQuery(query) {
    // Log queries in search history
    if (query && !query.startsWith("Set my preferences:") && !query.startsWith("Updating my student profile")) {
        const idx = searchHistory.indexOf(query);
        if (idx !== -1) {
            searchHistory.splice(idx, 1);
        }
        searchHistory.push(query);
        if (searchHistory.length > 8) {
            searchHistory.shift();
        }
        renderSearchHistory();
    }

    isAwaitingResponse = true;
    updateStatus('planning', 'Planning Step Sequence...');
    
    const chatFeed = document.getElementById('chat-feed');
    
    // Create assistant message container for typing indicator and response
    const assistantMsgDiv = document.createElement('div');
    assistantMsgDiv.className = 'message assistant-message';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = '<i class="fa-solid fa-robot"></i>';
    assistantMsgDiv.appendChild(avatar);
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    // Insert typing indicator
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'typing-indicator';
    typingIndicator.innerHTML = `
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
        <span class="typing-dot"></span>
    `;
    bubble.appendChild(typingIndicator);
    assistantMsgDiv.appendChild(bubble);
    chatFeed.appendChild(assistantMsgDiv);
    scrollToBottom();
    
    try {
        // Mock a brief thinking delay for execution effect
        await new Promise(resolve => setTimeout(resolve, 600));
        updateStatus('executing', 'Executing Steps...');
        
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: query,
                sessionId: sessionId
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP Error: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        bubble.innerHTML = '';
        
        // 1. Render multi-step plan if steps are returned (disabled by user request)
        // if (data.steps && data.steps.length > 0) {
        //     const planCard = renderPlanningSteps(data.steps);
        //     bubble.appendChild(planCard);
        // }
        
        // 2. Render response text
        const textContainer = document.createElement('div');
        textContainer.className = 'response-text';
        
        if (window.marked) {
            textContainer.innerHTML = marked.parse(data.response);
        } else {
            textContainer.innerText = data.response;
        }
        bubble.appendChild(textContainer);
        
        // 3. Update memory sidebar panel
        if (data.memory) {
            updateMemoryPanel(data.memory);
        }
        
    } catch (error) {
        console.error('API Error:', error);
        bubble.innerHTML = '';
        
        // Error card
        const errDiv = document.createElement('p');
        errDiv.style.color = '#ef4444';
        errDiv.innerHTML = '<i class="fa-solid fa-circle-exclamation"></i> Network communication error. Reconnecting to local campus databases...';
        bubble.appendChild(errDiv);
        
        const localReply = "I'm currently unable to retrieve details through the AI server. Please check your network connection or contact administration office directly.";
        const textContainer = document.createElement('div');
        textContainer.className = 'response-text';
        textContainer.innerText = localReply;
        bubble.appendChild(textContainer);
    } finally {
        isAwaitingResponse = false;
        updateStatus('online', 'Agent: Idle');
        scrollToBottom();
    }
}

// ============================================================================
// UI RENDERING UTILITIES
// ============================================================================
function appendUserMessage(text) {
    const chatFeed = document.getElementById('chat-feed');
    
    const userMsgDiv = document.createElement('div');
    userMsgDiv.className = 'message user-message';
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = '<i class="fa-solid fa-user"></i>';
    userMsgDiv.appendChild(avatar);
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerText = text;
    userMsgDiv.appendChild(bubble);
    
    chatFeed.appendChild(userMsgDiv);
    scrollToBottom();
}

function renderPlanningSteps(steps) {
    const container = document.createElement('div');
    container.className = 'plan-container';
    
    const header = document.createElement('div');
    header.className = 'plan-header';
    header.innerHTML = `
        <span><i class="fa-solid fa-list-check"></i> Agent Execution Log</span>
        <span style="font-size: 10px; opacity: 0.8;">${steps.length} Steps Planned</span>
    `;
    container.appendChild(header);
    
    const stepsList = document.createElement('div');
    stepsList.className = 'plan-steps';
    
    steps.forEach((step, idx) => {
        const stepDiv = document.createElement('div');
        stepDiv.className = 'plan-step';
        
        let iconHtml = '';
        if (step.status === 'done') {
            iconHtml = '<i class="fa-solid fa-circle-check"></i>';
        } else if (step.status === 'executing') {
            iconHtml = '<i class="fa-solid fa-circle-notch"></i>';
        } else {
            iconHtml = '<i class="fa-solid fa-triangle-exclamation"></i>';
        }
        
        stepDiv.innerHTML = `
            <div class="plan-step-icon ${step.status}">${iconHtml}</div>
            <div class="plan-step-content">
                <span class="plan-step-title">Step ${idx + 1}: ${step.name}</span>
                <span class="plan-step-desc">${step.detail}</span>
            </div>
        `;
        stepsList.appendChild(stepDiv);
    });
    
    container.appendChild(stepsList);
    return container;
}

function updateMemoryPanel(memory) {
    // Update Indicators
    const nameEl = document.getElementById('mem-name');
    const coursesEl = document.getElementById('mem-courses');
    const interestsEl = document.getElementById('mem-interests');
    const dietEl = document.getElementById('mem-diet');
    const budgetEl = document.getElementById('mem-budget');
    
    if (nameEl) nameEl.innerText = memory.student_name || 'Student';
    
    if (coursesEl) {
        coursesEl.innerText = (memory.enrolled_courses && memory.enrolled_courses.length > 0) 
            ? memory.enrolled_courses.join(', ') 
            : 'None';
    }
    
    if (interestsEl) {
        interestsEl.innerText = (memory.interests && memory.interests.length > 0) 
            ? memory.interests.join(', ') 
            : 'None';
    }
    
    if (dietEl) {
        dietEl.innerText = memory.dietary_preference 
            ? (memory.dietary_preference === 'veg' ? 'Vegetarian' : 'Non-Veg') 
            : 'None';
    }
    
    if (budgetEl) {
        budgetEl.innerText = memory.budget ? `Rs. ${memory.budget}` : 'None';
    }
    
    syncFormInputsFromIndicators();
}

function syncFormInputsFromIndicators() {
    const nameVal = document.getElementById('mem-name').innerText;
    const coursesVal = document.getElementById('mem-courses').innerText;
    const interestsVal = document.getElementById('mem-interests').innerText;
    const dietVal = document.getElementById('mem-diet').innerText;
    const budgetVal = document.getElementById('mem-budget').innerText;
    
    if (nameVal !== 'Student') document.getElementById('input-name').value = nameVal;
    if (coursesVal !== 'None') document.getElementById('input-courses').value = coursesVal;
    if (interestsVal !== 'None') document.getElementById('input-interests').value = interestsVal;
    
    if (dietVal !== 'None') {
        document.getElementById('input-diet').value = dietVal === 'Vegetarian' ? 'veg' : 'non-veg';
    }
    if (budgetVal !== 'None') {
        document.getElementById('input-budget').value = parseInt(budgetVal.replace('Rs. ', ''));
    }
}

// Update the system status display on the bottom sidebar
function updateStatus(state, label) {
    const dot = document.getElementById('status-dot');
    const statusText = document.getElementById('system-status');
    
    if (!dot || !statusText) return;
    
    dot.className = 'status-dot';
    statusText.innerText = label;
    
    if (state === 'online') {
        dot.classList.add('online');
    } else if (state === 'planning') {
        dot.classList.add('planning');
    } else if (state === 'executing') {
        dot.classList.add('executing');
    }
}

function scrollToBottom() {
    const chatFeed = document.getElementById('chat-feed');
    chatFeed.scrollTop = chatFeed.scrollHeight;
}

// ============================================================================
// INTERACTIVE COMMANDS
// ============================================================================
function askPreset(text) {
    if (isAwaitingResponse) return;
    appendUserMessage(text);
    executeQuery(text);
}

async function manualUpdateMemory(event) {
    event.preventDefault();
    
    const name = document.getElementById('input-name').value.trim();
    const courses = document.getElementById('input-courses').value.trim();
    const interests = document.getElementById('input-interests').value.trim();
    const diet = document.getElementById('input-diet').value;
    const budget = document.getElementById('input-budget').value.trim();
    
    let simulatedQuery = "Set my preferences: ";
    const parts = [];
    if (name) parts.push(`my name is ${name}`);
    if (courses) parts.push(`my course is ${courses}`);
    if (interests) parts.push(`my interests are ${interests}`);
    if (diet) parts.push(`my dietary preference is ${diet}`);
    if (budget) parts.push(`my budget is Rs. ${budget}`);
    
    if (parts.length === 0) return;
    
    simulatedQuery += parts.join(', ') + '.';
    
    // Close the details panel
    const details = document.querySelector('.memory-editor');
    if (details) details.removeAttribute('open');
    
    appendUserMessage("Updating my student profile preferences...");
    executeQuery(simulatedQuery);
}

async function clearChat() {
    if (isAwaitingResponse) return;
    
    try {
        await fetch('/api/clear', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ sessionId: sessionId })
        });
    } catch (e) {
        console.error('Failed to clear session on backend', e);
    }
    
    // Reset Chat Feed
    const chatFeed = document.getElementById('chat-feed');
    chatFeed.innerHTML = `
        <div class="message assistant-message welcome-msg">
            <div class="message-avatar">
                <i class="fa-solid fa-robot"></i>
            </div>
            <div class="message-bubble">
                <p>Welcome to NNRG Campus! 🎓 I am <strong>CampusNavigator</strong>, your autonomous agent.</p>
                <p>Chat cleared successfully. My session memory has been reset. What complex planning task can I perform for you now?</p>
            </div>
        </div>
    `;
    
    // Clear search history array
    searchHistory.length = 0;
    renderSearchHistory();
    
    // Reset Memory Display UI
    document.getElementById('mem-name').innerText = 'Student';
    document.getElementById('mem-courses').innerText = 'None';
    document.getElementById('mem-interests').innerText = 'None';
    document.getElementById('mem-diet').innerText = 'None';
    document.getElementById('mem-budget').innerText = 'None';
    
    // Reset Edit Form
    document.getElementById('mem-form').reset();
    
    updateStatus('online', 'Agent: Idle');
}

// ============================================================================
// THEME SWITCHING (DARK/LIGHT)
// ============================================================================
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const toggleIcon = document.querySelector('.theme-toggle i');
    
    if (currentTheme === 'light') {
        document.documentElement.removeAttribute('data-theme');
        toggleIcon.className = 'fa-solid fa-moon';
    } else {
        document.documentElement.setAttribute('data-theme', 'light');
        toggleIcon.className = 'fa-solid fa-sun';
    }
}
