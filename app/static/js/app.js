const signupForm = document.getElementById('signup-form')
const loginForm = document.getElementById('login-form')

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

const logoutButton = document.getElementById('logout-button')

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
        const messages = document.getElementById('chat-messages')

        const message = input.value.trim()

        if (!message) {
            return
        }

        // Display user's message
        const userMessage = document.createElement('div')
        userMessage.className = 'message user-message'
        userMessage.textContent = message

        messages.appendChild(userMessage)

        input.value = ''
        input.focus()

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message
                })
            })
            
            const data = await res.json()

            if (!res.ok || data.error) {
                throw new Error(data.error || 'Chat request failed.')
            }

            const assistantMessage = document.createElement('div')
            assistantMessage.classList = 'message assistant-message'
            assistantMessage.textContent = data.response

            messages.appendChild(assistantMessage)
            messages.scrollTop = messages.scrollHeight
        } catch (err) {
            console.error(err)

            const errorMessage = document.createElement('div')
            errorMessage.className = 'message assistant-message'
            errorMessage.textContent = 'Something went wrong.'

            messages.appendChild(errorMessage)
        }
    })
}