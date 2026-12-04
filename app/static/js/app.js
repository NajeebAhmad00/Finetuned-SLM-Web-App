const signupForm = document.getElementById('signup-form')
const loginForm = document.getElementById('login-form')
const logoutButton = document.getElementById('logout-button')

if (signupForm) {
    signupForm.addEventListener('submit', async e => {
        e.preventDefault()

        const username = document.getElementById('username').value
        const email = document.getElementById('email').value
        const password = document.getElementById('password').value
        const message = document.getElementById('signup-message')

        try {
            const response = await fetch('/api/auth/signup', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    username: username,
                    email: email,
                    password: password
                })
            })

            const data = await response.json()

            if (!response.ok) {
                message.textContent = data.detail || 'Signup failed.'
                return
            }

            message.textContent = data.message
            signupForm.reset()
        } catch (err) {
            console.error(err)
            message.textContent = 'Unable to connect to the server.'
        }
    })
}

if (loginForm) {
    loginForm.addEventListener('submit', async e => {
        e.preventDefault()

        const email = document.getElementById('email').value
        const password = document.getElementById('password').value
        const message = document.getElementById('login-message')

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            })

            const data = await response.json()

            if (!response.ok) {
                message.textContent = data.detail || 'Login failed.'
                return
            }
            window.location.href = '/chat'
        } catch (err) {
            console.error(err)
            message.textContent = 'Unable to connect to the server.'
        }
    })
}

if (logoutButton) {
    logoutButton.addEventListener('click', async () => {
        try {
            const response = await fetch('/api/auth/logout', {
                method: 'POST'
            })

            if (response.ok) {
                window.location.href = '/'
            }
        } catch (err) {
            console.error(err)
        }
    })
}

const chatForm = document.getElementById('chat-form')

if (chatForm) {
    chatForm.addEventListener('submit', async e => {
        e.preventDefault()

        const input = document.getElementById('chat-input')
        const chatMessages = document.getElementById('chat-messages')
        const message = input.value.trim()

        if (!message) return

        if (!currentConversationId) {
            const res = await fetch('/api/chat/conversations', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title: message.length > 40 ? message.slice(0, 40) + '…' : message })
            })
            const conversation = await res.json()
            currentConversationId = conversation.id
            await loadConversations()
        }

        appendMessage('user', message)
        input.value = ''
        input.focus()
        chatMessages.scrollTop = chatMessages.scrollHeight

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: message,
                    conversation_id: currentConversationId
                })
            })

            const data = await res.json()

            if (!res.ok || data.error) {
                // throw new Error(data.error || 'Chat request failed.')
                appendMessage('assistant', err.message || 'Something went wrong.')
            }

            appendMessage('assistant', data.response)
            chatMessages.scrollTop = chatMessages.scrollHeight
            await loadConversations()
        } catch (err) {
            console.error(err)
            appendMessage('assistant', err.message || 'Something went wrong.')
        }
    })
}

// Chat + Sidebar
let currentConversationId = null

const loadConversations = async () => {
    const res = await fetch('/api/chat/conversations')
    const conversations = await res.json()
    renderSidebar(conversations)

    if (currentConversationId === null && conversations.length === 0) {
        showEmptyState('No conversations yet. Start typing!')
    }
}

const showEmptyState = (text = 'Start typing to begin a new conversation.') => {
    const chatMessages = document.getElementById('chat-messages')
    chatMessages.innerHTML = ''
    const empty = document.createElement('div')
    empty.className = 'empty-state'
    empty.textContent = text
    chatMessages.appendChild(empty)
}

const renderSidebar = (conversations) => {
    const list = document.getElementById('conversation-list')
    list.innerHTML = ''

    conversations.forEach(c => {
        const item = document.createElement('li')
        item.className = 'conversation-item'
        item.dataset.id = c.id

        const title = document.createElement('span')
        title.textContent = c.title
        item.appendChild(title)

        const deleteBtn = document.createElement('button')
        deleteBtn.className = 'delete-conversation-btn'
        deleteBtn.textContent = '✕'
        deleteBtn.addEventListener('click', async (e) => {
            e.stopPropagation()
            const wasActive = currentConversationId === c.id
            await fetch(`/api/chat/conversations/${c.id}`, { method: 'DELETE' })
            if (wasActive) currentConversationId = null
            const res = await fetch('/api/chat/conversations')
            const remaining = await res.json()
            renderSidebar(remaining)
            if (wasActive) {
                remaining.length > 0 ? openConversation(remaining[0].id) : showEmptyState()
            }
        })
        item.appendChild(deleteBtn)

        if (c.id === currentConversationId) {
            item.classList.add('active')
        }

        item.addEventListener('click', () => openConversation(c.id))
        list.appendChild(item)
    })
}

const openConversation = async (conversationId) => {
    currentConversationId = conversationId

    document.querySelectorAll('.conversation-item').forEach(el => {
        el.classList.toggle('active', parseInt(el.dataset.id) === conversationId)
    })

    const res = await fetch(`/api/chat/conversations/${conversationId}/messages`)
    const messages = await res.json()

    const chatMessages = document.getElementById('chat-messages')
    chatMessages.innerHTML = ''

    if (messages.length === 0) {
        const empty = document.createElement('div')
        empty.className = 'empty-state'
        empty.textContent = 'No messages yet. Say something!'
        chatMessages.appendChild(empty)
        return
    }

    messages.forEach(m => appendMessage(m.role, m.content))
    chatMessages.scrollTop = chatMessages.scrollHeight
}

const appendMessage = (role, content) => {
    const chatMessages = document.getElementById('chat-messages')
    const div = document.createElement('div')
    div.className = `message ${role === 'user' ? 'user-message' : 'assistant-message'}`
    div.textContent = content
    chatMessages.appendChild(div)
}

const newChatButton = document.getElementById('new-chat-button')

if (newChatButton) {
    newChatButton.addEventListener('click', () => {
        currentConversationId = null
        document.querySelectorAll('.conversation-item').forEach(el => el.classList.remove('active'))
        showEmptyState()
    })
}

if (document.getElementById('chat-form')) {
    loadConversations()
    showEmptyState()
}

