const path = require('path')
const express = require('express')
const cors = require('cors')
const dotenv = require('dotenv')
const fetch = require('node-fetch')

dotenv.config()

const app = express()
const PORT = Number.parseInt(process.env.PORT || '3000', 10)
const OPENROUTER_URL = 'https://openrouter.ai/api/v1/chat/completions'
const MODEL = process.env.OPENROUTER_MODEL || 'openai/gpt-4o-mini'
const MAX_MESSAGES = 40

app.use(cors())
app.use(express.json({ limit: '100kb' }))
app.use(express.static(path.join(__dirname, '../frontend')))

app.get('/health', (req, res) => {
  res.json({ status: 'ok', model: MODEL })
})

function validateMessages(messages) {
  if (!Array.isArray(messages) || messages.length === 0) {
    return 'messages must be a non-empty array'
  }
  if (messages.length > MAX_MESSAGES) {
    return `conversation cannot exceed ${MAX_MESSAGES} messages`
  }
  const hasInvalidMessage = messages.some(
    (message) =>
      !message ||
      !['user', 'assistant', 'system'].includes(message.role) ||
      typeof message.content !== 'string' ||
      message.content.trim().length === 0,
  )
  return hasInvalidMessage ? 'each message needs a valid role and non-empty content' : null
}

app.post('/chat', async (req, res) => {
  const { messages } = req.body || {}
  const validationError = validateMessages(messages)
  if (validationError) return res.status(400).json({ error: validationError })

  const apiKey = process.env.OPENROUTER_API_KEY
  if (!apiKey) {
    return res.status(503).json({ error: 'AI provider is not configured on the server' })
  }

  try {
    const response = await fetch(OPENROUTER_URL, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
        'HTTP-Referer': process.env.APP_URL || 'http://localhost:3000',
        'X-Title': 'Secure AI Chatbot',
      },
      body: JSON.stringify({ model: MODEL, messages }),
    })

    const data = await response.json()
    if (!response.ok) {
      console.error('OpenRouter request failed:', response.status, data)
      return res.status(502).json({ error: 'The AI provider could not complete the request' })
    }

    const reply = data?.choices?.[0]?.message?.content
    if (typeof reply !== 'string' || reply.length === 0) {
      return res.status(502).json({ error: 'The AI provider returned an empty response' })
    }
    return res.json({ reply })
  } catch (error) {
    console.error('AI request error:', error.message)
    return res.status(502).json({ error: 'Unable to reach the AI provider' })
  }
})

if (require.main === module) {
  app.listen(PORT, () => console.log(`Server is running on port ${PORT}`))
}

module.exports = { app, validateMessages }
