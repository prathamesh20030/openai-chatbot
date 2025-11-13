document.addEventListener('DOMContentLoaded', () => {
  const sessionsList = document.getElementById('sessionsList');
  const chatWindow = document.getElementById('chatWindow');
  const sendBtn = document.getElementById('sendBtn');
  const messageInput = document.getElementById('messageInput');
  const newChatBtn = document.getElementById('newChatBtn');

  if (!sessionsList || !chatWindow || !sendBtn || !messageInput || !newChatBtn) {
    return;
  }

  let activeSessionId = null;

  async function loadSessions() {
    const res = await fetch('/api/sessions');
    const data = await res.json();
    sessionsList.innerHTML = '';
    data.forEach(s => {
      const a = document.createElement('a');
      a.href = '#';
      a.className = 'list-group-item list-group-item-action session-item';
      a.dataset.id = s.id;
      a.innerHTML = `${s.title} <br><small class="text-muted">${new Date(s.created_at).toLocaleString()}</small>`;
      a.addEventListener('click', () => selectSession(s.id));
      sessionsList.appendChild(a);
    });
  }

  async function selectSession(id) {
    activeSessionId = id;
    const res = await fetch('/api/history/' + id);
    const data = await res.json();
    chatWindow.innerHTML = '';
    data.forEach(m => {
      const p = document.createElement('div');
      p.className = m.role === 'user' ? 'text-end mb-2' : 'text-start mb-2';
      p.innerHTML = `<div class="p-2 rounded" style="display:inline-block; max-width:80%; background:${m.role==='user'?'#0d6efd':'#e9ecef'}; color:${m.role==='user'?'white':'black'}">${m.content}</div>`;
      chatWindow.appendChild(p);
    });
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  async function sendMessage(newChat=false) {
    const text = messageInput.value.trim();
    if (!text) return;
    // show optimistic UI
    const userDiv = document.createElement('div');
    userDiv.className = 'text-end mb-2';
    userDiv.innerHTML = `<div class="p-2 rounded" style="display:inline-block; max-width:80%; background:#0d6efd; color:white">${text}</div>`;
    chatWindow.appendChild(userDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
    messageInput.value = '';

    const res = await fetch('/api/message', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({text, session_id: activeSessionId, new_chat: newChat})
    });
    const j = await res.json();
    if (j.error) {
      alert(j.error);
      return;
    }
    activeSessionId = j.session_id;
    // append assistant
    const aDiv = document.createElement('div');
    aDiv.className = 'text-start mb-2';
    aDiv.innerHTML = `<div class="p-2 rounded" style="display:inline-block; max-width:80%; background:#e9ecef; color:black">${j.response}</div>`;
    chatWindow.appendChild(aDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
    await loadSessions();
  }

  sendBtn.addEventListener('click', () => sendMessage(false));
  messageInput.addEventListener('keydown', (e) => { if (e.key === 'Enter') sendMessage(false); });
  newChatBtn.addEventListener('click', async () => {
    activeSessionId = null;
    chatWindow.innerHTML = '';
    messageInput.focus();
  });

  loadSessions();
});
