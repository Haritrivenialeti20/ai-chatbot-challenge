const assert = require('assert')
const http = require('http')
const { app, validateMessages } = require('./server')

assert.strictEqual(validateMessages([]), 'messages must be a non-empty array')
assert.strictEqual(validateMessages([{ role: 'user', content: 'Hello' }]), null)
assert.match(validateMessages([{ role: 'assistant', content: '' }]), /non-empty content/)

const server = app.listen(0, async () => {
  const { port } = server.address()
  const request = (path, options = {}) => new Promise((resolve, reject) => {
    const requestOptions = {
      hostname: '127.0.0.1',
      port,
      path,
      method: options.method || 'GET',
      headers: options.body ? { 'Content-Type': 'application/json' } : {},
    }
    const request = http.request(requestOptions, (response) => {
      let body = ''
      response.on('data', (chunk) => { body += chunk })
      response.on('end', () => resolve({ status: response.statusCode, body }))
    })
    request.on('error', reject)
    if (options.body) request.write(JSON.stringify(options.body))
    request.end()
  })

  try {
    const health = await request('/health')
    assert.strictEqual(health.status, 200)
    assert.strictEqual(JSON.parse(health.body).status, 'ok')

    const frontend = await request('/')
    assert.strictEqual(frontend.status, 200)
    assert.match(frontend.body, /Context Chat/)

    const invalid = await request('/chat', { method: 'POST', body: { messages: [] } })
    assert.strictEqual(invalid.status, 400)

    const missingKey = await request('/chat', {
      method: 'POST',
      body: { messages: [{ role: 'user', content: 'Hello' }] },
    })
    assert.strictEqual(missingKey.status, 503)

    console.log('Smoke test passed: validation, health, frontend hosting, and secure missing-key handling.')
  } finally {
    server.close()
  }
})
